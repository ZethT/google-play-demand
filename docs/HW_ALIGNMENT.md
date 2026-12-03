# Homework alignment review

This review is based on the submitted notebooks and saved PNG names in HW03, HW08, HW09, HW10, HW11, and HW12. It treats the homework as evidence of what the course explicitly taught and graded, rather than as a generic visualization checklist.

## 1. Chart and analysis patterns taught and graded

| Homework | Taught / graded patterns | Evidence in the submission |
|---|---|---|
| HW03 — Data Quality & EDA | Data dictionary; quality audit; missingness heatmap; distribution checks before/after imputation; duplicate and format checks; box plots and histograms for outliers; bar/KDE summaries; correlation heatmap; clearly labelled output. | Exercises 1–6 and the saved notebook code. |
| HW08 — Visualization Foundations | Match chart to data type; distributions with histogram/KDE/rug/box/violin; categorical count/bar/point plots; means with error bars; scatter and regression/LOWESS; pairplot; subplot dashboard; FacetGrid; annotations; zero baselines for bars; accessible palettes and redundant encodings. | `accessible_bar.png`, `accessible_scatter.png`, `facetgrid.png`, `iris_pairplot.png`, `titanic_dashboard.png`; interpretation questions after each section. |
| HW09 — Multivariate & Large Data | Hue/size/style encodings; facet grids and small multiples; pairplot/PairGrid; annotated and clustered heatmaps; aggregation with uncertainty; sampling and overplotting trade-offs; 2D KDE; hexbin and hex-jointplot; comprehensive multi-chart story. | `ec_facetgrid.png`, `ec_pairgrid.png`, `heatmap_*.png`, `agg_mean_errorbars.png`, `hexbin_gridsizes.png`, `jointplot_hex.png`, `sampling_comparison.png`. |
| HW10 — Data Storytelling | Separate exploratory from explanatory graphics; one clear message per explanatory chart; descriptive takeaway title; visual hierarchy; remove nonessential encodings; point/text/reference annotations; beginning → middle → end narrative; accessibility audit; honest scales and language; bias critique; explain chart choice, design, and narrative role. | `ex1_1_exploratory.png` vs `ex1_1_explanatory.png`; five-chart Titanic sequence `m2_v1`–`m2_v5`; accessible/inaccessible pair; pie-to-bar redesign. |
| HW11 — Interactive Dashboards | Plotly scatter/bar/box; customized hover; dropdown filtering; animation over time; facets versus filters; Graph Objects; linked views; KPI-first layout; consistent colours; source footer; tabs, responsive CSS, table and downloads as advanced features. | The exercise requirements and the student's advanced self-contained, tabbed HTML explanation. |
| HW12 — Geospatial + Dashboard Lab | Scatter/density/choropleth maps; size vs colour spatial encoding; aggregation and MAUP; spatial sampling bias; dashboard prototype with controls, KPIs and annotations; accessibility; peer usability review and revision plan; linked highlighting. | Parts 1–6 and the self-review. Geospatial charts are not relevant to a dataset with no geography. |

The course repeatedly grades the *reason for the chart*, not just its presence. Facets are for a few side-by-side groups; filters are for many groups or focused inspection. Hexbin is preferred to millions of overlapping points. Heatmaps are appropriate for two categorical dimensions or correlation matrices. Pairplots are exploratory tools for several continuous variables, not default final-report graphics.

## 2. Expected question → answer style

The homework follows a stable pattern:

1. Pose a concrete, answerable question before the chart (for example, “Which day has the highest average tip?” or “How does filtering by class change the relationship?”).
2. Name what is being compared and the denominator or unit.
3. Answer immediately in complete sentences with 1–3 specific numbers or a direction/magnitude.
4. Explain what the encoding adds: why bars, facets, heatmap, error bars, hover, or linked views make that answer easier to see.
5. State the important caveat: missing values, small groups, aggregation, overplotting, selection bias, or association rather than causation.

The strongest homework answers are short and concrete: “Sunday, with an average tip of $3.26,” followed by the small-sample warning; or “Faceting is better for a few side-by-side groups; filtering is better for many groups.” The final project should use the same form in notebook markdown, captions, report prose, and speech: **Question → numeric answer → why this view → limitation.**

## 3. HW10 storytelling rules to preserve

- Use exploratory multi-panel views to discover patterns, then make explanatory charts that communicate one main point.
- Put the takeaway in the title; titles should be factual, not hyped or causal.
- Establish hierarchy: title first, data second, axes/notes third. Remove borders and nonessential variables that compete with the message.
- Build a beginning → middle → end: establish the overall outcome, introduce the strongest divider, test alternative explanations, then end with the key takeaway and limits.
- Use annotations deliberately: a point/arrow, a short summary box, and a meaningful reference line are preferable to decorative text.
- Use accessible colours, good contrast, readable type, direct labels, and a redundant channel such as shape, line style, hatch, or printed values. Do not rely on colour alone.
- Start bar axes at zero, include units, show group sizes, and add uncertainty when estimates could be over-read.
- Audit data, selection, visualization, and interpretation bias. State missing groups and small samples; do not turn association into cause.
- For every chart document: chart type, why chosen, design choices, and its role in the overall story.

## 4. Final-project rubric map

### Data Preparation

| Diagram / artifact | Explicit question | 1–2 sentence answer |
|---|---|---|
| Cleaning-flow table in `report/report.html`; cleaning log CSV; Chart 01 install distribution | **What was changed, and could cleaning make the store look more successful?** | The pipeline removed only 135 unusable/inconsistent rows from 2,312,944 and retained 1,082,523 never-rated apps. Keeping unrated and blockbuster apps avoids selectively deleting low-demand or high-demand cases. |
| Chart 01 — ordered install-bucket bars | **How should Google’s install ranges be represented?** | The labels are ordinal lower-bound buckets, so the project uses ordered ranks and six broader tiers rather than pretending they are exact continuous counts. The median is 500+, and 54% never reach 1,000 installs. |
| Figure 07 release-share facets plus the age-caveat table | **Can raw installs be compared across release years?** | No. The 100K+ rate falls from 47.6% for 2010 releases to 3.7% for 2020 and 1.7% for partial 2021 because installs accumulate with age; trend fitting therefore stops at 2020 and success is compared within cohort. |

### Statistical Analysis

| Diagram / artifact | Explicit question | 1–2 sentence answer |
|---|---|---|
| Chart 02 with Wilson intervals; Chart 03 full tier distribution | **How strongly is monetization associated with demand, and does one threshold drive the result?** | The 100K+ share ranges from 2.5% for Paid to 32.1% for Free + Ads + IAP, and the ordering persists across the full tier distribution. Monetization has a medium epsilon-squared of 0.097; paid versus plain free is negligible (r=0.04), while paid versus Free + Ads + IAP is large (r=0.61). |
| Charts 04–06 | **Does category explain the monetization pattern?** | Category is associated with tier (Cramér’s V=0.13) but less strongly than monetization (0.18). Free ranks higher in 41 of 45 testable categories, although the gap is negligible in 11. |
| Figure 07 and `category_release_share_trends.csv` | **Did category supply change from 2010–2020?** | Category and year are associated, but weakly (overall Cramér’s V=0.065; Games=0.052; Apps=0.065). After Holm correction, 11 within-group category shares rise and 14 fall monotonically. |
| Figure 08 cohort-lift heatmap | **Which categories outperform apps released in the same year?** | Simulation has a median same-cohort lift of 3.61 and exceeds the yearly average in all 11 cohorts; Business has a median lift of 0.32 and falls below in 10 of 11. The comparison reduces age bias but not survivorship or confounding. |
| Figure 09 forecast and test-metric table | **Can pre-2019 release shares predict 2019–2020?** | The damped trend has test MAE 0.54 percentage points and MAPE 15.07%, slightly better than the fixed-2018 naive baseline (0.56 pp, 15.18%) and materially better than an undamped linear trend (1.12 pp, 33.38%). The partial-2021 composition check has MAE 0.59 pp and rank rho 0.979, but is only a loose check. |
| Figure 10 review hexbin and binned bars | **Can reviews explain demand?** | Rating Count tracks install rank strongly (Spearman rho=0.835), making it a post-demand proxy and leakage risk, not an explanatory input. Rating correlates -0.321 with install rank, while perfect 5.0 scores fall from 23.3% at 2–10 reviews to 0.8% at 101–1K, consistent with small-sample inflation. |

### Static Visualization

| Diagram(s) | Explicit question | 1–2 sentence answer |
|---|---|---|
| 01 ordered bars → 02 accessible bar + error bars → 03 100% stacks | **What is the overall demand shape, headline monetization gap, and threshold robustness?** | Demand is extremely skewed, the headline gap is 2.5% versus 32.1%, and the ordered distribution confirms it is not a single-cutoff artifact. Direct labels, zero baselines, sample sizes and fixed model colours follow HW08/HW10. |
| 04 ranked dot plot → 05 annotated heatmap → 06 diverging effect plot | **How does category vary, interact with monetization, and alter the free–paid gap?** | Category reach varies from about 1% to 35%; the monetization gradient repeats across large categories, but several game genres have little free–paid separation. The sequence moves from overall comparison to interaction to a within-category stress test. |
| 07 facets → 08 heatmap → 09 forecast → 10 hexbin | **How did release composition change, who succeeds within cohort, what may change next, and what do reviews measure?** | These additions deliberately reuse the course’s graded small-multiple, annotated heatmap, time-series uncertainty, and large-data hexbin patterns. Each figure has a takeaway title, direct labels or printed cells, units, source footer, and a caveat. |

### Interactive Dashboard

| Diagram / interaction | Explicit question | 1–2 sentence answer |
|---|---|---|
| Monetization tab: KPI cards, linked bars, threshold/rating/category filters, table | **Does the monetization result survive a different threshold, rating subset, or category?** | The controls update all views, expose exact values and n on hover, flag small groups, and retain a table alternative. This matches HW11’s linked-view and KPI-first dashboard design. |
| Trends tab: Games/Apps radio, category picker, release-share line, cohort heatmap, forecast line/band | **Which type is changing, does it outperform its cohort, and what does the model forecast?** | The category picker is preferable to 48 simultaneous lines; the group filter keeps game genres and app categories conceptually separate. Actual, forecast, interval, and observed partial-2021 values use different line/marker encodings rather than colour alone. |

### Bias / Ethics

| Diagram / artifact | Explicit question | 1–2 sentence answer |
|---|---|---|
| Bias critique in notebook/report; dashboard care notes; Figure 08 cohort normalization | **What could make the patterns misleading?** | Removed apps are absent, 2021 is partial, older apps have more exposure time, store buckets hide within-range differences, and category/monetization labels are developer supplied. Cohort lift addresses age mechanically but does not fix survivorship or unmeasured confounding. |
| Figure 10 and leakage decision | **Would including reviews make the model more informative or merely leak the outcome?** | Rating Count is generated after installs and correlates 0.835 with install rank, so excluding it is the ethical and statistically honest choice. Ratings are also post-launch and unstable at low review counts. |
| PII removal, CVD check, direct labels, sample sizes and uncertainty | **Who could be harmed or excluded by the analysis and presentation?** | Unneeded developer contact fields were removed; accessibility does not rely on colour alone; small groups and intervals are shown rather than hidden. Recommendations remain descriptive and do not claim that adding ads or choosing a category will cause installs. |

## 5. Fit review: current charts and useful additions

### Current charts that fit the course

- Charts 01–03: foundational bars and ordered distributions with honest axes, annotations and uncertainty.
- Chart 04: a readable alternative to 48 bars; dot size adds sample-size context without claiming a third causal variable.
- Chart 05 and Figure 08: annotated heatmaps, directly matching HW09/HW10.
- Chart 06: explanatory dot/range logic with a reference line and effect-size bands.
- Figure 07: FacetGrid-style small multiples, directly matching HW08/HW09.
- Figure 09: temporal line chart with distinct actual/forecast styles and uncertainty.
- Figure 10: hexbin for more than one million rated apps, directly matching HW09’s large-data guidance.
- Both dashboard tabs: dropdown/radio filtering, linked views, hover, consistent entities, responsive layout and source/limitations notes, matching HW11.

### Current choices that need an explicit defense

- Chart 03’s 100% stacked bars were not a named homework requirement, but they are a standard categorical composition view and answer a necessary robustness question. Keep the explanation that a box plot would collapse bucketed ordinal data.
- Chart 04’s sized dot plot is more specialized than the homework’s basic bars/scatters. It is defensible because 48 bars would be heavy, the axis is shared, and size only communicates n; direct labels and the reference line carry the conclusion.
- Chart 06’s diverging effect-size plot was not directly assigned. It earns its place because it answers a statistical interaction/Simpson’s-paradox check that a simple grouped bar chart would obscure.
- Figure 09 calls the output a forecast, but the model is intentionally a modest damped extrapolation. It must always travel with held-out error and the no-causation/no-future-shock caveat.

### Taught patterns worth adding or deliberately omitting

- **Added:** facet small multiples (Figure 07), category × year heatmap (Figure 08), uncertainty-aware aggregate/forecast (Figure 09), and hexbin plus binned aggregation (Figure 10).
- **Already present:** accessible bar/scatter principles, direct annotation, explanatory sequence, Plotly controls, facets-versus-filters reasoning, linked views, and a table alternative.
- **Not worth adding:** a pairplot. The final explanatory question does not depend on several continuous pre-launch variables, and plotting millions of points would be exploratory clutter.
- **Not worth adding:** animation. It was taught, but only adds value when motion itself reveals trajectories. A fixed 2010–2020 small-multiple view makes year-to-year category comparison and uncertainty easier to inspect.
- **Not applicable:** geospatial maps and MAUP because the dataset contains no geographic unit. The relevant HW12 lesson—sampling and coverage bias—is retained as survivorship/storefront bias.
