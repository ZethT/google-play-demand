# Results Cheat Sheet (all numbers in one place)

Use these figures in the report, the slides and the talk. Every number comes from the executed notebooks.

## Data
| Item | Value |
|---|---|
| Raw rows / columns | 2,312,944 / 24 |
| Clean rows | 2,312,809 (135 removed: 107 missing install bucket + 28 inconsistent paid flag) |
| Categories | 48 |
| Never-rated apps (Rating set to NaN, kept) | 1,082,523 (47%) |
| Snapshot date | 15–16 June 2021 |
| Median app | 500+ installs; 54% of apps never reach 1,000 installs; only 2.1% reach 1M+ |
| Paid share of the store | 1.9% (44,933 apps) |

## Monetization model: share reaching each threshold
| Model | Apps | 10K+ | **100K+** | 1M+ | 100K+ among 4.5★+ apps |
|---|---|---|---|---|---|
| Paid | 44,933 | 12.4% | **2.5%** | 0.2% | 3.7% |
| Free (no ads/IAP) | 1,068,549 | 12.8% | **3.5%** | 0.7% | 3.8% |
| Free + Ads | 1,007,053 | 27.4% | **9.1%** | 1.8% | 8.5% |
| Free + IAP | 51,216 | 40.9% | **18.8%** | 5.7% | 22.9% |
| Free + Ads + IAP | 141,058 | 55.7% | **32.1%** | 13.4% | 31.6% |

The ranking is the same at every threshold and among well-rated apps only, so it does not depend on the cut-off.

## Statistical tests (n ≈ 2.3M, so every p < 0.001; read the effect sizes)
| Test | Result | Effect size (95% CI) | Plain meaning |
|---|---|---|---|
| Mann-Whitney U, Free vs Paid | p < 0.001 | rank-biserial r = 0.20 (0.19–0.21) **small** | A random paid app out-ranks a random free app only 40% of the time; median 100+ vs 500+ |
| Kruskal-Wallis, 5 models | H = 223,920, p < 0.001 | ε² = 0.097 (0.094–0.099) **medium** | Monetization model separates demand clearly |
| Post-hoc: Paid vs plain Free | Holm p < 0.001 | r = 0.04 **negligible** | Charging money is not the big divider… |
| Post-hoc: Paid vs Free + Ads + IAP | Holm p < 0.001 | r = 0.61 **large** | …combining ads + in-app purchases is |
| Chi-square, Category × tier | χ² = 205,955, df = 235 | Cramér's V = 0.13 (0.13–0.14) **small-to-medium** | Category matters, but less than monetization (V = 0.18) |
| Free vs Paid inside each category | 45 categories with ≥ 30 paid apps | Free higher in 41; negligible (r < 0.1) in 11 | Holds almost everywhere; vanishes in Action, Adventure, Arcade, Strategy games |
| Robustness | Maximum Installs instead of buckets: r = 0.20; without top-1% apps: r = 0.19 | | Not driven by outliers or the bucket choice |

## Categories (share reaching 100K+, overall 8.0%)
- Highest: Simulation 35%, Role Playing 33%, Racing 28%
- Lowest: Events 1%, Business 2%, Food & Drink 2%; Education 4.8% (the biggest category, 241K apps)

## ML baseline (logistic regression, pre-launch features only)
| Model | Accuracy | Balanced acc. | ROC AUC |
|---|---|---|---|
| Always "not 100K+" | 0.920 | 0.500 | 0.500 |
| Logistic regression | 0.712 | 0.682 | **0.749** |
- Recall for 100K+ apps 65%, precision 17%. Category AUC ranges 0.52 (Personalization) to 0.81 (Auto & Vehicles).
- Excluded for leakage: rating count, rating, Editors' Choice, release year.

## Accessibility evidence
- Okabe-Ito palette validated: worst colourblind pair ΔE 11.0 (target ≥ 8), `figures/palette_validation.txt`
- Simulated deuteranopia/protanopia/tritanopia view: `figures/cvd_check.png`
- Every bar directly labelled; dashboard has a table view and "small n" flags.

## Trends and forecast (release shares, not raw installs)

### Required age caveat
| Release cohort | Share reaching 100K+ by June 2021 |
|---|---:|
| 2010 | 47.6% |
| 2020 | 3.7% |
| 2021 (Jan–Jun only) | 1.7% |

Raw installs fall mechanically for recent releases because they have had less time to accumulate. All supply trends therefore use each category's release share, success uses lift versus that same release year's overall rate, and 2021 is excluded from trend/forecast fitting. Early cohorts additionally have survivorship bias because removed apps are absent.

### Supply trend, 2010–2020
- Category × release year: χ² = 86,493.7, df = 470, p < 0.001, **Cramér's V = 0.065** (weak). Within Games, V = 0.052; within Apps, V = 0.065.
- After Holm correction, **11** within-group category shares have a significant rising monotonic trend and **14** have a falling trend.
- Games: Adventure rises from 0.4% to 6.8% of game releases and Action from 1.9% to 7.5%; Sports falls from 31.5% to 10.3% and Card from 8.7% to 1.8%.
- Apps: Music & Audio rises from 3.7% to 9.3% and Food & Drink from 0.5% to 5.0%; Tools falls from 14.7% to 7.3% and News & Magazines from 7.4% to 1.8%.

### Within-cohort 100K+ lift
- Criterion for “consistent”: above or below lift 1.0 in at least 9 of 11 cohorts (2010–2020).
- Strong consistent over-performance: Simulation median lift **3.61** (above average 11/11 years), Racing **3.22** (11/11), Dating **2.58** (11/11), Role Playing **2.53** (11/11).
- Strong consistent under-performance: Business median lift **0.32** (below average 10/11), Medical **0.49** (11/11), News & Magazines **0.52** (10/11), Travel & Local **0.52** (11/11).

### Forecast of within-group release share
| Model, trained through 2018 | 2019–2020 MAE | MAPE | RMSE |
|---|---:|---:|---:|
| Damped trend (cross-validated d = 0.15) | **0.54 pp** | **15.07%** | **0.86 pp** |
| Naive (hold 2018 share) | 0.56 pp | 15.18% | 0.90 pp |
| Undamped linear trend | 1.12 pp | 33.38% | 1.64 pp |

- Forecast 2020 → 2022, Games: Adventure +0.22 pp, Action +0.20 pp, Simulation +0.18 pp; Sports −0.56 pp, Puzzle −0.24 pp, Card −0.22 pp.
- Forecast 2020 → 2022, Apps: Education +0.20 pp, Music & Audio +0.16 pp, Food & Drink +0.15 pp; Tools −0.22 pp, News & Magazines −0.19 pp, Finance −0.12 pp.
- Loose check against observed Jan–Jun 2021 shares: **MAE 0.59 pp, Spearman ρ = 0.979**. Shares, not counts, make this partial-year check possible; it is not a substitute for a full-year test.

## Reviews and demand
- Rating Count vs install rank: **Spearman ρ = 0.835**, p < 0.001 (n = 2,312,809). It is a demand proxy created after installs, so it is excluded from explanatory/predictive models.
- Rating vs install rank among rated apps: **Spearman ρ = −0.321**, p < 0.001 (n = 1,230,286).
- Perfect 5.0 ratings are strongly concentrated at low review counts: **23.3%** with 2–10 reviews, **6.1%** with 11–100, **0.8%** with 101–1K, and **0.2%** with 1K–10K. This is consistent with small-sample inflation; it does not show that ratings cause lower demand.
