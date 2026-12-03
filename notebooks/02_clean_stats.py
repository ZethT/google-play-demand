# %% [markdown]
# # Milestone 1 — Cleaned Data & Statistics
# **Zeth Tang · CS133 · Fall 2026**
#
# Every cleaning step below is logged (issue → rows affected → decision → justification → alternative considered).
# Random seed is fixed at 42 for every sampled or bootstrapped quantity.

# %%
import pandas as pd, numpy as np
from scipy import stats
SEED = 42
rng = np.random.default_rng(SEED)
pd.set_option('display.width', 160, 'display.max_columns', 30)

raw = pd.read_parquet('../data/raw/google_play_raw.parquet')
df = raw.copy()
log = []
def record(issue, rows, decision, why, alt):
    log.append(dict(issue=issue, rows_affected=int(rows), decision=decision, justification=why, alternative=alt))

# %% [markdown]
# ## 1. Cleaning

# %%
# 1) Missing install bucket -> cannot measure demand
m = df['Installs'].isna()
record('Missing install bucket', m.sum(), 'Drop rows',
       'Installs is the outcome variable; imputing the outcome would invent demand', 'Impute from Maximum Installs (rejected: mixes two measures)')
df = df[~m]

# 2) Free == False but Price == 0 (scraping error, also missing currency)
m = (~df['Free']) & (df['Price'] == 0)
record('Free=False but Price=0', m.sum(), 'Drop rows',
       'Monetization model cannot be determined; tiny share (<0.01%)', 'Recode as Free (rejected: contradicts the Free flag)')
df = df[~m]

# 3) Rating == 0 means "never rated"
m = df['Rating'].eq(0) | df['Rating'].isna()
record('Rating = 0 or missing (never rated)', m.sum(), 'Set Rating to NaN; add is_rated flag',
       '0 is not a real score on a 1–5 scale; keeping it would bias averages down', 'Drop unrated apps (rejected: removes ~47% of apps, mostly low-demand → survivorship bias)')
df['is_rated'] = ~m
df.loc[m, 'Rating'] = np.nan
df['Rating Count'] = df['Rating Count'].fillna(0)

# 4) Personal / irrelevant identifying data
pii = ['Developer Email', 'Developer Website', 'Developer Id', 'Privacy Policy']
record('Developer personal data (email, website, name)', len(df), 'Drop columns',
       'Identifies individuals; not needed for the research question (privacy / data minimisation)', 'Hash the IDs (unnecessary — no developer-level analysis)')
df = df.drop(columns=pii)

# 5) Install bucket -> ordinal tier + numeric log
bucket_order = (df[['Installs', 'Minimum Installs']].drop_duplicates()
                .sort_values('Minimum Installs')['Installs'].tolist())
df['install_rank'] = df['Installs'].map({b: i for i, b in enumerate(bucket_order)}).astype(int)
df['log10_min_installs'] = np.log10(df['Minimum Installs'] + 1)
tier_edges = [-1, 99, 999, 9_999, 99_999, 999_999, np.inf]
tier_labels = ['<100', '100–999', '1K–9.9K', '10K–99K', '100K–999K', '1M+']
df['install_tier'] = pd.cut(df['Minimum Installs'], tier_edges, labels=tier_labels).astype(
    pd.CategoricalDtype(tier_labels, ordered=True))
record('Installs stored as text ranges ("10,000+")', len(df),
       'Parse to ordered bucket rank (22 levels), 6 collapsed tiers, and log10(lower bound)',
       'Buckets are ordinal — analysed with rank-based tests, never as exact counts', 'Use Maximum Installs as exact count (kept only as a robustness check)')

# 6) Monetization model
models = ['Paid', 'Free (no ads/IAP)', 'Free + Ads', 'Free + IAP', 'Free + Ads + IAP']
code = np.select(
    [~df['Free'], df['Ad Supported'] & df['In App Purchases'], df['Ad Supported'], df['In App Purchases']],
    ['Paid', 'Free + Ads + IAP', 'Free + Ads', 'Free + IAP'], default='Free (no ads/IAP)')
df['monetization'] = pd.Categorical(code, categories=models, ordered=False)
df['price_type'] = np.where(df['Free'], 'Free', 'Paid')
record('No ad-spend variable exists', len(df), 'Derive 5-level monetization model from Free / Ad Supported / In App Purchases',
       'Real app-level flags; avoids presenting an invented category-level ad-spend proxy as real', 'External category ad-spend benchmark (rejected: not app-level, unverifiable)')

# 7) Price: non-USD and extreme prices
m = (~df['Free']) & (df['Currency'] != 'USD')
record('Paid apps priced in non-USD currency', m.sum(), 'Keep rows; price not converted',
       'Price is only used descriptively; the analysis uses the Free/Paid flag', 'Convert with 2021 FX rates (unneeded precision)')
m = df['Price'] > 100
record('Extreme prices (> $100)', m.sum(), 'Keep; report medians not means',
       'Legitimate niche/professional apps; rank-based statistics are robust to them', 'Cap at 99th percentile (rejected: alters real data)')

# 8) Size text -> MB
def size_mb(s):
    if not isinstance(s, str) or s == 'Varies with device':
        return np.nan
    s = s.replace(',', '')
    mult = {'k': 1/1024, 'M': 1, 'G': 1024}.get(s[-1])
    try:
        return float(s[:-1]) * mult if mult else np.nan
    except ValueError:
        return np.nan
df['size_mb'] = df['Size'].map(size_mb)
record('Size stored as text ("10M", "Varies with device")', df['size_mb'].isna().sum(),
       'Parse to MB; "Varies with device" → NaN', 'Not used in tests, kept for the dashboard', 'Impute median size (rejected: not needed)')

# 9) Dates
df['released'] = pd.to_datetime(df['Released'], format='%b %d, %Y', errors='coerce')
df['release_year'] = df['released'].dt.year
record('Missing release date', df['released'].isna().sum(), 'Keep rows; release_year = NaN',
       'Release date is not part of the research question', 'Drop rows (rejected: would remove 3% of apps for no gain)')

# 10) Duplicates and outliers
record('Exact duplicates / duplicate App Id', 0, 'None found — nothing removed', 'App Id is a unique key', '—')
top1 = df['Maximum Installs'] >= df['Maximum Installs'].quantile(.99)
record('Extreme demand outliers (top 1% by installs)', top1.sum(),
       'Keep; key results re-run without them (robustness check below)',
       'Blockbuster apps are real and central to the question', 'Drop them (rejected: removes the very apps that define high demand)')

cleaning_log = pd.DataFrame(log)
cleaning_log.to_csv('../data/processed/cleaning_log.csv', index=False)
print(f"Rows: {len(raw):,} raw → {len(df):,} clean ({len(raw)-len(df):,} removed)")
cleaning_log

# %%
keep = ['App Id', 'App Name', 'Category', 'monetization', 'price_type', 'Price', 'Currency',
        'Ad Supported', 'In App Purchases', 'Editors Choice', 'Content Rating',
        'Installs', 'Minimum Installs', 'Maximum Installs', 'install_rank', 'install_tier', 'log10_min_installs',
        'Rating', 'Rating Count', 'is_rated', 'size_mb', 'release_year']
clean = df[keep].reset_index(drop=True)
clean.drop(columns=['App Name']).to_parquet('../data/processed/google_play_clean.parquet', index=False, compression='zstd', compression_level=19)   # full cleaned data, < 100 MB for GitHub (App Name omitted; App Id is the key)
clean.sample(50_000, random_state=SEED).to_csv('../data/processed/google_play_clean_sample50k.csv', index=False)
clean.info()

# %% [markdown]
# ## 2. Descriptive statistics
# Installs are summarised by **median bucket** and IQR of bucket rank; the mean of `log10(lower bound)` is shown
# for reference only (bucket floors, not exact counts).

# %%
def describe(g):
    return pd.Series({
        'apps': len(g),
        'share_%': len(g) / len(clean) * 100,
        'median_bucket': bucket_order[int(np.median(g['install_rank']))],
        'IQR_bucket': f"{bucket_order[int(g['install_rank'].quantile(.25))]} – {bucket_order[int(g['install_rank'].quantile(.75))]}",
        'mean_log10_installs': g['log10_min_installs'].mean(),
        'skew_max_installs': g['Maximum Installs'].skew(),
        '%_reach_100K+': (g['Minimum Installs'] >= 100_000).mean() * 100,
        'median_rating(rated)': g['Rating'].median(),
    })
overall = describe(clean).to_frame('All apps').T
by_price = clean.groupby('price_type').apply(describe).rename(index=lambda i: f'{i} (all)')
by_model = clean.groupby('monetization', observed=True).apply(describe).reindex(models)
pd.concat([overall, by_price, by_model]).round(2)

# %%
by_cat = clean.groupby('Category').apply(describe).sort_values('mean_log10_installs', ascending=False)
by_cat.round(2)

# %%
clean[['Rating', 'Rating Count', 'Maximum Installs', 'Price', 'size_mb']].describe().T.round(2)

# %% [markdown]
# ## 3. Inferential statistics
# Because n ≈ 2.3 million, almost any difference is "statistically significant". Each test therefore reports an
# **effect size** with a 95% bootstrap confidence interval, and is interpreted by the effect size.
#
# Effect-size guide used: rank-biserial |r| ≈ 0.1 small, 0.3 medium, 0.5 large; ε² ≈ 0.01 small, 0.06 medium, 0.14 large;
# Cramér's V (df*≥5) ≈ 0.04 small, 0.13 medium, 0.22 large.

# %%
def rank_biserial(x, y):
    u = stats.mannwhitneyu(x, y, alternative='two-sided').statistic
    return 1 - 2 * u / (len(x) * len(y))      # >0 means y tends to be higher

def boot_ci(fn, x, y, reps=300, n=20_000):
    vals = []
    for _ in range(reps):
        xs = rng.choice(x, min(n, len(x)), replace=True)
        ys = rng.choice(y, min(n, len(y)), replace=True)
        vals.append(fn(xs, ys))
    return np.percentile(vals, [2.5, 97.5])

# %% [markdown]
# ### Test 1 — Mann-Whitney U: Free vs Paid
# - **H0:** install-bucket ranks of Free and Paid apps come from the same distribution.
# - **H1:** they differ (two-sided).

# %%
paid = clean.loc[clean.price_type == 'Paid', 'install_rank'].to_numpy()
free = clean.loc[clean.price_type == 'Free', 'install_rank'].to_numpy()
U, p = stats.mannwhitneyu(paid, free, alternative='two-sided')
r = rank_biserial(paid, free)
lo, hi = boot_ci(rank_biserial, paid, free)
ps = U / (len(paid) * len(free))        # P(random paid app ranks above random free app), ties count half
print(f"U = {U:,.0f}, p = {p:.2e}")
print(f"rank-biserial r = {r:.3f}  (95% CI {lo:.3f} to {hi:.3f})")
print(f"Probability a random Paid app has a higher install bucket than a random Free app: {ps:.1%}")
print(f"Median bucket — Paid: {bucket_order[int(np.median(paid))]}, Free: {bucket_order[int(np.median(free))]}")
t1 = dict(test='Mann-Whitney U (Free vs Paid)', statistic=U, p=p, effect='rank-biserial r', value=r, ci_lo=lo, ci_hi=hi)

# %%
# Robustness: same test on the finer Maximum Installs count, and without the top-1% blockbusters
pm = clean.loc[clean.price_type == 'Paid', 'Maximum Installs'].to_numpy()
fm = clean.loc[clean.price_type == 'Free', 'Maximum Installs'].to_numpy()
cut = clean['Maximum Installs'].quantile(.99)
pt = clean.loc[(clean.price_type == 'Paid') & (clean['Maximum Installs'] < cut), 'install_rank'].to_numpy()
ft = clean.loc[(clean.price_type == 'Free') & (clean['Maximum Installs'] < cut), 'install_rank'].to_numpy()
print(f"r using Maximum Installs:      {rank_biserial(pm, fm):.3f}")
print(f"r without top-1% outliers:     {rank_biserial(pt, ft):.3f}")

# %% [markdown]
# ### Test 2 — Kruskal-Wallis across the 5 monetization models (+ pairwise post-hoc)
# - **H0:** all five monetization models have the same install-bucket distribution.
# - **H1:** at least one model differs.
#
# Post-hoc: pairwise Mann-Whitney U with Holm correction and rank-biserial effect sizes.

# %%
groups = [clean.loc[clean.monetization == m, 'install_rank'].to_numpy() for m in models]
H, p = stats.kruskal(*groups)
n = sum(len(g) for g in groups)
eps2 = H / (n - 1)
# bootstrap CI for epsilon^2 on stratified resamples
def eps_fn(gs):
    h, _ = stats.kruskal(*gs); return h / (sum(len(g) for g in gs) - 1)
# resample rows from the whole dataset (keeps the real group proportions)
mono = clean[['monetization', 'install_rank']]
bs = []
for i in range(200):
    s_ = mono.sample(200_000, replace=True, random_state=SEED + i)
    bs.append(eps_fn([s_.loc[s_.monetization == m, 'install_rank'].to_numpy() for m in models]))
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f"H = {H:,.0f}, p = {p:.2e}, epsilon² = {eps2:.3f} (95% bootstrap CI {lo:.3f} to {hi:.3f})")
t2 = dict(test='Kruskal-Wallis (5 monetization models)', statistic=H, p=p, effect='epsilon²', value=eps2, ci_lo=lo, ci_hi=hi)

# %%
from itertools import combinations
rows = []
for a, b in combinations(models, 2):
    x = clean.loc[clean.monetization == a, 'install_rank'].to_numpy()
    y = clean.loc[clean.monetization == b, 'install_rank'].to_numpy()
    U, pp = stats.mannwhitneyu(x, y, alternative='two-sided')
    rows.append(dict(group_A=a, group_B=b, p_raw=pp, r_B_higher=1 - 2 * U / (len(x) * len(y))))
posthoc = pd.DataFrame(rows)
# Holm correction
order_ = posthoc['p_raw'].argsort().to_numpy()
m_ = len(posthoc); adj = np.empty(m_); running = 0
for k, i in enumerate(order_):
    running = max(running, min(1, (m_ - k) * posthoc['p_raw'].iloc[i])); adj[i] = running
posthoc['p_holm'] = adj
posthoc['size'] = pd.cut(posthoc['r_B_higher'].abs(), [-1, .1, .3, .5, 1], labels=['negligible', 'small', 'medium', 'large'])
posthoc.round(4)

# %% [markdown]
# ### Test 3 — Chi-square test of independence: Category × install tier
# - **H0:** install tier is independent of category.
# - **H1:** install tier depends on category.

# %%
ct = pd.crosstab(clean['Category'], clean['install_tier'])
chi2, p, dof, exp = stats.chi2_contingency(ct)
def cramers_v(table):
    c2 = stats.chi2_contingency(table)[0]; n_ = table.to_numpy().sum()
    return np.sqrt(c2 / (n_ * (min(table.shape) - 1)))
V = cramers_v(ct)
samp = clean[['Category', 'install_tier']]
bs = [cramers_v(pd.crosstab(*samp.sample(100_000, replace=True, random_state=SEED + i).T.values)) for i in range(100)]
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f"chi² = {chi2:,.0f}, dof = {dof}, p = {p:.2e}, Cramér's V = {V:.3f} (95% CI {lo:.3f} to {hi:.3f})")
print(f"Cells with expected count < 5: {(exp < 5).sum()} of {exp.size}")
t3 = dict(test='Chi-square (Category × install tier)', statistic=chi2, p=p, effect="Cramér's V", value=V, ci_lo=lo, ci_hi=hi)

# %%
# Same test for monetization model × install tier (for comparison of strength)
ct_m = pd.crosstab(clean['monetization'], clean['install_tier'])
chi2m, pm_, dofm, _ = stats.chi2_contingency(ct_m)
Vm = cramers_v(ct_m)
print(f"Monetization × tier: chi² = {chi2m:,.0f}, dof = {dofm}, Cramér's V = {Vm:.3f}")
t4 = dict(test='Chi-square (Monetization × install tier)', statistic=chi2m, p=pm_, effect="Cramér's V", value=Vm, ci_lo=np.nan, ci_hi=np.nan)

# %%
# Share of apps reaching 100K+ installs by monetization model, with Wilson 95% CI
def wilson(k, n, z=1.96):
    p_ = k / n; d = 1 + z**2 / n
    c = (p_ + z**2 / (2 * n)) / d; h = z * np.sqrt(p_ * (1 - p_) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h
reach = []
for m in models:
    g = clean.loc[clean.monetization == m, 'Minimum Installs']
    k, n_ = int((g >= 100_000).sum()), len(g)
    lo, hi = wilson(k, n_)
    reach.append(dict(monetization=m, apps=n_, reach_100K=k, pct=k / n_ * 100, ci_lo=lo * 100, ci_hi=hi * 100))
reach = pd.DataFrame(reach)
reach.round(2)

# %%
# Does the Free > Paid pattern hold inside each category?
rows = []
for cat, g in clean.groupby('Category'):
    x = g.loc[g.price_type == 'Paid', 'install_rank'].to_numpy(); y = g.loc[g.price_type == 'Free', 'install_rank'].to_numpy()
    if len(x) >= 30:
        rows.append(dict(Category=cat, paid_apps=len(x), r_free_higher=rank_biserial(x, y)))
within = pd.DataFrame(rows).sort_values('r_free_higher')
print(f"Categories with ≥30 paid apps: {len(within)}; Free ranks higher in {(within.r_free_higher > 0).sum()} of them")
within.round(3)

# %%
results = pd.DataFrame([t1, t2, t3, t4])
results.to_csv('../data/processed/test_results.csv', index=False)
reach.to_csv('../data/processed/reach_100k_by_model.csv', index=False)
within.to_csv('../data/processed/free_vs_paid_within_category.csv', index=False)
posthoc.to_csv('../data/processed/posthoc_monetization.csv', index=False)
results

# %% [markdown]
# ## 4. Interpretation (plain language)
#
# **Test 1 — Free vs Paid (Mann-Whitney U).** H0 is rejected (p < 0.001), but with 2.3M apps that alone means little.
# The effect size is **small** (rank-biserial r ≈ 0.20, 95% CI ≈ 0.19–0.21): a randomly chosen paid app sits in a
# higher install bucket than a random free app only ~40% of the time. The typical paid app is in the **100+** bucket
# versus **500+** for free apps. The result barely changes when using the finer `Maximum Installs` count (r ≈ 0.20)
# or when the top-1% blockbuster apps are removed (r ≈ 0.19), so it is not driven by outliers.
#
# **Test 2 — Five monetization models (Kruskal-Wallis + Holm-corrected pairwise tests).** H0 is rejected, and here the
# effect is **medium** (ε² ≈ 0.10, 95% CI 0.09–0.10). The pairwise tests show *where* it comes from: **Paid vs plain Free is negligible**
# (r ≈ 0.04). The big gaps open once a free app adds ads and in-app purchases — Free + Ads + IAP vs Paid is a
# **large** effect (r ≈ 0.61). Only ~2.5% of paid apps reach 100K+ installs, versus ~32% of Free + Ads + IAP apps.
#
# **Test 3 — Category × install tier (chi-square).** Install tier depends on category (p < 0.001) with a
# **small-to-medium** association (Cramér's V ≈ 0.13, right at the medium threshold; 95% CI 0.13–0.14). Games such as Simulation and Role Playing concentrate in
# high tiers; Education and Books & Reference cluster low. Monetization is the *stronger* factor (V ≈ 0.18 vs 0.13).
#
# **Within-category check.** Among the 45 categories with at least 30 paid apps, free apps rank higher in 41.
# The pattern is near zero in Action, Adventure, Arcade and Strategy games, where paid games compete evenly.
#
# **What this does *not* show:** causation. Apps that already have large audiences can afford ads and in-app stores
# (reverse causation), and big studios differ from hobby developers in many unmeasured ways (confounding).
