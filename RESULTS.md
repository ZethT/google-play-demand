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
