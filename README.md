# What 2 Million Apps Say About Demand
**Zeth Tang — CS133, Fall 2026 — Final Project**

End-to-end analysis (Prepare → Analyze → Visualize → Predict → Evaluate Responsibly) of the
Google Play Store snapshot (Kaggle `gauthamp10/google-playstore-apps`, ~2.3M apps, scraped June 2021).

## Research question
On Google Play, how does app demand (install tier) differ by **monetization model**
(Paid / Free / Free+Ads / Free+IAP / Free+Ads+IAP) and by **category** — and how large are those
differences in practice?

## Key findings
- Demand is extremely skewed: the median app has **500+** installs; only **2.1%** reach 1M+.
- Only **2.5%** of paid apps reach 100K+ installs, versus **32.1%** of free apps with both ads and in-app purchases.
- Free vs Paid overall is a **small** effect (rank-biserial r = 0.20); Paid vs plain Free is **negligible** (r = 0.04);
  Paid vs Free + Ads + IAP is **large** (r = 0.61). Monetization model overall: ε² = 0.10 (medium).
- Category matters less (Cramér's V = 0.13 vs 0.18 for monetization). Free > Paid holds in 41 of 45 categories.
- Release composition changes weakly across 2010–2020 (category × year Cramér's V = 0.065). A damped share forecast reaches 0.54 percentage-point MAE on 2019–2020.
- Rating Count correlates 0.835 with install rank, so it is treated as a post-launch demand proxy and excluded from explanatory models.
- A leakage-aware baseline model using only pre-launch choices reaches ROC AUC 0.75.
- Association only, not causation. See `RESULTS.md` for every number and `DECISIONS.md` for the reasoning.

## View the dashboard
Open `dashboard/google_play_demand_dashboard.html` in any browser (works offline, no install needed).

## Reproduce
```bash
uv venv .venv && uv pip install -r requirements.txt
kaggle datasets download -d gauthamp10/google-playstore-apps -p data/raw --unzip
# then run notebooks/ in order
```

## Repository layout
| Path | Contents |
|---|---|
| `notebooks/01_audit` | Milestone 0 – source, data dictionary, quality audit |
| `notebooks/02_clean_stats` | Milestone 1 – cleaning log, descriptive + inferential statistics |
| `notebooks/03_static_viz` | Milestone 2 – static charts, design rationale, bias critique |
| `notebooks/04_dashboard` | Milestone 3 – interactive HTML dashboard |
| `notebooks/05_ml_baseline` | Optional – baseline model predicting install tier |
| `notebooks/06_trends_reviews` | Release-share trends, within-cohort success, forecast and review-bias analysis |
| `figures/` | Exported PNG charts |
| `dashboard/` | Self-contained interactive dashboard (open in any browser) |
| `data/processed/` | Cleaned data (raw data is not committed; see Reproduce) |
| `DECISIONS.md` | Decision log: every scoping/cleaning decision and its reasoning |
| `RESULTS.md` | All key numbers in one place |
| `SPEECH.md` | 8-minute talk script |
| `STORY_FLOW.md` | Thought-process diagram that matches the talk |
| `dashboard/USABILITY_TEST.md` | Peer usability test plan and revision log |
| `build.sh` | Converts a notebook script (`notebooks/*.py`, jupytext) to `.ipynb` and executes it |
