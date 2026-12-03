# %% [markdown]
# # The App Gold Rush — who got noticed on Google Play, 2010–2020
# **Zeth Tang · CS133 · Fall 2026**
#
# Like the Titanic manifest lets us replay who survived the sinking, this June 2021 snapshot lets us replay a
# decade of Google Play: every app carries its release date, its business model and how many times it was installed.
#
# **Goal.** Reconstruct what happened to the store between 2010 and 2020, and find which factors are related to an
# app getting noticed (reaching 100K+ installs).
#
# | Scene | Question | Figure |
# |---|---|---|
# | 1 | How crowded did the store get? | 11 |
# | 2 | Did most apps get noticed? | 01 |
# | 3 | Which recorded factors are related to installs? | 13 |
# | 3b | Users read reviews before installing — do star ratings explain installs? | 14 |
# | 4 | Which business model did the winners use, and how did that change over time? | 02, 12 |
# | 5 | Which kinds of apps did users install most, year by year — and what comes next? | 16 |
# | 6 | Portrait of a winner | 15 |
#
# **Ground rules.** Installs measure *reach* (downloads), not usage or retention. Older apps had more time to
# collect installs, so success is always compared *within the same release year*. Apps removed before June 2021 are
# missing (survivorship). Every result is an association, not a cause.

# %%
from pathlib import Path
import json

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

DATA = Path('../data/processed')
FIG = Path('../figures')
clean = pd.read_parquet(DATA / 'google_play_clean.parquet')

GAME_GENRES = ['Action', 'Adventure', 'Arcade', 'Board', 'Card', 'Casino', 'Casual', 'Educational', 'Music',
               'Puzzle', 'Racing', 'Role Playing', 'Simulation', 'Sports', 'Strategy', 'Trivia', 'Word']
clean['group'] = np.where(clean['Category'].isin(GAME_GENRES), 'Games', 'Apps')
clean['hit'] = clean['Minimum Installs'] >= 100_000
clean['top'] = clean['Minimum Installs'] >= 1_000_000

COL = {'Paid': '#D55E00', 'Free (no ads/IAP)': '#E69F00', 'Free + Ads': '#56B4E9',
       'Free + IAP': '#009E73', 'Free + Ads + IAP': '#0072B2'}
INK, INK2, GRID, BLUE, VERM, GREY = '#222222', '#666666', '#e6e6e6', '#0072B2', '#D55E00', '#9AA3AD'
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


years = clean[clean['release_year'].between(2010, 2020)].copy()
years['release_year'] = years['release_year'].astype(int)
summary = {}

# %% [markdown]
# ## Scene 1 — How crowded did the store get?
# **Assumption:** if releases grew much faster than users' attention, getting noticed got harder.

# %%
rel = years.groupby('release_year').size()
hits_per_year = years[years.hit].groupby('release_year').size()
summary['releases_2010'] = int(rel[2010]); summary['releases_2020'] = int(rel[2020])
summary['release_growth_x'] = round(rel[2020] / rel[2010], 1)
print(f"Releases still listed in 2021: {rel[2010]:,} (2010) → {rel[2020]:,} (2020), ×{rel[2020]/rel[2010]:.0f}")

fig, ax = plt.subplots(figsize=(10, 5.2))
bars = ax.bar(rel.index, rel.values / 1000, color=BLUE, width=.72)
for x, v in rel.items():
    if x in (2010, 2015, 2020):
        ax.text(x, v / 1000 + 8, f'{v/1000:,.0f}K' if v >= 10_000 else f'{v/1000:.1f}K', ha='center',
                fontsize=10.5, fontweight='bold')
ax.set_ylabel('New apps released (thousands)')
ax.set_xticks(rel.index)
ax.grid(axis='x', visible=False)
ax.set_title(f'The flood: {rel[2020]/rel[2010]:.0f}× more new apps in 2020 than in 2010')
footer(fig, 'apps still listed in June 2021; removed apps are missing, so early years are undercounted')
fig.savefig(FIG / '11_store_flood.png'); plt.show()

# %% [markdown]
# **What it shows.** New releases grew from 4.6K in 2010 to 545K in 2020. **Verdict:** confirmed — the store
# became far more crowded (partly overstated because removed early apps are missing).
#
# ## Scene 3 — Which recorded factors are related to installs?
# One common, descriptive scale: squared Spearman ρ for numeric columns and Kruskal–Wallis ε² for group columns,
# both on install rank (0 = no association, 1 = perfect). This is a screen, not explained variance.

# %%
y = clean['install_rank'].rank().to_numpy(); yc = y - y.mean()


def eps2(g):
    s = pd.DataFrame({'g': pd.Series(g).astype(str).to_numpy(), 'y': yc}).groupby('g').y.agg(['sum', 'count'])
    return float(((s['sum'] ** 2) / s['count']).sum() / (yc ** 2).sum())


def rho(col):
    m = clean[col].notna()
    return stats.spearmanr(clean.loc[m, col], clean.loc[m, 'install_rank'])[0], m.mean()


screen = []
for col, label, when in [('Rating Count', 'Number of ratings', 'two-way'), ('release_year', 'Release year', 'age'),
                         ('Rating', 'Star rating', 'two-way'), ('size_mb', 'App size', 'launch'),
                         ('Price', 'Price', 'launch')]:
    r, cov = rho(col)
    screen.append(dict(variable=label, strength=r ** 2, spearman=r, coverage=cov, when=when))
for col, label, when in [('monetization', 'Monetization model (5)', 'launch*'), ('Category', 'Category', 'launch'),
                         ('Ad Supported', 'Has ads', 'launch*'), ('In App Purchases', 'Has in-app purchases', 'launch*'),
                         ('Content Rating', 'Content rating', 'launch'), ('Editors Choice', "Editors' Choice", 'after')]:
    screen.append(dict(variable=label, strength=eps2(clean[col]), spearman=np.nan, coverage=1.0, when=when))
screen = pd.DataFrame(screen).sort_values('strength')
screen.to_csv(DATA / 'association_screen.csv', index=False)
print(screen.round(3).to_string(index=False))

WHEN_COL = {'two-way': VERM, 'age': GREY, 'launch*': BLUE, 'launch': '#56B4E9', 'after': '#CC79A7'}
WHEN_LAB = {'two-way': 'Reviews: seen before install AND grow with installs (two-way)',
            'age': 'Age: older apps had more time', 'launch*': 'Business model (recorded 2021, may change later)',
            'launch': 'Set at launch', 'after': 'Given after success'}
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(screen.variable, screen.strength, color=[WHEN_COL[w] for w in screen.when], height=.66)
for i, (v, w) in enumerate(zip(screen.strength, screen.when)):
    ax.text(v + .008, i, f'{v:.3f}', va='center', fontsize=10)
ax.set_xlabel('Strength of association with install rank (ρ² or ε², 0–1)')
ax.grid(axis='y', visible=False); ax.set_xlim(0, .8)
handles = [mpl.patches.Patch(color=WHEN_COL[k], label=WHEN_LAB[k]) for k in ['two-way', 'age', 'launch*', 'launch', 'after']]
ax.legend(handles=handles, loc='lower right', frameon=False, fontsize=9.5)
ax.set_title('Reviews and age relate most — business model leads the launch choices')
footer(fig, 'descriptive screen, not causal; star rating covers the 53% of apps that are rated')
fig.savefig(FIG / '13_what_relates_to_installs.png'); plt.show()

# %% [markdown]
# **What it shows.** Number of ratings is by far the strongest (0.70) but it is two-way: users see it before
# installing, and every install can add a rating. Release year (0.12) is mostly an age effect. Among the things a
# developer chooses, the **monetization model (0.097)** is strongest, ahead of category (0.064); price, size and
# content rating barely matter (< 0.005). **Verdict:** the next questions are reviews (do they explain it?) and
# monetization.
#
# ## Scene 3b — Users read reviews before installing. Do star ratings explain installs?
# **Assumption:** if users choose by stars, then among apps with a *similar number of ratings*, higher-rated apps
# should reach 100K+ more often.

# %%
rated = clean[clean['Rating'].notna() & (clean['Rating Count'] > 0)].copy()
rated['reviews'] = pd.cut(rated['Rating Count'], [10, 100, 1000, 10000], labels=['11–100', '101–1K', '1K–10K'])
rated['stars'] = pd.cut(rated['Rating'], [0, 3, 4, 4.5, 5.01], right=False, labels=['<3.0', '3.0–3.9', '4.0–4.4', '4.5–5.0'])
stars = (rated.dropna(subset=['reviews']).groupby(['reviews', 'stars'], observed=True)
         .agg(apps=('hit', 'size'), hit_rate=('hit', 'mean')).reset_index())
stars.to_csv(DATA / 'hit_rate_by_stars_within_reviews.csv', index=False)
print(stars.assign(hit_rate=lambda d: (d.hit_rate * 100).round(1)).to_string(index=False))

STAR_COL = ['#c6dbef', '#6baed6', '#2171b5', '#08306b']
fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=False)
for ax, (band, g) in zip(axes, stars.groupby('reviews', observed=True)):
    b = ax.bar(g.stars.astype(str), g.hit_rate * 100, color=STAR_COL, width=.7)
    for rect, v, n in zip(b, g.hit_rate * 100, g.apps):
        ax.text(rect.get_x() + rect.get_width() / 2, v, f'{v:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
    ax.set_title(f'{band} ratings', fontsize=12.5)
    ax.set_xlabel('Star rating'); ax.grid(axis='x', visible=False)
    ax.set_ylim(0, max(g.hit_rate * 100) * 1.2)
axes[0].set_ylabel('Share reaching 100K+ installs (%)')
fig.suptitle('At the same number of ratings, 4.5–5.0★ apps are the LEAST likely to reach 100K+',
             x=.01, ha='left', fontsize=15, fontweight='bold', y=1.03)
footer(fig, 'not proof that stars reduce installs: small-app 5★ inflation and different review rates are likely', y=-.05)
fig.savefig(FIG / '14_stars_within_review_bands.png'); plt.show()

# %% [markdown]
# **What it shows.** In every band the 4.5–5.0★ apps have the lowest 100K+ rate (e.g. 9.8% vs 22.6–29.2% at
# 101–1K ratings). **Verdict:** not supported — in this data a better star rating does not go with more installs.
# This does not prove ratings hurt downloads: small apps collect friendly 5★ ratings, and apps differ in how many
# users leave a rating.
#
# ## Scene 4 — Which business model did the winners use, and how did that change?
# **Assumption:** if the market moved to "free, then earn later", paid apps should fade and ads + in-app purchases
# should grow among the apps that got noticed.

# %%
by_year = years.groupby('release_year')
hits = years[years.hit].groupby('release_year')
biz = pd.DataFrame({
    'paid_of_releases': by_year.apply(lambda d: (d.monetization == 'Paid').mean()),
    'adsiap_of_releases': by_year.apply(lambda d: (d.monetization == 'Free + Ads + IAP').mean()),
    'paid_of_hits': hits.apply(lambda d: (d.monetization == 'Paid').mean()),
    'adsiap_of_hits': hits.apply(lambda d: (d.monetization == 'Free + Ads + IAP').mean()),
})
biz.to_csv(DATA / 'business_model_by_release_year.csv')
print((biz * 100).round(1).to_string())
summary = {**summary, **{f'{k}_{y_}': round(float(biz.loc[y_, k]) * 100, 1) for k in biz.columns for y_ in (2010, 2020)}}

fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
for ax, (kind, title) in zip(axes, [('releases', 'Share of ALL new apps'), ('hits', 'Share of apps that reached 100K+')]):
    for key, name, mk in [('paid', 'Paid', 's'), ('adsiap', 'Free + Ads + IAP', 'o')]:
        s = biz[f'{key}_of_{kind}'] * 100
        ax.plot(s.index, s.values, color=COL[name], lw=2.2, marker=mk, ms=5)
        last = f'{s.iloc[-1]:.0f}%' if s.iloc[-1] >= 1 else f'{s.iloc[-1]:.1f}%'
        ax.text(2020.25, s.iloc[-1], f'{name} {last}', color=INK, va='center', fontsize=10)
        ax.text(2009.75, s.iloc[0], f'{s.iloc[0]:.0f}%', color=INK, va='center', ha='right', fontsize=10)
    ax.set_title(title, fontsize=13); ax.set_xlim(2009, 2023.2); ax.set_xticks(range(2010, 2021, 2))
axes[0].set_ylabel('% of that release year')
fig.suptitle('Paid apps faded; free apps with ads + in-app purchases took a growing share of the hits',
             x=.01, ha='left', fontsize=15, fontweight='bold', y=1.03)
footer(fig, 'monetization recorded June 2021, so some apps may have added ads/IAP after launch', y=-.04)
fig.savefig(FIG / '12_business_model_shift.png'); plt.show()

# %% [markdown]
# **What it shows.** Paid apps fell from 17% of 2010 releases to 1% of 2020 releases. Free + Ads + IAP is only
# ~5% of 2020 releases yet 30% of that year's 100K+ apps (up from 17% in 2010). Together with Chart 02 (2.5% of paid
# apps vs 32.1% of Free + Ads + IAP apps reach 100K+; paid vs plain free r = 0.04, paid vs Free + Ads + IAP r = 0.61)
# and Chart 06 (free ahead in 41 of 45 categories), **verdict:** confirmed as an association. Direction is unknown:
# popular apps may have added ads/IAP later.
#
# ## Scene 5 — Which kinds of apps did users install most, year by year?
# Installs pile up over time, so we cannot compare 2012 apps with 2020 apps directly. Instead, within each release
# year, we ask: **of the apps that reached 100K+, what share came from each category?** Each popular app counts
# once, so a few giant apps cannot dominate.

# %%
hit_counts = years[years.hit & years.release_year.between(2011, 2020)].groupby(['release_year', 'Category']).size().unstack(fill_value=0)
hit_share = hit_counts.div(hit_counts.sum(axis=1), axis=0)
hit_share.to_csv(DATA / 'category_share_of_hits_by_year.csv')
early, late = hit_share.loc[2011:2013].mean(), hit_share.loc[2018:2020].mean()
change = ((late - early) * 100).sort_values()
print('Rising:', change.tail(6).round(1).to_dict()); print('Falling:', change.head(6).round(1).to_dict())
tau = {c: stats.kendalltau(hit_share.index, hit_share[c])[0] for c in hit_share.columns}

# Forecast: damped trend on hit shares. Damping tuned by rolling one-step validation (2015–2018), tested on
# untouched 2019–2020 against a naive "same as 2018" baseline, then refit through 2020 to forecast 2021–2022.
W = hit_share.T  # rows = categories, columns = years


def damped(row, end, target, d, start=2011):
    yrs = np.arange(start, end + 1)
    slope = np.polyfit(yrs, row[yrs].to_numpy(), 1)[0]
    return row[end] + d * slope * (target - end)


def norm(p):
    p = p.clip(lower=0); return p / p.sum()


cv = {}
for d in np.round(np.arange(0, 1.01, .05), 2):
    errs = []
    for t in range(2015, 2019):
        p = norm(W.apply(lambda r: damped(r, t - 1, t, d), axis=1)); errs.append((p - W[t]).abs().mean())
    cv[d] = np.mean(errs)
best_d = min(cv, key=cv.get)
test = []
for t in (2019, 2020):
    damp = norm(W.apply(lambda r: damped(r, 2018, t, best_d), axis=1)); naive = W[2018]
    test.append(dict(year=t, damped_mae=(damp - W[t]).abs().mean() * 100, naive_mae=(naive - W[t]).abs().mean() * 100))
test = pd.DataFrame(test)
mae_d, mae_n = test.damped_mae.mean(), test.naive_mae.mean()
rmse = np.sqrt(np.mean([((norm(W.apply(lambda r: damped(r, 2018, t, best_d), axis=1)) - W[t]) ** 2).mean() for t in (2019, 2020)]))
fc = pd.DataFrame({yr: norm(W.apply(lambda r: damped(r, 2020, yr, best_d), axis=1)) for yr in (2021, 2022)})
fc['change_pp'] = (fc[2022] - W[2020]) * 100
fc.to_csv(DATA / 'category_hit_share_forecast.csv')
print(f'damping={best_d}; 2019–2020 test MAE: damped {mae_d:.2f} pp vs naive {mae_n:.2f} pp; RMSE {rmse*100:.2f} pp')
print('Forecast 2020→2022 biggest rises:', fc.change_pp.sort_values().tail(4).round(2).to_dict())
print('Forecast 2020→2022 biggest falls:', fc.change_pp.sort_values().head(4).round(2).to_dict())

rising = list(change.tail(4).index[::-1]); falling = list(change.head(4).index)
fig, axes = plt.subplots(2, 4, figsize=(14, 6.4), sharex=True)
for ax, cat in zip(axes.flat, rising + falling):
    up = cat in rising; c = BLUE if up else VERM
    s = hit_share[cat] * 100
    ax.plot(s.index, s.values, color=c, lw=2, marker='o' if up else 's', ms=4)
    ax.plot([2020, 2021, 2022], [s.iloc[-1], fc.loc[cat, 2021] * 100, fc.loc[cat, 2022] * 100], color=c, lw=2, ls='--')
    ax.set_title(('▲ ' if up else '▼ ') + cat, fontsize=12, color=INK)
    ax.text(.03, .9, f'{s.loc[2011:2013].mean():.1f}% → {s.loc[2018:2020].mean():.1f}%', transform=ax.transAxes,
            fontsize=9.5, color=INK2)
    ax.set_ylim(0, max(s.max(), fc.loc[cat, 2022] * 100) * 1.3); ax.set_xticks([2012, 2016, 2020, 2022])
for ax in axes[:, 0]:
    ax.set_ylabel('% of that year’s 100K+ apps')
fig.suptitle('Users’ installs shifted from reading and learning apps to entertainment and games',
             x=.01, ha='left', fontsize=15, fontweight='bold', y=1.02)
footer(fig, f'solid = actual share of each release year’s 100K+ apps; dashed = damped-trend forecast '
            f'(2019–20 test error {mae_d:.2f} pp vs {mae_n:.2f} pp for "same as 2018")', y=-.03)
fig.tight_layout(); fig.savefig(FIG / '16_what_users_installed_by_year.png'); plt.show()

summary.update(dict(rising={k: round(v, 1) for k, v in change.tail(6).items()},
                    falling={k: round(v, 1) for k, v in change.head(6).items()},
                    hit_forecast_damping=best_d, hit_forecast_mae_damped=round(mae_d, 2),
                    hit_forecast_mae_naive=round(mae_n, 2), hit_forecast_rmse=round(rmse * 100, 2),
                    hit_forecast_top_rises=fc.change_pp.sort_values().tail(4).round(2).to_dict(),
                    hit_forecast_top_falls=fc.change_pp.sort_values().head(4).round(2).to_dict()))

# %% [markdown]
# **What it shows.** Comparing 2011–13 with 2018–20, the share of each year's popular apps rose most for
# Entertainment, Simulation, Action and Adventure, and fell most for Books & Reference, Education, News & Magazines
# and Lifestyle. The forecast expects these shifts to continue slowly. **Verdict:** confirmed — users' installs
# moved toward entertainment and games. Caveat: survivorship, and installs are counted up to June 2021, not per year.
#
# ## Scene 6 — Portrait of a winner (top 2%, 1M+ installs)

# %%
top, rest = clean[clean.top], clean[~clean.top]
traits = pd.DataFrame({
    'Free + Ads + IAP': [(top.monetization == 'Free + Ads + IAP').mean(), (rest.monetization == 'Free + Ads + IAP').mean()],
    'Free + Ads only': [(top.monetization == 'Free + Ads').mean(), (rest.monetization == 'Free + Ads').mean()],
    'A game': [(top.group == 'Games').mean(), (rest.group == 'Games').mean()],
    'Free, no ads/IAP': [(top.monetization == 'Free (no ads/IAP)').mean(), (rest.monetization == 'Free (no ads/IAP)').mean()],
    'Paid': [(top.monetization == 'Paid').mean(), (rest.monetization == 'Paid').mean()],
}, index=['top', 'rest']).T * 100
traits.to_csv(DATA / 'top_app_profile.csv')
med = dict(size_top=float(top.size_mb.median()), size_rest=float(rest.size_mb.median()),
           year_top=int(top.release_year.median()), year_rest=int(rest.release_year.median()), n_top=int(len(top)))
summary.update({'top_profile': traits.round(1).to_dict(), **med})
print(traits.round(1)); print(med)

fig, ax = plt.subplots(figsize=(10, 4.8))
order = traits.index[::-1]
for i, t in enumerate(order):
    a, b = traits.loc[t, 'rest'], traits.loc[t, 'top']
    ax.plot([a, b], [i, i], color='#c8ced6', lw=3, zorder=1)
    ax.scatter(a, i, s=90, color=GREY, zorder=2); ax.scatter(b, i, s=110, color=BLUE, marker='D', zorder=3)
    fmt = lambda v: f'{v:.0f}%' if v >= 1 else f'{v:.1f}%'
    ax.text(b + (1.6 if b >= a else -1.6), i, fmt(b), color=BLUE, fontweight='bold', va='center', ha='left' if b >= a else 'right', fontsize=10.5)
    ax.text(a + (-1.6 if b >= a else 1.6), i, fmt(a), color=INK2, va='center', ha='right' if b >= a else 'left', fontsize=10.5)
ax.set_yticks(range(len(order))); ax.set_yticklabels(order); ax.grid(axis='y', visible=False)
ax.set_xlim(-6, 62); ax.set_ylim(-.6, len(order) - .4); ax.set_xlabel('% of apps with this trait')
ax.scatter([], [], color=BLUE, marker='D', label=f'Top 2% (1M+ installs, n = {len(top):,})')
ax.scatter([], [], color=GREY, label='All other apps'); ax.legend(frameon=False, loc='lower right', bbox_to_anchor=(1, .02))
ax.set_title('A typical winner: a free app earning from ads + in-app purchases')
footer(fig, f'median size {med["size_top"]:.0f} MB vs {med["size_rest"]:.0f} MB; median release year {med["year_top"]} vs {med["year_rest"]}; shared traits, not proven reasons')
fig.savefig(FIG / '15_portrait_of_a_winner.png'); plt.show()

# %%
(DATA / 'gold_rush_summary.json').write_text(json.dumps(summary, indent=2, default=float))
print(json.dumps(summary, indent=1, default=float)[:3000])
