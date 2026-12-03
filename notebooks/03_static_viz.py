# %% [markdown]
# # Milestone 2 — Static Visualization Story
# **Zeth Tang · CS133 · Fall 2026**
#
# Six charts tell one story: *demand is extremely skewed → monetization model is the strongest dividing line →
# category matters, but less → the free-vs-paid gap holds inside almost every category.*
#
# **Accessibility choices (apply to every chart)**
# - Categorical colours come from the **Okabe-Ito** colourblind-safe palette, one fixed colour per monetization
#   model on every chart (colour follows the entity). The five colours were checked with a CVD validator
#   (`figures/palette_validation.txt`): all pairs stay distinguishable under protanopia, deuteranopia and
#   tritanopia (worst ΔE 11.0, target ≥ 8).
# - Two of the colours are light (contrast < 3:1 on white), so **every bar is directly labelled** with its value
#   and name — colour is never the only cue.
# - Ordered data (install tiers, heatmap values) uses a **single-hue light→dark blue ramp**, never a rainbow.
# - A simulated colourblind view of the key chart is saved as `figures/cvd_check.png`.

# %%
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

clean = pd.read_parquet('../data/processed/google_play_clean.parquet')
models = ['Paid', 'Free (no ads/IAP)', 'Free + Ads', 'Free + IAP', 'Free + Ads + IAP']
COL = dict(zip(models, ['#D55E00', '#E69F00', '#56B4E9', '#009E73', '#0072B2']))
TIERS = ['<100', '100–999', '1K–9.9K', '10K–99K', '100K–999K', '1M+']
BLUES = mpl.colormaps['Blues'](np.linspace(0.25, 0.95, len(TIERS)))
INK, INK2, GRID = '#222222', '#666666', '#e6e6e6'
mpl.rcParams.update({
    'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK, 'text.color': INK,
    'xtick.color': INK2, 'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'axes.axisbelow': True,
    'axes.titleweight': 'bold', 'axes.titlesize': 14, 'axes.titlelocation': 'left', 'savefig.dpi': 200,
    'savefig.bbox': 'tight', 'figure.facecolor': 'white',
})
SOURCE = 'Source: Google Play Store snapshot, June 2021 (Kaggle gauthamp10), n = {:,} apps'.format(len(clean))
def footer(fig, extra='', y=-0.02):
    fig.text(0.01, y, SOURCE + (' · ' + extra if extra else ''), fontsize=8.5, color=INK2, ha='left')

# %% [markdown]
# ## Chart 1 — How skewed is demand?
# **Type:** bar chart over the 22 install buckets in their natural order (a histogram of an ordinal variable).
# **Why:** the buckets are ranges, so each gets one bar; the x-axis keeps Google's own bucket labels instead of
# pretending to be a continuous scale. **Y-axis** starts at zero (bar lengths must be honest).
# The median bucket is highlighted, everything else is grey, because the story is one point: *the typical app is tiny.*

# %%
counts = clean.groupby('install_rank')['Installs'].agg(['first', 'size'])
med = int(np.median(clean['install_rank']))
fig, ax = plt.subplots(figsize=(12, 5))
colors = ['#0072B2' if i == med else '#b9c3cc' for i in counts.index]
ax.bar(range(len(counts)), counts['size'] / 1000, color=colors, width=0.8)
def short(lbl):
    v = int(lbl.rstrip('+').replace(',', ''))
    for d, suf in [(1e9, 'B'), (1e6, 'M'), (1e3, 'K')]:
        if v >= d: return f"{v/d:g}{suf}+"
    return f"{v}+"
ax.set_xticks(range(len(counts)), [short(l) for l in counts['first']], rotation=45, ha='right')
ax.set_ylabel('Number of apps (thousands)')
ax.set_xlabel('Install bucket shown on Google Play')
below_1k = (clean['Minimum Installs'] < 1000).mean() * 100
ax.set_title(f'{below_1k:.0f}% of apps never reach 1,000 installs')
ax.text(med, counts['size'].iloc[med] / 1000 + 8, f"median app:\n{counts['first'].iloc[med]} installs",
        ha='center', va='bottom', color='#0072B2', fontweight='bold')
share_1m = (clean['Minimum Installs'] >= 1_000_000).mean() * 100
ax.annotate(f"only {share_1m:.1f}% of apps\nreach 1,000,000+", xy=(13.5, 40), xytext=(15, 160),
            arrowprops=dict(arrowstyle='->', color=INK2), color=INK, fontsize=10)
ax.grid(axis='x', visible=False)
footer(fig, 'Buckets are ranges, not exact counts', y=-0.08)
fig.savefig('../figures/01_install_distribution.png'); plt.show()

# %% [markdown]
# ## Chart 2 — Which monetization model reaches big audiences? (headline chart)
# **Type:** horizontal bar chart of the share of apps reaching 100K+ installs, with 95% Wilson confidence intervals.
# **Why:** a share is easy to read ("1 in 3 apps"), horizontal bars give room for long labels, and sorting by value
# makes the ranking visible. Each bar is labelled with its % and its sample size, so small groups are not over-read.
# **X-axis** starts at 0%.

# %%
reach = pd.read_csv('../data/processed/reach_100k_by_model.csv').set_index('monetization').reindex(models)
fig, ax = plt.subplots(figsize=(11, 5))
y = np.arange(len(models))
ax.barh(y, reach['pct'], color=[COL[m] for m in models], height=0.62)
ax.errorbar(reach['pct'], y, xerr=[reach['pct'] - reach['ci_lo'], reach['ci_hi'] - reach['pct']],
            fmt='none', ecolor=INK, capsize=3, lw=1)
for i, m in enumerate(models):
    ax.text(reach.loc[m, 'pct'] + 0.8, i, f"{reach.loc[m, 'pct']:.1f}%   (n = {reach.loc[m, 'apps']:,})",
            va='center', color=INK, fontsize=10.5)
ax.set_yticks(y, models)
ax.invert_yaxis()
ax.set_xlim(0, 42)
ax.set_xlabel('Share of apps with 100,000+ installs (%)')
ax.set_title('Free apps with ads AND in-app purchases are ~13× as likely as paid apps to reach 100K+ installs')
ax.grid(axis='y', visible=False)
footer(fig, 'Error bars: 95% Wilson CI (very narrow because n is large)')
fig.savefig('../figures/02_reach_100k_by_monetization.png'); plt.show()

# %% [markdown]
# ## Chart 3 — The full shape, not just one cut-off
# **Type:** 100% stacked horizontal bars of install tiers per monetization model.
# **Why:** chart 2 uses one threshold (100K+); a reader could ask whether a different cut-off changes the story.
# This chart shows the whole distribution, which a box plot would hide (box plots of bucketed data collapse to a few
# lines). The tiers are ordered, so they use a **single blue ramp, light = low demand → dark = high demand**.

# %%
dist = pd.crosstab(clean['monetization'], clean['install_tier'], normalize='index').reindex(models)[TIERS] * 100
fig, ax = plt.subplots(figsize=(12, 5.2))
left = np.zeros(len(models))
for j, t in enumerate(TIERS):
    vals = dist[t].to_numpy()
    ax.barh(models, vals, left=left, color=BLUES[j], edgecolor='white', linewidth=1.5, label=t, height=0.65)
    for i, v in enumerate(vals):
        if v >= 6:
            ax.text(left[i] + v / 2, i, f'{v:.0f}%', ha='center', va='center', fontsize=9.5,
                    color='white' if j >= 3 else INK)
    left += vals
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel('Share of apps in each install tier (%)')
ax.set_title('Paid and plain free apps cluster in the lowest tiers', pad=60)
ax.legend(title='Install tier (light = fewer installs, dark = more)', ncols=6, loc='lower center', bbox_to_anchor=(0.5, 1.0), frameon=False)
ax.grid(False)
footer(fig)
fig.savefig('../figures/03_tier_distribution_by_monetization.png'); plt.show()

# %% [markdown]
# ## Chart 4 — Demand by category
# **Type:** ranked dot plot of all 48 categories (share reaching 100K+ installs), with a reference line for the
# all-app average. **Why:** 48 bars would be heavy; dots on a shared axis are easier to compare and keep the long
# labels readable. Dot **size** shows how many apps the category has, so tiny categories are not over-read.

# %%
cat = clean.groupby('Category').agg(apps=('App Id', 'size'),
                                    pct=('Minimum Installs', lambda s: (s >= 100_000).mean() * 100)).sort_values('pct')
avg = (clean['Minimum Installs'] >= 100_000).mean() * 100
fig, ax = plt.subplots(figsize=(10, 13))
ax.hlines(cat.index, 0, cat['pct'], color='#d0d7de', lw=1.2)
ax.scatter(cat['pct'], cat.index, s=np.sqrt(cat['apps']) * 0.9 + 10, color='#0072B2', zorder=3,
           edgecolor='white', linewidth=1)
ax.axvline(avg, color=INK2, ls='--', lw=1)
ax.text(avg + 0.4, len(cat) - 0.5, f'all apps: {avg:.1f}%', color=INK2, fontsize=9.5, va='top')
for c in list(cat.index[-3:]) + list(cat.index[:3]):
    ax.text(cat.loc[c, 'pct'] + 0.8, c, f"{cat.loc[c, 'pct']:.0f}%", va='center', fontsize=9.5)
ax.set_xlabel('Share of apps with 100,000+ installs (%)')
ax.set_xlim(0, 40)
ax.set_title('Games (Simulation, Role Playing, Racing) reach big audiences\nmost often; Events, Business and Food & Drink least')
ax.grid(axis='y', visible=False)
ax.margins(y=0.01)
footer(fig, 'Dot size = number of apps')
fig.savefig('../figures/04_category_reach.png'); plt.show()

# %% [markdown]
# ## Chart 5 — Category × monetization heatmap
# **Type:** heatmap of share reaching 100K+, rows = the 20 largest categories, columns = monetization model.
# **Why:** shows the *interaction* — whether the monetization pattern repeats inside each category. Every cell is
# printed as a number (colour is never the only cue) and cells with fewer than 100 apps are left blank and marked.

# %%
top20 = clean['Category'].value_counts().head(20).index
sub = clean[clean['Category'].isin(top20)]
g = sub.groupby(['Category', 'monetization'], observed=True)['Minimum Installs']
pct = (g.apply(lambda s: (s >= 100_000).mean() * 100)).unstack()[models]
n = g.size().unstack()[models]
pct = pct.where(n >= 100)
pct = pct.loc[pct['Free + Ads + IAP'].sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(10, 11))
im = ax.imshow(pct.to_numpy(), cmap='Blues', vmin=0, vmax=60, aspect='auto')
for i in range(pct.shape[0]):
    for j in range(pct.shape[1]):
        v = pct.iat[i, j]
        ax.text(j, i, '<100 apps' if np.isnan(v) else f'{v:.0f}%', ha='center', va='center', fontsize=9,
                color=INK2 if np.isnan(v) else ('white' if v > 35 else INK))
ax.set_xticks(range(len(models)), [m.replace(' + ', '\n+ ') for m in models])
ax.set_yticks(range(len(pct)), pct.index)
ax.xaxis.tick_top()
ax.grid(False)
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=0.5, pad=0.02)
cb.set_label('% of apps with 100K+ installs')
ax.set_title('In all 20 large categories, Free + Ads + IAP apps are the\nmost likely to reach 100K+ installs', pad=15)
footer(fig, '20 largest categories; cells with < 100 apps hidden')
fig.savefig('../figures/05_category_x_monetization_heatmap.png'); plt.show()

# %% [markdown]
# ## Chart 6 — Does "free beats paid" hold inside each category?
# **Type:** diverging dot plot of the Free-vs-Paid effect size (rank-biserial r) per category, centred at 0.
# **Why:** an aggregate effect can hide categories where it disappears or reverses (Simpson's paradox). The zero
# line is the neutral midpoint; dots right of it mean free apps rank higher. Effect-size bands (small/medium/large)
# are shaded so the reader judges *how much*, not just *which side*.

# %%
w = pd.read_csv('../data/processed/free_vs_paid_within_category.csv').sort_values('r_free_higher')
fig, ax = plt.subplots(figsize=(10, 12))
for lo_, hi_, lab in [(0.1, 0.3, 'small'), (0.3, 0.5, 'medium'), (0.5, 0.7, 'large')]:
    ax.axvspan(lo_, hi_, color='#f2f2f2' if lab != 'medium' else '#e8e8e8', zorder=0)
    ax.text((lo_ + hi_) / 2, len(w) - 0.2, lab, ha='center', va='bottom', fontsize=9, color=INK2)
ax.axvline(0, color=INK, lw=1)
colors = ['#D55E00' if r < 0.1 else '#0072B2' for r in w['r_free_higher']]
markers = ['s' if r < 0.1 else 'o' for r in w['r_free_higher']]
for (i, row), c, mk in zip(w.reset_index(drop=True).iterrows(), colors, markers):
    ax.scatter(row['r_free_higher'], i, color=c, marker=mk, s=55, zorder=3, edgecolor='white')
ax.set_yticks(range(len(w)), w['Category'])
ax.set_xlim(-0.2, 0.7)
ax.set_ylim(-1, len(w) + 0.6)
ax.set_xlabel('Effect size: rank-biserial r  (→ free apps reach higher install tiers)')
ax.set_title('Free apps rank above paid apps in 41 of 45 categories, but the gap\nis negligible (r < 0.1) in 11, mostly games and work apps')
ax.scatter([], [], color='#0072B2', marker='o', label='Free higher (r ≥ 0.1)')
ax.scatter([], [], color='#D55E00', marker='s', label='No meaningful gap (r < 0.1)')
ax.legend(loc='lower right', frameon=True)
ax.grid(axis='y', visible=False)
footer(fig, 'Categories with ≥ 30 paid apps')
fig.savefig('../figures/06_free_vs_paid_within_category.png'); plt.show()

# %% [markdown]
# ## Colourblind simulation check
# The headline chart is re-rendered through deuteranopia, protanopia and tritanopia simulations
# (Machado et al. 2009 matrices, severity 1.0). Every bar also carries a text label, so identity survives even if two
# colours were confused.

# %%
from PIL import Image
M = {
 'Deuteranopia': np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
 'Protanopia':   np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
 'Tritanopia':   np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}
img = np.asarray(Image.open('../figures/02_reach_100k_by_monetization.png').convert('RGB')) / 255.0
lin = np.where(img <= 0.04045, img / 12.92, ((img + 0.055) / 1.055) ** 2.4)
fig, axes = plt.subplots(2, 2, figsize=(16, 9))
axes = axes.ravel()
axes[0].imshow(img); axes[0].set_title('Original')
for ax, (name, m) in zip(axes[1:], M.items()):
    sim = np.clip(lin @ m.T, 0, 1)
    srgb = np.where(sim <= 0.0031308, sim * 12.92, 1.055 * sim ** (1 / 2.4) - 0.055)
    ax.imshow(srgb); ax.set_title(name)
for ax in axes: ax.axis('off')
fig.savefig('../figures/cvd_check.png'); plt.show()

# %% [markdown]
# ## Bias critique — what could mislead in these charts
# 1. **Survivorship bias.** The data is one snapshot of apps *still listed* in June 2021. Apps that failed and were
#    removed are missing, so every chart over-states how well apps do, and possibly more so for some models.
# 2. **Bucket boundaries drive the picture.** "100K+" is Google's cut-off, not a natural one. Chart 3 shows the full
#    distribution so the conclusion does not depend on one threshold, but within-bucket differences (100K vs 499K) are invisible.
# 3. **Correlation, not causation.** Charts 2, 3 and 5 invite the reading "add ads and IAP to get installs". The
#    reverse is just as plausible: apps that already have large audiences (and big studios) are the ones that build
#    in-app stores and sell ad space.
# 4. **Monetization flags are self-declared** by developers on the store page, not audited.
# 5. **Large-n illusions.** The error bars in chart 2 are almost invisible because n is huge; that precision is about
#    *sampling* noise only, not about the biases above.
# 6. **Category labels are chosen by developers**, and "Education" vs "Educational" are separate categories, so
#    category comparisons inherit labelling noise.
# 7. **Aggregation hides shape.** Chart 4 shows one number per category; dot size is added so a tiny category
#    (e.g. Comics, 2.9K apps) is not read with the same confidence as Education (241K apps).
# 8. **Region and time.** The scrape reflects one storefront view at one date; prices, availability and installs
#    differ by country and have changed since 2021.
# 9. **Axis choices.** All bar axes start at zero; the heatmap colour scale is capped at 60% and stated, so no cell
#    is exaggerated by a stretched scale.
