# Story Flow: The App Gold Rush

The June 2021 snapshot lets us replay what happened on Google Play from 2010–2020. The story follows one chain: question → assumption → graph → what it shows → verdict.

```mermaid
flowchart TD
  A["Why this dataset?"] --> B["Google has installs, dates, monetization, and 48 categories"]
  B --> C["How crowded did the store get?"]
  C --> D["Figure 11: listed releases grew 4,641 to 544,872"]
  D --> E["Did most apps get noticed?"]
  E --> F["Figure 01: median 500+; 54% below 1,000"]
  F --> G["What is related to installs?"]
  G --> H["Figure 13: reviews and age lead; monetization is strongest developer choice"]
  H --> I["Do stars explain installs?"]
  I --> J["Figure 14: not supported within review-count bands"]
  J --> K["Which business models did winners use?"]
  K --> L["Figures 02, 12, 06: freemium association; direction unknown"]
  L --> M["What did users install, year by year?"]
  M --> N["Figures 16 and 08: compare within release year"]
  N --> O["Popular mix shifts toward games and entertainment"]
  O --> P["What does a winner look like?"]
  P --> Q["Figure 15: top-2% portrait, not a recipe"]
  Q --> R["Goal met, with causal and usage questions left open"]
```

## Story beats

| # | Question | Assumption | Graph | What it shows | Verdict |
|---|---|---|---|---|---|
| 0 | Why this dataset? | Installs are a better reach measure than Apple rating counts. | Source comparison | Google also has monetization, dates, and 48 categories. | Use Google only. |
| 1 | How crowded did the store get? | Count releases still listed in June 2021. | Figure 11 | **4,641 (2010) → 544,872 (2020), 117×.** | Confirmed, but early missing apps likely overstate growth. |
| 2 | Did most apps get noticed? | Keep install ranges as ordered buckets. | Figure 01 | Median **500+**; **54%** below 1,000; **2.1%** at 1M+. | Most apps sank. |
| 3 | What is related to installs? | Use rank-based descriptive strengths, not causal claims. | Figure 13 | Ratings count **0.697**, year **0.122**, stars **0.103**, monetization **0.097**. | Reviews and age lead, but cannot explain why. |
| 3b | Do stars explain installs? | Compare stars within broad review-count bands. | Figure 14 | Higher stars do not have higher 100K+ rates inside the bands. | Not supported as an explanation. This does not prove harm. |
| 4 | Which business models did winners use? | Treat 2021 flags as recorded traits, not known launch choices. | Figures 02, 12, 06 | 100K+ ranges from **2.5% Paid** to **32.1% Free + Ads + IAP**; free leads in 41/45 categories. | Association confirmed; direction unknown. |
| 5 | What did users install most, year by year? | Each year's 100K+ apps are the denominator. | Figure 16 | The popular-app mix moves toward entertainment and games. | Installs shifted by category. |
| 5b | Which categories stand out after age control? | Compare each category with all apps from the same release year. | Figure 08 | Simulation **3.61×** lift; Business **0.32×**. | Same-year gaps remain. |
| 6 | What does a winner look like? | Describe 1M+ apps against the rest. | Figure 15 | More games and Free + Ads + IAP; older and larger median app. | Shared traits, not reasons. |
| 7 | Goal met? | Separate answered and unanswered questions. | Conclusion | The decade and recorded relationships are described. | Why, retention, usage, and causal direction remain open. |

## Interpretation rules

- “Noticed” always means 100K+ installs unless the top-2% portrait says 1M+.
- Installs mean reach, not active use or retention.
- Time comparisons use the same release-year cohort.
- Reviews are two-way. People can read reviews before installing, and installs also create ratings.
- Figures 07, 09, and 10 are superseded. Release share may appear only as background about developer supply.
