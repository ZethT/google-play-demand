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
