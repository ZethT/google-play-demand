# Decision Log

| # | Decision | Reasoning |
|---|---|---|
| D1 | Google Play only; Apple App Store dropped | Apple has no installs field, only rating count (a review measure, not demand). One store = one consistent demand measure; mixing installs with rating counts would compare different things. |
| D2 | New repository for this project | The earlier plan (customer-personality data) was abandoned; this repo documents the actual project with a commit per milestone. |
| D3 | Solo project; "division of labor" presented as pipeline stages | One author owns every component: prep, stats, static viz, dashboard, ML baseline. |
| D4 | Dataset: gauthamp10/google-playstore-apps (2.3M rows) | Contains real app-level `Ad Supported` and `In App Purchases` flags plus install bucket and a finer `Maximum Installs` count. |
| D5 | Monetization model replaces an "ad-spend" variable | App-level ad spend is not public; a category benchmark would be an invented proxy. Monetization flags are recorded per app. |
| D6 | Effect sizes are the headline, not p-values | With ~2.3M rows virtually every test is significant; rank-biserial r, epsilon², and Cramér's V say how large a difference is. |
| D7 | Audience: app-store researchers; recommendation = findings + method | Neutral framing; method advice ties results to the bias/limitations work. |
| D8 | Tiny ML baseline, excluding rating count | Bonus item. Rating count is almost a copy of installs, so including it would leak the target. First thing cut if time runs short. |
| D9 | Unrated apps kept (Rating set to NaN), not dropped | Dropping ~1.08M never-rated apps would remove mostly low-demand apps and create survivorship bias. |
| D10 | Developer email/website/name and privacy-policy URL dropped | Personal data not needed for the question (data minimisation). |
| D11 | Cleaned data committed as zstd Parquet without App Name (53 MB) + a 50k-row CSV sample | Full CSV exceeds GitHub's 100 MB limit; App Id remains the key. |
| D12 | Blockbuster outliers kept, results re-checked without top 1% | They are real apps central to "demand"; effect size barely moves (r 0.20 → 0.19). |
| D13 | ML target = reaches 100K+ installs; features limited to pre-launch choices | Excludes rating count, rating, Editors' Choice, release year to avoid leakage and "time on store" effects. |
| D14 | Judge the model by ROC AUC / balanced accuracy, not accuracy | Only 8% of apps are positive; always predicting "no" gives 92% accuracy. |
| D15 | Dashboard built as one self-contained HTML file from pre-aggregated counts | Live demo works offline with no server; 2.3M rows reduced to 6,205 count rows, totals verified. |
