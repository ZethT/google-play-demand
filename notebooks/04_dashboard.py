# %% [markdown]
# # Milestone 3 — Interactive Dashboard
# **Zeth Tang · CS133 · Fall 2026**
#
# Output: `dashboard/google_play_demand_dashboard.html`, a **single self-contained file** (Plotly.js and the data are
# embedded), so it opens in any browser with no internet connection or server. This makes the live demo reliable.
#
# **Design:** the 2.3M rows are pre-aggregated into counts by *category × monetization model × install tier × rating band*
# (a few thousand rows). The browser re-aggregates these counts whenever a filter changes, so every filter is instant.

# %%
import pandas as pd, numpy as np, json, plotly
from pathlib import Path

clean = pd.read_parquet('../data/processed/google_play_clean.parquet')
models = ['Paid', 'Free (no ads/IAP)', 'Free + Ads', 'Free + IAP', 'Free + Ads + IAP']
tiers = ['<100', '100–999', '1K–9.9K', '10K–99K', '100K–999K', '1M+']
ratings = ['Unrated', 'Below 3.0', '3.0–3.9', '4.0–4.4', '4.5–5.0']
cats = sorted(clean['Category'].unique())
game_genres = ['Action', 'Adventure', 'Arcade', 'Board', 'Card', 'Casino', 'Casual', 'Educational',
               'Music', 'Puzzle', 'Racing', 'Role Playing', 'Simulation', 'Sports', 'Strategy', 'Trivia', 'Word']
okabe_ito = ['#E69F00', '#56B4E9', '#009E73', '#F0E442', '#0072B2', '#D55E00', '#CC79A7', '#000000']
cat_colors = [okabe_ito[i % len(okabe_ito)] for i in range(len(cats))]

r = clean['Rating']
clean['rating_band'] = np.select([r.isna(), r < 3, r < 4, r < 4.5], [0, 1, 2, 3], default=4)
clean['cat_i'] = clean['Category'].map({c: i for i, c in enumerate(cats)})
clean['model_i'] = clean['monetization'].astype(str).map({m: i for i, m in enumerate(models)})
clean['tier_i'] = clean['install_tier'].cat.codes
cube = clean.groupby(['cat_i', 'model_i', 'tier_i', 'rating_band']).size().reset_index(name='n')
print(f"{len(clean):,} apps → {len(cube):,} aggregated rows; total preserved: {cube.n.sum() == len(clean)}")

# %%
# Trend view data are produced by 06_trends_reviews. This explicit dependency keeps the dashboard numbers identical
# to the executed analysis (run 06 before rebuilding 04).
release = pd.read_csv('../data/processed/category_release_share_by_year.csv')
lift = pd.read_csv('../data/processed/category_100k_cohort_lift.csv')
forecast = pd.read_csv('../data/processed/category_share_forecast_2021_2022.csv')
rise_fall = pd.read_csv('../data/processed/forecast_rise_fall.csv')
cat_i = {c: i for i, c in enumerate(cats)}
trend_data = dict(
    groups=['Games', 'Apps'],
    cat_group=['Games' if c in game_genres else 'Apps' for c in cats],
    cat_colors=cat_colors,
    release=[[cat_i[r.Category], int(r.year), round(r.share_overall, 8), round(r.share_within_group, 8)]
             for r in release.itertuples()],
    lift=[[cat_i[r.Category], int(r.year), round(r.lift, 6)] for r in lift.itertuples()],
    forecast=[[cat_i[r.Category], int(r.year), round(r.prediction, 8), round(r.lo, 8), round(r.hi, 8),
               None if pd.isna(r.observed_2021_share) else round(r.observed_2021_share, 8)]
              for r in forecast.itertuples()],
    changes=[[cat_i[r.Category], round(r.share_2020, 8), round(r.forecast_2022, 8),
              round(r.change_2020_2022, 8), r.direction] for r in rise_fall.itertuples()],
)
data = dict(cats=cats, models=models, tiers=tiers, ratings=ratings,
            rows=cube.to_numpy().astype(int).tolist(), trends=trend_data)
plotly_js = (Path(plotly.__file__).parent / 'package_data' / 'plotly.min.js').read_text()
html = Path('../dashboard/src/template.html').read_text()
html = (html.replace('/*__PLOTLY_JS__*/', plotly_js)
            .replace('/*__DATA__*/', json.dumps(data, separators=(',', ':')))
            .replace('__N_APPS__', f"{len(clean):,}"))
out = Path('../dashboard/google_play_demand_dashboard.html')
out.write_text(html)
print(f"Wrote {out} ({out.stat().st_size/1e6:.1f} MB)")

# %% [markdown]
# ## Features
# | Feature | What the user can do |
# |---|---|
# | **Category filter** (dropdown + click) | Pick one category from the dropdown, or click several bars in the category chart to compare a custom group |
# | **Monetization chips** | Turn any of the 5 models on/off; colours stay fixed to each model, so they are never repainted |
# | **Star-rating chips** | Include/exclude unrated apps and rating bands, to test whether the pattern holds for well-rated apps only |
# | **"High demand" threshold** | Switch the definition between 10K+, 100K+ and 1M+ installs; every chart and KPI updates |
# | **KPI tiles** | Apps in the selection, % reaching the threshold, median install tier, paid share |
# | **Linked views** | Clicking a model bar filters to that model; clicking a category bar adds it to the selection; all charts update together |
# | **Hover tooltips** | Exact share and sample size (n) for every bar |
# | **Zoom / pan / download PNG** | Plotly toolbar on each chart |
# | **Small-n warning** | Categories with < 100 apps under the current filter turn grey and are labelled "small n" |
# | **Table view** | Accessible table version of the main chart |
# | **Trends tab** | Switch between Games and Apps, choose a category, inspect release share, same-cohort lift, and the 2021–2022 forecast with a residual band |
#
# ## What interaction adds over the static charts
# 1. **Threshold robustness:** the static charts commit to "100K+". Here the reader can check that the ranking of
#    monetization models is the same at 10K+, 100K+ and 1M+, so the conclusion does not depend on one cut-off.
# 2. **Drill-down without new charts:** any of the 48 categories (or a group such as "all game genres") can be checked
#    against the overall pattern, which would need 48 static charts.
# 3. **Testing confounders:** filtering to well-rated apps (4.5+) or excluding unrated apps checks whether the
#    monetization gap is just a quality difference.
# 4. **Honest uncertainty:** sample sizes are shown on hover and small groups are flagged, which discourages
#    over-reading tiny categories.
# 5. **Trend denominators stay visible:** the trend line distinguishes within-group share from store-wide share;
#    the heatmap uses same-release-year lift, and the forecast distinguishes actual, forecast, uncertainty, and the
#    partial-2021 validation point.
#
# ## Peer usability test
# The usability plan, tasks and revision log are in `dashboard/USABILITY_TEST.md`; results are recorded there after
# testing with real users.
