# The App Gold Rush: Who Got Noticed on Google Play, 2010–2020

**Zeth Tang · CS133 · Fall 2026**

This project uses a June 2021 Google Play snapshot to replay a decade of the store. It asks what happened from 2010–2020 and which recorded factors are related to an app reaching 100K+ installs. Installs mean reach, not use or retention.

## Main findings

- Releases still listed grew from **4,641 in 2010** to **544,872 in 2020**, about **117×**. Removed apps are missing, so early years are undercounted and this growth is likely overstated.
- Most apps sank. The median is **500+ installs**, **54%** do not reach 1,000, and **2.1%** reach 1M+.
- Rating count has the strongest descriptive relationship with install rank (**0.697**), followed by release year (**0.122**), star rating (**0.103**), and monetization model (**0.097**). Reviews are two-way and age matters.
- The 100K+ rate is **2.5%** for Paid and **32.1%** for Free + Ads + IAP. This is an association. Monetization flags are recorded in 2021 and may have changed after success.
- The mix of each release year’s 100K+ apps shifted toward games and entertainment and away from reading, learning, and utility categories.
- A damped forecast barely beats the naive baseline: **0.54 vs 0.55 percentage-point MAE** on 2019–2020.

See [RESULTS.md](RESULTS.md) for every reported number and [DECISIONS.md](DECISIONS.md) for the reasoning.

## Dashboard

Open `dashboard/google_play_demand_dashboard.html` in a browser after rebuilding it. The Monetization tab tests model, category, rating, and threshold choices. The Trends tab shows a selected category’s share of all 100K+ apps from each release year, same-year lift, and the 2021–2022 forecast.

## Reproduce

```bash
uv venv .venv && uv pip install -r requirements.txt
kaggle datasets download -d gauthamp10/google-playstore-apps -p data/raw --unzip
# then run notebooks in order and rebuild the dashboard/report
```

## Repository layout

| Path | Contents |
|---|---|
| `notebooks/01_audit` | Source, data dictionary, and quality audit |
| `notebooks/02_clean_stats` | Cleaning, descriptive statistics, and tests |
| `notebooks/03_static_viz` | Static figures and design notes |
| `notebooks/04_dashboard` | Self-contained interactive dashboard build |
| `notebooks/05_ml_baseline` | Optional logistic-regression baseline |
| `notebooks/06_trends_reviews` | Historical trend, forecast, and review analysis |
| `figures/` | Exported figures |
| `dashboard/` | Dashboard template, output, and usability plan |
| `data/processed/` | Cleaned data and analysis tables |
| `report/report.html` | Eight-to-ten-page final report source |
| `STORY_FLOW.md` | Question-to-verdict story chain |
| `docs/HW_ALIGNMENT.md` | Course-rubric map |

All findings are observational. Removed apps are absent. Install buckets are ranges. The data do not include retention, usage, marketing spend, or causal timing.
