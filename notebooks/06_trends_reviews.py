# %% [markdown]
# # What's trending, and what will trend?
# **Zeth Tang · CS133 · Fall 2026**
#
# **Question — Can a June 2021 snapshot reveal category trends?**
#
# **Answer — It can describe the mix of releases, but it cannot compare raw installs across release years.**
# Installs accumulate with age: 47.6% of the apps released in 2010 reached 100K+, versus 3.7% of 2020 releases
# and 1.7% of releases in the partial 2021 year. Supply trends therefore use each category's *share of releases*;
# success uses lift relative to the same release cohort. Trend fitting ends in 2020. Apps removed before the scrape
# are absent, so early cohorts also reflect survivorship. None of the results below is causal.

# %%
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

SEED = 42
rng = np.random.default_rng(SEED)

DATA = Path('../data/processed')
FIG = Path('../figures')
FIG.mkdir(exist_ok=True)
clean = pd.read_parquet(DATA / 'google_play_clean.parquet')

GAME_GENRES = [
    'Action', 'Adventure', 'Arcade', 'Board', 'Card', 'Casino', 'Casual', 'Educational',
    'Music', 'Puzzle', 'Racing', 'Role Playing', 'Simulation', 'Sports', 'Strategy', 'Trivia', 'Word'
]
missing_games = sorted(set(GAME_GENRES) - set(clean['Category'].unique()))
assert not missing_games, f'Game genres missing from data: {missing_games}'
clean['group'] = np.where(clean['Category'].isin(GAME_GENRES), 'Games', 'Apps')

# Fixed entity colours. The eight-colour Okabe-Ito palette is cycled because there are 48 categories; direct
# labels and line styles remain redundant encodings, so colour never carries identity alone.
OKABE_ITO = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7', '#000000']
CATEGORIES = sorted(clean['Category'].unique())
CAT_COLORS = {c: OKABE_ITO[i % len(OKABE_ITO)] for i, c in enumerate(CATEGORIES)}
INK, INK2, GRID = '#222222', '#666666', '#e6e6e6'
mpl.rcParams.update({
    'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'text.color': INK,
    'xtick.color': INK2, 'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.axisbelow': True,
    'axes.titleweight': 'bold', 'axes.titlesize': 14, 'axes.titlelocation': 'left', 'savefig.dpi': 200,
    'savefig.bbox': 'tight', 'figure.facecolor': 'white',
})
SOURCE = f'Source: Google Play Store snapshot, June 2021 (Kaggle gauthamp10), n = {len(clean):,} apps'


def footer(fig, extra='', y=-0.02):
    fig.text(0.01, y, SOURCE + (' · ' + extra if extra else ''), fontsize=8.5, color=INK2, ha='left')


def holm(pvalues):
    """Holm-adjust p-values, preserving the original order."""
    p = np.asarray(pvalues, dtype=float)
    order = np.argsort(p)
    out = np.empty(len(p))
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - k) * p[i]))
        out[i] = running
    return out


def cramers_v(table):
    chi2, p, dof, _ = stats.chi2_contingency(table)
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    return chi2, p, dof, v


# %% [markdown]
# ## 1. Supply trend — which types of apps are being released?
#
# **Question — Which categories gained or lost share of new releases from 2010–2020?**
#
# **Answer — The analysis below reports both store-wide share and share within Games or Apps.** A Spearman test
# checks whether each category's annual share moves monotonically with year; Holm correction controls the family
# of 48 category tests. The category × year chi-square answers the broader question of whether the release mix
# changed at all, while Cramér's V reports how large that association is.

# %%
cohort = clean.loc[clean['release_year'].between(2010, 2021)].copy()
cohort['year'] = cohort['release_year'].astype(int)
fit = cohort[cohort['year'] <= 2020].copy()

year_success = (cohort.assign(reach_100k=cohort['Minimum Installs'].ge(100_000))
                 .groupby('year')['reach_100k'].agg(['size', 'mean']).reset_index())
year_success['pct_100k'] = year_success['mean'] * 100
year_success[['year', 'size', 'pct_100k']].to_csv(DATA / 'trend_age_caveat.csv', index=False)
print(year_success[['year', 'size', 'pct_100k']].round(1).to_string(index=False))

counts = (fit.groupby(['year', 'group', 'Category']).size().rename('new_releases').reset_index())
years = np.arange(2010, 2021)
complete = []
for group in ['Games', 'Apps']:
    cats = sorted(fit.loc[fit['group'].eq(group), 'Category'].unique())
    idx = pd.MultiIndex.from_product([years, cats], names=['year', 'Category'])
    block = (counts[counts['group'].eq(group)].set_index(['year', 'Category'])[['new_releases']]
             .reindex(idx, fill_value=0).reset_index())
    block['group'] = group
    complete.append(block)
supply = pd.concat(complete, ignore_index=True)
annual_all = fit.groupby('year').size()
annual_group = fit.groupby(['group', 'year']).size()
supply['share_overall'] = supply['new_releases'] / supply['year'].map(annual_all)
supply['share_within_group'] = supply['new_releases'] / supply.set_index(['group', 'year']).index.map(annual_group)
supply.to_csv(DATA / 'category_release_share_by_year.csv', index=False)

trend_rows = []
for scope, col in [('overall', 'share_overall'), ('within_group', 'share_within_group')]:
    for (group, category), g in supply.groupby(['group', 'Category']):
        rho, p = stats.spearmanr(g['year'], g[col])
        trend_rows.append(dict(scope=scope, group=group, Category=category, rho=rho, p_raw=p,
                               share_2010=g.loc[g.year.eq(2010), col].iloc[0],
                               share_2020=g.loc[g.year.eq(2020), col].iloc[0]))
trend_tests = pd.DataFrame(trend_rows)
trend_tests['p_holm'] = trend_tests.groupby('scope')['p_raw'].transform(holm)
trend_tests['direction'] = np.select(
    [trend_tests['p_holm'].lt(.05) & trend_tests['rho'].gt(0),
     trend_tests['p_holm'].lt(.05) & trend_tests['rho'].lt(0)],
    ['rising', 'falling'], default='no clear monotonic trend')
trend_tests.to_csv(DATA / 'category_release_share_trends.csv', index=False)

chi_rows = []
for group, d in [('All', fit), ('Games', fit[fit.group.eq('Games')]), ('Apps', fit[fit.group.eq('Apps')])]:
    table = pd.crosstab(d['Category'], d['year'])
    chi2, p, dof, v = cramers_v(table)
    chi_rows.append(dict(group=group, chi2=chi2, dof=dof, p=p, cramers_v=v, n=len(d)))
chi = pd.DataFrame(chi_rows)
chi.to_csv(DATA / 'category_by_year_chi_square.csv', index=False)
print('\nCategory × year tests:\n', chi.round({'chi2': 1, 'cramers_v': 3}).to_string(index=False))
print('\nHolm-significant within-group trends:',
      trend_tests.query("scope == 'within_group' and p_holm < .05")['direction'].value_counts().to_dict())

# %%
# Figure 07: course-style FacetGrid/small multiples. Choose the six largest categories per group so panels have
# enough observations, and show both denominators without pretending they mean the same thing.
largest = (fit.groupby(['group', 'Category']).size().rename('n').reset_index()
           .sort_values(['group', 'n'], ascending=[True, False]).groupby('group').head(6))
show_cats = largest['Category'].tolist()
GROUP_COLORS = {'Apps': '#0072B2', 'Games': '#D55E00'}
fig, axes = plt.subplots(4, 3, figsize=(13, 12), sharex=True)
for ax, category in zip(axes.ravel(), show_cats):
    g = supply[supply['Category'].eq(category)].sort_values('year')
    group = g['group'].iloc[0]
    color = GROUP_COLORS[group]          # one colour per group: small multiples already name each category
    ax.plot(g['year'], g['share_within_group'] * 100, color=color, marker='o', lw=2,
            label=f'within {group}')
    ax.plot(g['year'], g['share_overall'] * 100, color=color, ls='--', lw=1.5, alpha=.7,
            label='of all releases')
    ax.set_title(f'{category} · {group}', fontsize=11, loc='left')
    ax.set_xlim(2010, 2020)
    ax.set_xticks([2010, 2015, 2020])
    ax.set_ylabel('Release share (%)')
    ax.grid(axis='x', visible=False)
axes[0, 0].legend(frameon=False, fontsize=8, loc='best')
fig.suptitle('The release mix changed within both Games and Apps', x=.06, ha='left', fontsize=16, fontweight='bold')
fig.subplots_adjust(top=.92, hspace=.42, wspace=.28)
footer(fig, '2010–2020 only · solid = within group; dashed = store-wide share', y=-.015)
fig.savefig(FIG / '07_release_share_small_multiples.png')
plt.show()

# %% [markdown]
# **Interpretation.** A statistically detectable change in the release mix is not automatically a large change;
# the Cramér's V table above supplies that scale. Figure 07 also keeps the denominator visible: a game genre can
# gain share *within Games* while remaining a small share of the whole store.

# %% [markdown]
# ## 2. Within-cohort success — who outperforms apps of the same age?
#
# **Question — Which categories reach 100K+ more often than other apps released in the same year?**
#
# **Answer — Cohort lift divides a category's success rate by that year's overall rate.** A lift of 1.5 means the
# category was 50% more likely than its same-year peers to reach 100K+ by June 2021. “Consistent” is defined before
# looking at the result: above (or below) 1.0 in at least 9 of the 11 complete cohorts, 2010–2020. This adjustment
# reduces the age effect but cannot remove survivorship, quality, marketing, or other confounding.

# %%
fit['reach_100k'] = fit['Minimum Installs'].ge(100_000)
overall_cohort = fit.groupby('year')['reach_100k'].mean().rename('overall_rate')
lift = (fit.groupby(['group', 'Category', 'year'])['reach_100k'].agg(['size', 'mean'])
        .rename(columns={'size': 'apps', 'mean': 'category_rate'}).reset_index())
lift['overall_rate'] = lift['year'].map(overall_cohort)
lift['lift'] = lift['category_rate'] / lift['overall_rate']
lift.to_csv(DATA / 'category_100k_cohort_lift.csv', index=False)

consistency = (lift.assign(above=lift['lift'].gt(1), below=lift['lift'].lt(1))
               .groupby(['group', 'Category']).agg(years=('year', 'size'), years_above=('above', 'sum'),
                                                    years_below=('below', 'sum'), median_lift=('lift', 'median'))
               .reset_index())
consistency['classification'] = np.select(
    [consistency['years_above'].ge(9), consistency['years_below'].ge(9)],
    ['consistently over-performs', 'consistently under-performs'], default='mixed')
consistency.to_csv(DATA / 'category_cohort_lift_consistency.csv', index=False)
print('\nConsistent cohort performance (criterion: 9 of 11 years):')
print(consistency.query("classification != 'mixed'").sort_values(['classification', 'median_lift'], ascending=[True, False])
      .to_string(index=False, formatters={'median_lift': '{:.2f}'.format}))

# %%
pivot_lift = lift.pivot(index='Category', columns='year', values='lift').reindex(CATEGORIES)
order = consistency.set_index('Category')['median_lift'].sort_values(ascending=False).index
pivot_lift = pivot_lift.reindex(order)
fig, ax = plt.subplots(figsize=(13, 15))
im = ax.imshow(pivot_lift.to_numpy(), cmap='RdBu', norm=mpl.colors.TwoSlopeNorm(vmin=0, vcenter=1, vmax=3), aspect='auto')
for i in range(pivot_lift.shape[0]):
    for j in range(pivot_lift.shape[1]):
        v = pivot_lift.iat[i, j]
        if np.isfinite(v):
            ax.text(j, i, f'{v:.1f}', ha='center', va='center', fontsize=7.2,
                    color='white' if v < .35 or v > 2.25 else INK)
ax.set_xticks(range(len(years)), years)
ax.set_yticks(range(len(pivot_lift)), pivot_lift.index)
ax.set_xlabel('Release year')
ax.set_title('Same-year comparison separates category performance from app age')
ax.grid(False)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=.45, pad=.02)
cb.set_label('100K+ rate ÷ that year’s overall rate (1.0 = average)')
footer(fig, '2010–2020 cohorts · red below average, blue above · 2021 excluded', y=-.01)
fig.savefig(FIG / '08_category_cohort_lift_heatmap.png')
plt.show()

# %% [markdown]
# ## 3. Forecast — what share of next year's releases might each category receive?
#
# **Question — Can 2010–2018 predict the category mix in 2019–2020?**
#
# **Answer — The comparison is deliberately difficult to beat.** The naive model holds the 2018 share constant
# for both test years. The linear baseline extrapolates a separate 2010–2018 line for every category. The selected
# model is a *damped trend*: it starts from the last observed share and adds only a cross-validated fraction of the
# historical slope. The damping factor is selected using rolling 2016–2018 validation only, never the test years.
# Shares are forecast within Games and within Apps and normalized to add to 100% in each group.

# %%
share_wide = supply.pivot(index='Category', columns='year', values='share_within_group')
cat_group = supply[['Category', 'group']].drop_duplicates().set_index('Category')['group']


def normalize_predictions(frame, col='prediction'):
    frame[col] = frame[col].clip(lower=0)
    totals = frame.groupby(['group', 'year', 'model'])[col].transform('sum')
    frame[col] = frame[col] / totals
    return frame


def damped_prediction(row, train_end, target_year, damping):
    train_years = np.arange(2010, train_end + 1)
    slope = np.polyfit(train_years - 2010, row[train_years].to_numpy(), 1)[0]
    return row[train_end] + damping * slope * (target_year - train_end)


# Tune damping with one-step rolling validation entirely inside the training period.
damping_grid = np.round(np.arange(0, 1.01, .05), 2)
cv_rows = []
for damping in damping_grid:
    errors = []
    for target_year in [2016, 2017, 2018]:
        pred = []
        for category, row in share_wide.iterrows():
            pred.append(dict(Category=category, group=cat_group[category], year=target_year, model='damped',
                             prediction=damped_prediction(row, target_year - 1, target_year, damping),
                             actual=row[target_year]))
        p = normalize_predictions(pd.DataFrame(pred))
        errors.extend((p['prediction'] - p['actual']).abs())
    cv_rows.append(dict(damping=damping, cv_mae=np.mean(errors)))
cv = pd.DataFrame(cv_rows)
best_damping = float(cv.loc[cv['cv_mae'].idxmin(), 'damping'])
cv.to_csv(DATA / 'forecast_damping_cv.csv', index=False)

# Fixed train <= 2018, untouched two-year test. The 2020 naive forecast remains at 2018: using the observed 2019
# share would leak a test result into a multi-step forecast.
test_rows = []
for category, row in share_wide.iterrows():
    x = np.arange(2010, 2019) - 2010
    slope, intercept = np.polyfit(x, row.loc[2010:2018].to_numpy(), 1)
    for year in [2019, 2020]:
        candidates = {
            'Naive (2018 share)': row[2018],
            'Linear trend': intercept + slope * (year - 2010),
            f'Damped trend (d={best_damping:.2f})': row[2018] + best_damping * slope * (year - 2018),
        }
        for model, prediction in candidates.items():
            test_rows.append(dict(Category=category, group=cat_group[category], year=year, model=model,
                                  prediction=prediction, actual=row[year]))
test_pred = normalize_predictions(pd.DataFrame(test_rows))
test_pred['error'] = test_pred['prediction'] - test_pred['actual']
test_pred['abs_error'] = test_pred['error'].abs()
test_pred['abs_pct_error'] = test_pred['abs_error'] / test_pred['actual'].clip(lower=.001)
test_pred.to_csv(DATA / 'forecast_test_predictions.csv', index=False)
forecast_metrics = (test_pred.groupby('model').agg(MAE=('abs_error', 'mean'), MAPE=('abs_pct_error', 'mean'),
                                                   RMSE=('error', lambda x: np.sqrt(np.mean(x ** 2))))
                    .reset_index())
forecast_metrics[['MAE', 'RMSE']] *= 100  # percentage points
forecast_metrics['MAPE'] *= 100
forecast_metrics.to_csv(DATA / 'forecast_test_metrics.csv', index=False)
print(f'\nCross-validated damping: {best_damping:.2f}')
print('2019–2020 test metrics (MAE/RMSE in percentage points):\n', forecast_metrics.round(2).to_string(index=False))

# Refit through 2020 and forecast 2021–2022. A simple 95% band uses group-specific held-out residual RMSE and
# widens by sqrt(horizon). This is model-error uncertainty, not a full prediction interval.
model_name = f'Damped trend (d={best_damping:.2f})'
rmse_group = (test_pred[test_pred['model'].eq(model_name)].groupby('group')['error']
              .apply(lambda x: np.sqrt(np.mean(x ** 2))))
forecast_rows = []
for category, row in share_wide.iterrows():
    slope = np.polyfit(np.arange(2010, 2021) - 2010, row.loc[2010:2020].to_numpy(), 1)[0]
    for year in [2021, 2022]:
        pred = row[2020] + best_damping * slope * (year - 2020)
        forecast_rows.append(dict(Category=category, group=cat_group[category], year=year, model=model_name,
                                  prediction=pred, actual_2021=row.get(2021, np.nan)))
forecast = normalize_predictions(pd.DataFrame(forecast_rows))
forecast['se_band'] = forecast.apply(lambda r: 1.96 * rmse_group[r['group']] * np.sqrt(r['year'] - 2020), axis=1)
forecast['lo'] = (forecast['prediction'] - forecast['se_band']).clip(lower=0)
forecast['hi'] = (forecast['prediction'] + forecast['se_band']).clip(upper=1)

# Observed half-year 2021 shares are valid only as a loose composition check: shares are comparable, counts are not.
obs21 = (cohort[cohort.year.eq(2021)].groupby(['group', 'Category']).size().rename('n').reset_index())
obs21['observed_2021_share'] = obs21['n'] / obs21.groupby('group')['n'].transform('sum')
forecast = forecast.merge(obs21[['Category', 'observed_2021_share']], on='Category', how='left')
forecast.to_csv(DATA / 'category_share_forecast_2021_2022.csv', index=False)

change = (forecast.pivot(index=['group', 'Category'], columns='year', values='prediction').reset_index()
          .rename(columns={2021: 'forecast_2021', 2022: 'forecast_2022'}))
base20 = supply[supply.year.eq(2020)][['Category', 'share_within_group']].rename(columns={'share_within_group': 'share_2020'})
change = change.merge(base20, on='Category')
change['change_2020_2022'] = change['forecast_2022'] - change['share_2020']
change['direction'] = np.where(change['change_2020_2022'].gt(0), 'predicted to rise',
                               np.where(change['change_2020_2022'].lt(0), 'predicted to fall', 'flat'))
change.to_csv(DATA / 'forecast_rise_fall.csv', index=False)
print('\nLargest forecast changes within each group (2020 → 2022):')
for group in ['Games', 'Apps']:
    g = change[change.group.eq(group)]
    display = pd.concat([g.nlargest(5, 'change_2020_2022'), g.nsmallest(5, 'change_2020_2022')]).drop_duplicates()
    print('\n', group)
    print(display[['Category', 'share_2020', 'forecast_2022', 'change_2020_2022', 'direction']]
          .to_string(index=False, formatters={c: '{:.2%}'.format for c in ['share_2020', 'forecast_2022', 'change_2020_2022']}))

obs_check = forecast[forecast.year.eq(2021)].dropna(subset=['observed_2021_share']).copy()
obs_mae = (obs_check['prediction'] - obs_check['observed_2021_share']).abs().mean() * 100
obs_rho = stats.spearmanr(obs_check['prediction'], obs_check['observed_2021_share']).statistic
print(f'\nLoose 2021 half-year check: MAE {obs_mae:.2f} percentage points; rank rho {obs_rho:.3f}')

# %%
# Forecast plot: three largest rises and falls in each group. Actual lines end at 2020; forecasts are dashed.
selected = {}
for group in ['Games', 'Apps']:
    g = change[change.group.eq(group)]
    selected[group] = pd.concat([g.nlargest(3, 'change_2020_2022'), g.nsmallest(3, 'change_2020_2022')])['Category'].tolist()
fig, axes = plt.subplots(1, 2, figsize=(15, 7), sharey=False)
for ax, group in zip(axes, ['Games', 'Apps']):
    for category in selected[group]:
        hist = supply[(supply.Category.eq(category)) & supply.year.between(2015, 2020)]
        fc = forecast[(forecast.Category.eq(category))].sort_values('year')
        rising = category in selected[group][:3]
        color = '#0072B2' if rising else '#D55E00'     # blue = predicted rise, vermillion = predicted fall
        mk = 'o' if rising else 's'                    # marker shape repeats the meaning (not colour alone)
        ax.plot(hist.year, hist.share_within_group * 100, color=color, lw=1.8, marker=mk, ms=4)
        xfc = np.r_[2020, fc.year.to_numpy()]
        yfc = np.r_[hist.loc[hist.year.eq(2020), 'share_within_group'].iloc[0], fc.prediction.to_numpy()] * 100
        ax.plot(xfc, yfc, color=color, lw=2, ls='--')
        ax.text(2022.15, yfc[-1], ('▲ ' if rising else '▼ ') + category, color=INK, fontsize=9.5, va='center')
    ax.axvline(2020, color=INK2, lw=1, ls=':')
    ax.set_title(f'{group}: largest predicted rises and falls')
    ax.set_xlabel('Release year (dashed = forecast)')
    ax.set_ylabel(f'Share within {group} (%)')
    ax.set_xlim(2015, 2023.3)
    ax.set_xticks(range(2015, 2023))
    ax.grid(axis='x', visible=False)
fig.suptitle('Forecast: small, gradual shifts. Most predicted changes are smaller than the uncertainty', x=.06, ha='left', fontsize=16, fontweight='bold')
fig.subplots_adjust(top=.88, wspace=.28)
footer(fig, f'Forecast model: damped trend, d={best_damping:.2f} · 2022 uncertainty is about ±1.1 to ±2.9 pp (2019–2020 test RMSE), larger than most predicted changes', y=-.03)
fig.savefig(FIG / '09_category_share_forecast.png')
plt.show()

# %% [markdown]
# **Interpretation.** Forecast rankings are scenario-like extrapolations, not promises. The test metrics say how
# much error to expect, and the held-out residual band makes that uncertainty visible. The partial 2021 share is
# used only as a loose validation of composition; it is never used to fit the model.

# %% [markdown]
# ## 4. Reviews — can they explain demand?
#
# **Question — Do rating count and star rating explain install demand?**
#
# **Answer — Rating count is mostly another measurement of demand, not a pre-demand explanation.** Reviews occur
# after installs, and their count is strongly correlated with install rank, so using it in a demand model would be
# target leakage. Star rating has a moderate negative rank correlation because tiny-review apps are unusually
# likely to display a perfect 5.0; the bin summary and hexbin show that small-sample inflation.

# %%
rho_count, p_count = stats.spearmanr(clean['Rating Count'], clean['install_rank'], nan_policy='omit')
rated = clean[clean['is_rated'] & clean['Rating'].notna()].copy()
rho_rating, p_rating = stats.spearmanr(rated['Rating'], rated['install_rank'], nan_policy='omit')
review_corr = pd.DataFrame([
    dict(comparison='Rating Count vs install rank', n=len(clean), spearman_rho=rho_count, p=p_count),
    dict(comparison='Rating vs install rank (rated apps)', n=len(rated), spearman_rho=rho_rating, p=p_rating),
])
review_corr.to_csv(DATA / 'review_demand_correlations.csv', index=False)

review_edges = [1, 10, 100, 1_000, 10_000, 100_000, np.inf]
review_labels = ['2–10', '11–100', '101–1K', '1K–10K', '10K–100K', '100K+']
rated['rating_count_bin'] = pd.cut(rated['Rating Count'], review_edges, labels=review_labels, include_lowest=True)
review_bins = (rated.groupby('rating_count_bin', observed=True)
               .agg(apps=('Rating', 'size'), median_rating=('Rating', 'median'),
                    perfect_5_share=('Rating', lambda s: s.eq(5).mean())).reset_index())
review_bins.to_csv(DATA / 'rating_distribution_by_review_count.csv', index=False)
print(f'\nSpearman Rating Count vs install rank: rho={rho_count:.3f}, p<0.001')
print(f'Spearman Rating vs install rank among rated apps: rho={rho_rating:.3f}, p<0.001')
print(review_bins.to_string(index=False, formatters={'median_rating': '{:.1f}'.format, 'perfect_5_share': '{:.2%}'.format}))

# %%
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw={'width_ratios': [1.45, 1]})
x = np.log10(rated['Rating Count'].clip(lower=1))
hb = axes[0].hexbin(x, rated['Rating'], gridsize=(65, 32), mincnt=1, bins='log', cmap='Blues', linewidths=0)
axes[0].set_xlabel('Rating count (log scale)')
axes[0].set_ylabel('Star rating')
axes[0].set_xticks(np.arange(0, 8), ['1', '10', '100', '1K', '10K', '100K', '1M', '10M'])
axes[0].set_title('Perfect scores cluster among apps with few reviews')
axes[0].grid(False)
cb = fig.colorbar(hb, ax=axes[0], pad=.02)
cb.set_label('Apps per hexagon (log count)')

y = np.arange(len(review_bins))
axes[1].barh(y, review_bins['perfect_5_share'] * 100, color=mpl.colormaps['Blues'](np.linspace(.4, .85, len(y))))
axes[1].set_yticks(y, review_bins['rating_count_bin'])
axes[1].invert_yaxis()
for i, row in review_bins.iterrows():
    axes[1].text(row['perfect_5_share'] * 100 + .5, i, f"{row['perfect_5_share']:.1%}  (n={row['apps']:,})", va='center', fontsize=9)
axes[1].set_xlabel('Share with a perfect 5.0 rating (%)')
perfect_ratio = review_bins.loc[review_bins['rating_count_bin'].eq('2–10'), 'perfect_5_share'].iloc[0] / review_bins.loc[review_bins['rating_count_bin'].eq('101–1K'), 'perfect_5_share'].iloc[0]
axes[1].set_title(f'A 5.0 is {perfect_ratio:.0f}× more common\nwith 2–10 than 101–1K reviews')
axes[1].set_xlim(0, max(review_bins['perfect_5_share'] * 100) * 1.55)
axes[1].grid(axis='y', visible=False)
footer(fig, f'Rated apps only, n = {len(rated):,} · Rating Count is excluded from demand models', y=-.08)
fig.savefig(FIG / '10_reviews_vs_demand.png')
plt.show()

# %% [markdown]
# **Final answer.** Reviews are useful outcome signals, but they do not establish why demand occurred. Rating Count
# is excluded from explanatory and predictive demand models because it is created by the same post-launch process
# as installs. Rating itself is also post-launch and is distorted for apps with few reviews; neither supports a
# causal claim about what developers should build.

# %%
summary = {
    'age_caveat_pct_100k': {str(int(r.year)): round(float(r.pct_100k), 3) for r in year_success.itertuples()},
    'chi_square': chi.to_dict(orient='records'),
    'best_damping': best_damping,
    'forecast_test_metrics': forecast_metrics.to_dict(orient='records'),
    'forecast_2021_loose_check_mae_pp': obs_mae,
    'forecast_2021_loose_check_spearman': obs_rho,
    'review_count_install_rank_rho': rho_count,
    'rating_install_rank_rho': rho_rating,
}
(DATA / 'trends_reviews_summary.json').write_text(json.dumps(summary, indent=2))
