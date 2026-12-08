# The App Gold Rush: Who Got Noticed on Google Play, 2010–2020

**Zeth Tang · CS133 · Fall 2026 · solo final project**

A June 2021 snapshot of 2.3 million Google Play listings is used to replay a decade of the store. The project asks what happened from 2010 to 2020 and which recorded factors are related to an app reaching 100K+ installs. Installs mean reach, not use or retention, and every finding is an association.

## Start here

| I want to… | Open |
|---|---|
| Read the report (10 pages) | [`report/Final_Report.pdf`](report/Final_Report.pdf) |
| Use the dashboard | Download [`dashboard/google_play_demand_dashboard.html`](dashboard/google_play_demand_dashboard.html) and open it in a browser. It is one file and needs no server or internet. |
| See the slides | [`slides/Final_Presentation.pptx`](slides/Final_Presentation.pptx) |
| Check a number | [`RESULTS.md`](RESULTS.md) lists every reported number; [`data/processed/`](data/processed) holds the tables behind them |
| See why a choice was made | [`DECISIONS.md`](DECISIONS.md) |

![Dashboard, Monetization tab](figures/dashboard_monetization_top.png)

## Main findings

- **The store flooded.** Releases still listed grew from 4,641 in 2010 to 544,872 in 2020, about 117×. Removed apps are missing, so early years are undercounted and this growth is likely overstated.
- **Most apps sank.** The median app is in the 500+ install bucket, 54% never reach 1,000, 8.0% reach 100K+, and 2.1% reach 1M+.
- **Reviews and age relate most to installs.** Strength of association with install rank: rating count 0.697, release year 0.122, star rating 0.103, monetization model 0.097. Reviews are two-way, and older apps have had more time.
- **Stars do not explain reach.** Inside each review-count band, the 100K+ rate peaks at 3.0–3.9 stars and is lowest at 4.5–5.0 (negative linear trend, p < 0.001 in all three bands). This does not show that good ratings hurt installs.
- **Freemium models are associated with reach.** The 100K+ rate is 2.5% for Paid and 32.1% for Free + Ads + IAP. The ordering holds after fixing category and release year (adjusted odds ratio 11.3 for Free + Ads + IAP versus plain Free). The flags are recorded in 2021, so the direction is unknown.
- **The popular-app mix moved toward games and entertainment** and away from reading, learning, and utility categories.
- **The projection is weak.** A damped trend scores 0.54 percentage points MAE against 0.55 for "same as last year", which is a tie.

## Where each part of the work lives

| Component | Code | Outputs |
|---|---|---|
| Data retrieval and quality audit | `notebooks/01_audit` | Data dictionary (24 fields), duplicate and type checks |
| Data preparation | `notebooks/02_clean_stats` | `data/processed/cleaning_log.csv`, `google_play_clean.parquet`, 50,000-row CSV sample |
| Statistical analysis | `notebooks/02_clean_stats`, `06_trends_reviews`, `07_gold_rush_story`, `08_robustness_checks` | `test_results.csv`, `posthoc_monetization.csv`, `association_screen.csv`, `monetization_adjusted_odds_ratios.csv`, `star_trend_tests.csv` |
| Static visualization | `notebooks/03_static_viz`, `06_trends_reviews`, `07_gold_rush_story` | `figures/` |
| Interactive dashboard | `notebooks/04_dashboard`, `dashboard/src/template.html` | `dashboard/google_play_demand_dashboard.html` |
| Bias and ethics | Report section "Bias & ethics"; `DECISIONS.md` | `ads_iap_by_content_rating.csv`, `missing_release_date_check.csv` |
| Optional ML baseline | `notebooks/05_ml_baseline` | `ml_metrics.csv`, `ml_auc_by_category.csv` |
| Report and slides | `report/report.html`, `report/build_pdf.py`, `slides/build_slides.py` | `report/Final_Report.pdf`, `slides/Final_Presentation.pptx` |

Each notebook is kept as a `.py` script (the source) and an executed `.ipynb` (with outputs).

### Statistical tests used

Kruskal–Wallis with Holm-corrected pairwise rank tests, Mann–Whitney U, chi-square with Cramér's V, Spearman correlation, a Cochran–Armitage trend test, and a logistic regression with category and release-year fixed effects. With 2.3 million rows every p-value is below 0.001, so conclusions rest on effect sizes and their 95% intervals.

### Figures in the report

| Report figure | Question | Image file |
|---|---|---|
| 1 | How crowded did the store get? | `figures/11_store_flood.png` |
| 2 | Did most apps get noticed? | `figures/01_install_distribution.png` |
| 3 | What recorded factors relate to installs? | `figures/13_what_relates_to_installs.png` |
| 4 | Do star ratings explain installs within rating-count bands? | `figures/14_stars_within_review_bands.png` |
| 5 | Which business model did noticed apps use? | `figures/02_reach_100k_by_monetization.png` |
| 6 | How did the winner mix change? | `figures/12_business_model_shift.png` |
| 7 | Is the business-model pattern only a category effect? | `figures/06_free_vs_paid_within_category.png` |
| 8 | Which categories beat apps released in the same year? | `figures/08_category_cohort_lift_heatmap.png` |
| 9 | Which categories made up each release year's 100K+ apps? | `figures/16_what_users_installed_by_year.png` |
| 10 | What traits do 1M+ apps share? | `figures/15_portrait_of_a_winner.png` |
| 11–12 | Dashboard screenshots | `figures/dashboard_monetization_top.png`, `figures/dashboard_trends_top.png` |

File numbers follow the order the figures were made. Files 03–05, 07, 09, and 10 are earlier views that are not in the final story.

**Accessibility.** Colours come from the Okabe–Ito colourblind-safe palette. `figures/palette_validation.txt` holds the contrast and colour-difference checks, and `figures/cvd_check.png` shows the charts under simulated colour-vision deficiency. Bars carry direct labels, projections use dashed lines, and the dashboard has a table view.

## Dashboard

- **Monetization tab:** filter by category, business model, star rating, and threshold (10K+, 100K+, 1M+) to see whether the model ordering holds.
- **Trends tab:** pick a category to see its share of each release year's 100K+ apps, its same-year lift, and a dashed 2021–2022 projection made from the 2021 snapshot.

A ten-task peer usability test is written in [`dashboard/USABILITY_TEST.md`](dashboard/USABILITY_TEST.md). It has not been run with peers yet, so the results table there is empty.

## Reproduce

```bash
uv venv .venv && uv pip install -r requirements.txt
kaggle datasets download -d gauthamp10/google-playstore-apps -p data/raw --unzip
# one-time: save the CSV as Parquet, which notebooks 01 and 02 read
.venv/bin/python -c "import pandas as pd; pd.read_csv('data/raw/Google-Playstore.csv').to_parquet('data/raw/google_play_raw.parquet')"

# each call executes one notebook in place (04 comes late because it reads tables from 06 and 07)
for nb in 01_audit 02_clean_stats 03_static_viz 05_ml_baseline 06_trends_reviews \
          07_gold_rush_story 04_dashboard 08_robustness_checks; do
  sh build.sh "$nb"
done

.venv/bin/python dashboard/capture_screenshots.py   # dashboard screenshots
.venv/bin/python report/build_pdf.py                # report PDF (needs Chrome)
.venv/bin/python slides/build_slides.py             # slides
```

The raw Kaggle file is not stored in this repository. The cleaned data are committed, so the notebooks after `02_clean_stats` run without it.

## Data and limits

- **Source:** [Google Play Store Apps](https://www.kaggle.com/datasets/gauthamp10/google-playstore-apps) by gauthamp10 on Kaggle, scraped from public listing pages on 15–16 June 2021. Kaggle lists the licence as DbCL-1.0.
- **Age:** the snapshot is from 2021. Read the results as history, not as a description of the store today.
- **Survivorship:** apps removed before June 2021 are absent.
- **Outcome:** installs are ranges, not exact counts, and they measure downloads, not use or retention.
- **Timing:** monetization flags are recorded in 2021 and may have been added after an app became popular.
- **Privacy:** developer names, emails, and websites are removed. The full cleaned file has no app names; the 50,000-row sample keeps public app names and App IDs.
- **Licence of the cleaned data:** the repository redistributes a cleaned derivative of the Kaggle file. Its licence compliance has not been independently verified.
- **Not included:** marketing spend, install history, review text, and any causal design.
