# %% [markdown]
# # Robustness checks for the final report
# **Zeth Tang · CS133 · Fall 2026**
#
# Five small checks that back sentences in the final report. Every output is saved to `data/processed/`.
#
# 1. **Install labels:** does each of the 22 text labels map to exactly one numeric lower bound?
# 2. **Missing release dates:** how do the 70,951 undated listings differ from dated ones?
# 3. **Same outcome, two effect sizes:** Cramér's V for monetization × install tier, with a bootstrap interval.
# 4. **Multivariable check:** is the monetization gap still there after holding category and release year fixed?
# 5. **Star-rating trend test:** Cochran–Armitage trend test and Wilson intervals inside each review-count band.
# 6. **Ads and in-app purchases by content rating** (for the ethics section).

# %%
import json
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

SEED = 42
OUT = '../data/processed/'
df = pd.read_parquet(OUT + 'google_play_clean.parquet')
df['hit'] = (df['Minimum Installs'] >= 100_000).astype(int)
summary = {'n_clean': int(len(df))}
print(f"{len(df):,} cleaned listings; overall 100K+ rate {df['hit'].mean():.1%}")

# %% [markdown]
# ## 1. Install-label validation
# The text label (`Installs`, e.g. "10,000+") is the outcome. It is trusted only if every label has one numeric
# lower bound (`Minimum Installs`) and the finer `Maximum Installs` count is never below that bound.

# %%
label_map = df.groupby('Installs', observed=True)['Minimum Installs'].agg(['nunique', 'min', 'count']).sort_values('min')
summary['install_labels'] = int(len(label_map))
summary['labels_with_one_lower_bound'] = int((label_map['nunique'] == 1).sum())
summary['rows_max_below_min'] = int((df['Maximum Installs'] < df['Minimum Installs']).sum())
summary['rank_matches_lower_bound_order'] = bool(
    df.groupby('install_rank')['Minimum Installs'].min().is_monotonic_increasing)
print({k: summary[k] for k in ['install_labels', 'labels_with_one_lower_bound',
                                'rows_max_below_min', 'rank_matches_lower_bound_order']})
label_map

# %% [markdown]
# ## 2. Listings with no release date
# They are kept in every analysis that does not use time and left out of every year-based figure.

# %%
df['dated'] = df['release_year'].notna()
dated = (df.groupby('dated')
           .agg(apps=('hit', 'size'), hit_rate=('hit', 'mean'),
                median_bucket=('Minimum Installs', 'median'), rated_share=('is_rated', 'mean'))
           .rename(index={True: 'Release date present', False: 'Release date missing'}))
dated['share_of_apps'] = dated['apps'] / len(df)
dated.to_csv(OUT + 'missing_release_date_check.csv')
in_window = df['release_year'].between(2010, 2020)
summary['missing_release_date'] = int((~df['dated']).sum())
summary['missing_release_date_share'] = float((~df['dated']).mean())
summary['hit_rate_missing_date'] = float(df.loc[~df['dated'], 'hit'].mean())
summary['hit_rate_with_date'] = float(df.loc[df['dated'], 'hit'].mean())
summary['apps_in_2010_2020_cohorts'] = int(in_window.sum())
summary['apps_released_2021'] = int((df['release_year'] == 2021).sum())
summary['apps_released_before_2010'] = int((df['release_year'] < 2010).sum())
dated

# %% [markdown]
# ## 3. Cramér's V on the same outcome
# Both tables use the same six install tiers, so the two V values can be compared directly.

# %%
def cramers_v(table):
    chi2 = stats.chi2_contingency(table)[0]
    n = table.sum()
    return np.sqrt(chi2 / (n * (min(table.shape) - 1)))

def v_with_ci(col, n_boot=300):
    table = pd.crosstab(df[col], df['install_tier']).to_numpy()
    chi2, p, dof, _ = stats.chi2_contingency(table)
    rng = np.random.default_rng(SEED)
    n = table.sum()
    boots = [cramers_v(rng.multinomial(n, (table / n).ravel()).reshape(table.shape)) for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(variable=col, chi2=chi2, dof=dof, p=p, cramers_v=cramers_v(table), ci_lo=lo, ci_hi=hi)

v_table = pd.DataFrame([v_with_ci('monetization'), v_with_ci('Category')])
v_table.to_csv(OUT + 'cramers_v_same_outcome.csv', index=False)
v_table.round(4)

# %% [markdown]
# ## 4. Multivariable check: monetization, holding category and release year fixed
# A logistic regression on the 2010–2020 cohorts. The outcome is reaching 100K+ installs. Category (48 levels) and
# release year (11 levels) enter as additive fixed effects, so each monetization odds ratio is adjusted for
# category and release year (this is adjustment, not exact matching). Year-only and category-only models show
# which adjustment moves each odds ratio. The model is fitted on cell counts, which gives the same estimates as
# fitting on every row. It is still an association: the monetization flags are recorded in June 2021.

# %%
cohort = df[in_window].copy()
cohort['year'] = cohort['release_year'].astype(int).astype(str)
cohort['model'] = cohort['monetization'].astype(str)
cells = (cohort.groupby(['model', 'Category', 'year'], observed=True)['hit']
               .agg(hits='sum', n='size').reset_index())
cells['misses'] = cells['n'] - cells['hits']
ref = "C(model, Treatment(reference='Free (no ads/IAP)'))"

def fit(formula):
    return smf.glm(formula, data=cells, family=sm.families.Binomial()).fit()

def odds_ratios(res, label):
    rows = [(i.split('[T.')[1].rstrip(']'), np.exp(res.params[i]), *np.exp(res.conf_int().loc[i]))
            for i in res.params.index if i.startswith('C(model')]
    return pd.DataFrame(rows, columns=['model', f'{label}_or', f'{label}_lo', f'{label}_hi']).set_index('model')

unadj = fit(f'hits + misses ~ {ref}')
adj = fit(f'hits + misses ~ {ref} + C(Category) + C(year)')
year_only = fit(f'hits + misses ~ {ref} + C(year)')
cat_only = fit(f'hits + misses ~ {ref} + C(Category)')
or_table = (odds_ratios(unadj, 'unadjusted').join(odds_ratios(year_only, 'year_only'))
            .join(odds_ratios(cat_only, 'category_only')).join(odds_ratios(adj, 'adjusted')))
or_table['apps'] = cohort['model'].value_counts()
or_table = or_table.loc[['Paid', 'Free + Ads', 'Free + IAP', 'Free + Ads + IAP']]
or_table.to_csv(OUT + 'monetization_adjusted_odds_ratios.csv')
summary['multivariable_n'] = int(len(cohort))
summary['multivariable_reference'] = 'Free (no ads/IAP)'
print(f"n = {len(cohort):,} apps in {len(cells):,} cells; reference = plain Free")
or_table.round(2)

# %% [markdown]
# ## 5. Star-rating trend test inside review-count bands
# Cochran–Armitage tests a scored linear trend in the 100K+ proportion across the four ordered star bands.
# A negative z means the overall trend is downward; it does not require the rates to fall at every step. Wilson 95% intervals show how precisely each rate is known.

# %%
rated = df[df['Rating'].notna() & (df['Rating Count'] > 10) & (df['Rating Count'] <= 10_000)].copy()
rated['reviews'] = pd.cut(rated['Rating Count'], [10, 100, 1_000, 10_000], labels=['11–100', '101–1K', '1K–10K'])
rated['stars'] = pd.cut(rated['Rating'], [0, 2.999, 3.999, 4.499, 5.0], labels=['<3.0', '3.0–3.9', '4.0–4.4', '4.5–5.0'])
bands = (rated.groupby(['reviews', 'stars'], observed=True)['hit'].agg(hits='sum', apps='size').reset_index())
bands['hit_rate'] = bands['hits'] / bands['apps']
bands['ci_lo'], bands['ci_hi'] = proportion_confint(bands['hits'], bands['apps'], method='wilson')

def cochran_armitage(hits, n, scores=(0, 1, 2, 3)):
    hits, n, s = map(np.asarray, (hits, n, scores))
    N, p = n.sum(), hits.sum() / n.sum()
    t = (s * (hits - n * p)).sum()
    var = p * (1 - p) * ((s ** 2 * n).sum() - (s * n).sum() ** 2 / N)
    z = t / np.sqrt(var)
    return z, 2 * stats.norm.sf(abs(z))

trend = []
for band, g in bands.groupby('reviews', observed=True):
    z, p = cochran_armitage(g['hits'], g['apps'])
    rho, _ = stats.spearmanr(rated.loc[rated['reviews'] == band, 'Rating'],
                             rated.loc[rated['reviews'] == band, 'install_rank'])
    trend.append(dict(reviews=band, apps=int(g['apps'].sum()), trend_z=z, p=p, spearman_rho_stars_vs_rank=rho))
trend = pd.DataFrame(trend)
bands.to_csv(OUT + 'star_band_hit_rates_with_ci.csv', index=False)
trend.to_csv(OUT + 'star_trend_tests.csv', index=False)
print(bands.round(4).to_string(index=False)); trend.round(3)

# %% [markdown]
# ## 6. Ads and in-app purchases by content rating
# The data have no "made for children" flag. Content rating is the nearest recorded field, and "Everyone" only
# means the content is suitable for all ages.

# %%
df['ads_or_iap'] = df['Ad Supported'] | df['In App Purchases']
content = (df.groupby('Content Rating')
             .agg(apps=('hit', 'size'), ads=('Ad Supported', 'mean'), iap=('In App Purchases', 'mean'),
                  ads_or_iap=('ads_or_iap', 'mean'), hit_rate=('hit', 'mean'))
             .sort_values('apps', ascending=False))
content.to_csv(OUT + 'ads_iap_by_content_rating.csv')
content.round(3)

# %%
with open(OUT + 'robustness_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
summary
