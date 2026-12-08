# Homework alignment review

The final project uses the course pattern: question → numeric answer → chart choice → caveat. It separates exploratory screening from explanatory graphics, reports effect sizes, states denominators, and avoids causal language.

## Rubric map

Figure numbers on this page are image-file numbers. The final report numbers the same figures 1–10 in reading order; the README has the mapping.

### Data preparation

| Artifact | Question | Answer and course connection |
|---|---|---|
| Cleaning table and Figure 01 | Could cleaning make the store look more successful? | Only 135 unusable or inconsistent rows are removed. All 1,082,523 unrated apps stay. Ordered bars preserve Google’s range data rather than inventing exact installs. |
| Figure 11 | What population does the history describe? | It counts releases still listed in June 2021. Removed apps are missing, so early cohorts are undercounted and 117× growth may be overstated. |
| Release-year cohort rule | Can raw installs be compared across years? | No. Older apps have had more time. Success and category lift are compared within release year. |

### Statistical analysis

| Figure / test | Question | Answer |
|---|---|---|
| Figure 13, association screen | Which recorded factors relate to install rank? | Rating count 0.697, release year 0.122, stars 0.103, monetization 0.097. The screen uses Spearman ρ² or Kruskal ε² and is descriptive, not explained variance. |
| Figure 14, review bands | Do stars explain installs after rough control for review volume? | Not supported. Higher star bands do not have higher 100K+ rates within the three bands. The result does not prove that stars hurt downloads. |
| Figures 02 and 06; rank tests | How strongly is monetization associated with reach? | Kruskal ε² = 0.097. Paid vs plain Free r = 0.04; Paid vs Free + Ads + IAP r = 0.61. Free ranks higher in 41 of 45 testable categories. |
| Figure 08 | Which categories beat apps released in the same year? | Simulation median lift is 3.61× and Business is 0.32×. Same-year lift reduces age bias but not survivorship or confounding. |
| Figure 16, held-out forecast test | Can the popular-app category mix be forecast? | Damped-trend MAE is 0.54 pp versus 0.55 pp naive on 2019–2020. The small gain supports a cautious, slow-moving forecast. |

### Static visualization story

| Figure | Question | Chart type and role |
|---|---|---|
| 11 — store flood | How crowded did Google Play get? | A time-series view starts the story with the 4,641 to 544,872 rise. |
| 01 — install distribution | Did most apps get noticed? | Ordered bars show the 500+ median and the long tail without treating buckets as exact values. |
| 13 — factor screen | What relates to installs? | Sorted bars compare descriptive strengths on one scale. |
| 14 — stars within review bands | Do stars explain reach? | Grouped marks expose the pattern within review-volume bands. |
| 02 — monetization reach | Which models appear among noticed apps? | Zero-based horizontal bars show 2.5% through 32.1% and fit long labels. |
| 12 — business-model shift | How did the model mix change? | Lines compare release share and hit share over 2010–2020. |
| 06 — category stress test | Is the monetization pattern only category mix? | A diverging effect plot shows direction and size across 45 categories. |
| 16 — popular-app mix | What did users install by release year, and next? | Trend lines use all 100K+ apps in a year as the denominator and distinguish observed from forecast values. |
| 08 — cohort lift | Which categories overperform in the same year? | An annotated heatmap avoids 48 overlapping lines. |
| 15 — winner portrait | What traits do top-2% apps share? | Paired comparisons contrast 47,944 1M+ apps with the rest. |

Figures 07, 09, and 10 are superseded in the main story. They remain audit artifacts for developer supply, the old release-share forecast, and the review hexbin.

### Interactive dashboard

| View | Question | Alignment |
|---|---|---|
| Monetization tab | Does the model ordering survive a different threshold, rating subset, or category? | Linked filters, KPIs, hover values, fixed colors, small-n warnings, and a table alternative match the dashboard homework. |
| Trends tab | What share of each release year’s 100K+ apps came from one category? | The picker is clearer than 48 lines. The Games/Apps radio filters the list only. The heading and y-axis state the denominator. |
| Trends forecast | What might the category’s popular-app share be in 2021–2022? | Solid observed years and dashed forecasts use line style as a redundant encoding. No partial-2021 point is presented as validation. |

### Bias and ethics

| Risk | Project response |
|---|---|
| Survivorship and one-snapshot bias | Say “still listed,” stop the history at 2020, and state that removed apps are absent. |
| Age | Compare success within release year and keep release year in the association screen. |
| Reverse timing | Treat monetization flags as recorded in 2021 and reviews as two-way. Do not claim causes. |
| Range outcome and missing use data | Use ordered buckets and thresholds. Call installs reach, not engagement or retention. |
| Accessibility and privacy | Use direct labels, line style, table access, small-n notes, and remove unneeded developer contact fields. |

## Deliberate omissions

- No map: the data have no geography.
- No pairplot: the final story is not about several continuous variables.
- No animation: fixed year views make denominators and comparisons easier to inspect.
- No recommendation to add ads or IAP: the association may run in either direction.
