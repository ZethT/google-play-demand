# Story Flow: How the Reasoning Unfolds

The talk follows the order a person naturally thinks through this project:
question → doubts → decisions → evidence → findings → stress tests → limits → recommendation.
Diamonds are decision points. Each subgraph matches a section of `SPEECH.md`.

```mermaid
flowchart TD
  subgraph Q["Question"]
    Q1["What separates downloaded apps?"] --> Q2{"Is demand comparable across stores?"}
  end
  subgraph D["Decisions"]
    D1["Use Google install tiers"] --> D2["Use recorded monetization flags"] --> D3["Keep never-rated apps"] --> D4{"Are p-values informative here?"}
    D4 -->|No| D5["Report ranks and effect sizes"]
  end
  Q2 -->|No| D1
  subgraph F["Findings"]
    F1["Demand is extremely skewed"] --> F2["Paid vs plain free: negligible"] --> F3["Ads plus IAP: large gap"] --> F4["Category matters less"] --> F5["Pattern holds across categories"]
  end
  D5 --> F1
  subgraph T["Dashboard test"]
    T1{"Does the pattern survive filters?"} --> T2["Raise threshold to 1M+"] --> T3["Keep only 4.5★+ apps"] --> T4["Inspect Education and sample size"] --> T5{"Can launch choices predict reach?"}
    T5 -->|Partly| T6["Leakage-aware model: 0.749 AUC"]
  end
  F5 --> T1
  subgraph L["Limits"]
    L1["Removed apps are missing"] --> L2["One June 2021 snapshot"] --> L3["Buckets hide exact scale"] --> L4{"Can association prove causation?"}
  end
  T6 --> L1
  subgraph R["Recommendation"]
    R1["Describe association, not causation"] --> R2["Use ranks and effect sizes"] --> R3["Avoid cross-store proxy comparisons"]
  end
  L4 -->|No| R1
```

## The seven beats

| # | Question at that moment | Answer | Evidence |
|---|---|---|---|
| 1 | Can I compare demand across stores? | No: Google installs only; recorded monetization flags instead of ad spend (D1, D5) | Chart 01 |
| 2 | Could cleaning make the store look better? | Keep 1,082,523 never-rated apps; remove only 135 broken rows (D9) | Chart 01, cleaning log |
| 3 | With millions of apps, what can I trust? | Ranks and effect sizes; outliers don't drive it (r 0.20 → 0.19) (D6, D12) | `02_clean_stats` robustness check |
| 4 | Is charging money the divider? | Paid vs plain free r = 0.04 (negligible); Paid vs Free + Ads + IAP r = 0.61 (large); 2.5% vs 32.1% reach 100K+ | Charts 02, 03 |
| 5 | Is it just category? | Category matters less (V = 0.13 vs 0.18); free ranks higher in 41 of 45 categories | Charts 04–06 |
| 6 | Does it survive pushback? | At 1M+: 0.2% vs 13.4%. Among 4.5★+ apps: 3.7% vs 31.6% | Live dashboard |
| 7 | Can it predict or prove cause? | Predicts partly (ROC AUC 0.749); observational, so no causal claim (D8, D13, D14) | Prediction and limits slides |

*Plan and diagram drafted with Codex, reviewed against `RESULTS.md` and `DECISIONS.md`.*
