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
| D16 | **Superseded:** monetization as the primary story with release-share trends as a second lens | The final story now replays the whole 2010–2020 store. Monetization remains an important association, but it is one step in the Gold Rush chain. |
| D17 | **Superseded in the main story:** compare developer supply with annual release shares | Raw installs still cannot be compared across release years. The main trend now follows the category share of each year's 100K+ apps because the student judged user reach more relevant than developer supply. Same-year lift remains. |
| D18 | Define Games as Google's 17 game genres; treat every other category as Apps | All 17 requested labels occur in the data. `Educational` and `Music` are game genres, while `Education` and `Music & Audio` are separate app categories; preserving those labels avoids a false merge. |
| D19 | **Superseded:** forecast within-group release share | The main forecast now predicts category share among each year's 100K+ apps. Its damped trend uses d = 0.2 and has 0.54 pp test MAE versus 0.55 pp for a naive forecast. |
| D20 | Treat Rating Count and Rating as two-way descriptive variables, not explanations | Users can see reviews before installing, while installs also create ratings. Rating Count is strongly tied to install rank. Star patterns within review-count bands do not support stars as an explanation, but they also do not show that high ratings hurt downloads. |
| D21 | “Consistent” cohort performance means above or below lift 1.0 in at least 9 of 11 complete cohorts | The rule is fixed and inspectable, avoids calling a one-year spike consistent, and still permits up to two noisy early-year exceptions. Lift controls mechanically for time-on-store, not for survivorship or other confounding. |
| D22 | Reframe the final project as “The App Gold Rush” | The June 2021 snapshot can replay the store's 2010–2020 expansion, then ask which recorded factors are related to getting noticed. This creates a question-to-verdict chain like the course Titanic example. |
| D23 | Define the main trend as category share of each release year's 100K+ apps | Each popular app counts once, and every year sums across the same set of categories. This follows what users installed rather than what developers supplied. The Games/Apps dashboard radio filters the category list only. |
| D24 | Keep all claims associative and call installs reach | The data are one snapshot. Monetization may change after success, reviews work in both directions, removed apps are missing, and no usage or retention fields exist. |
