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
| D16 | Monetization remains the primary explanatory lens; release trends are a second, explicitly temporal lens | Monetization uses app-level fields recorded for nearly every listing and directly answers the original research question; unlike unavailable ad-spend data, it is not an invented proxy. The trend section answers the student's separate “what type is trending?” question without displacing the defensible primary analysis. |
| D17 | Compare supply as annual release shares and success as within-year cohort lift; exclude 2021 from fitting | Raw installs cannot be compared across release years because older apps have had longer to accumulate them (100K+ is 47.6% for 2010 releases, 3.7% for 2020, and 1.7% for partial 2021). Shares make the partial 2021 composition loosely comparable, but 2021 is not a complete training year; removed apps still create survivorship bias. |
| D18 | Define Games as Google's 17 game genres; treat every other category as Apps | All 17 requested labels occur in the data. `Educational` and `Music` are game genres, while `Education` and `Music & Audio` are separate app categories; preserving those labels avoids a false merge. |
| D19 | Forecast within-group category share with a cross-validated damped trend and show held-out error bands | A damping factor of 0.15 was selected on 2016–2018 rolling validation, then tested on untouched 2019–2020. It modestly beats the fixed-2018-share baseline (MAE 0.54 vs 0.56 percentage points) and is more honest than extrapolating the full linear slope (1.12 pp). |
| D20 | Do not use Rating Count or Rating as explanatory demand variables | Reviews occur after installs. Rating Count correlates 0.835 with install rank and is principally another demand signal (target leakage); Rating correlates -0.321 and is distorted by small-sample inflation (23.3% perfect at 2–10 reviews vs 0.8% at 101–1K). They are outcomes/descriptors, not causal inputs. |
| D21 | “Consistent” cohort performance means above or below lift 1.0 in at least 9 of 11 complete cohorts | The rule is fixed and inspectable, avoids calling a one-year spike consistent, and still permits up to two noisy early-year exceptions. Lift controls mechanically for time-on-store, not for survivorship or other confounding. |
