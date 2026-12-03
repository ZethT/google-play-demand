# What 2 Million Apps Say About Demand
**Zeth Tang — CS133, Fall 2026 — Final Project**

End-to-end analysis (Prepare → Analyze → Visualize → Predict → Evaluate Responsibly) of the
Google Play Store snapshot (Kaggle `gauthamp10/google-playstore-apps`, ~2.3M apps, scraped June 2021).

## Research question
On Google Play, how does app demand (install tier) differ by **monetization model**
(Paid / Free / Free+Ads / Free+IAP / Free+Ads+IAP) and by **category** — and how large are those
differences in practice?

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
| `figures/` | Exported PNG charts |
| `dashboard/` | Self-contained interactive dashboard (open in any browser) |
| `data/processed/` | Cleaned data (raw data is not committed; see Reproduce) |
| `DECISIONS.md` | Decision log: every scoping/cleaning decision and its reasoning |
