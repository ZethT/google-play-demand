# Peer Usability Test: Google Play Demand Explorer

**Goal:** check that someone who has never seen the dashboard can find answers without help, and fix what blocks them.
**Participants:** 3 peers (classmates or friends), about 5–7 minutes each, one at a time.
**Setup:** open `google_play_demand_dashboard.html` in a browser at the default view. Say: *"Think aloud. I won't help; there are no wrong answers."*

## Tasks (read aloud one at a time; note time and whether they succeed without help)
| # | Task | Success looks like |
|---|---|---|
| T1 | "Which monetization model is most likely to reach 100K+ installs?" | Names Free + Ads + IAP from the first chart |
| T2 | "Is that still true if 'high demand' means 1M+ installs?" | Switches the threshold chip and re-reads the chart |
| T3 | "How does the Education category compare with all apps?" | Uses the dropdown or clicks Education in the category chart; reads the KPI |
| T4 | "Show only paid apps. Which category does best?" | Clicks the Paid bar or unchecks the other chips; reads top of category chart; notices "small n" |
| T5 | "Does the pattern hold for apps rated 4.5 stars or higher only?" | Unchecks other rating chips |
| T6 | "Get back to the starting view." | Uses Reset |
| T7 | "Open Trends and show Simulation. What share of 2020's 100K+ apps came from it?" | Opens Trends, keeps Games, selects Simulation, and reads the 2020 point |
| T8 | "In the lift heatmap, what does a value above 1 mean?" | Says the category's 100K+ rate is above the overall rate for apps released that year |
| T9 | "Which years are forecast rather than observed?" | Identifies dashed 2021 and 2022 values |
| T10 | "Switch to Apps and select News & Magazines. Is its popular-app share forecast to rise or fall by 2022?" | Switches the radio, selects the category, and reads “falls” in the answer box |

## Follow-up questions
1. What was the most confusing part?
2. Was anything you expected to click not clickable?
3. Were the colours and labels easy to tell apart? (Ask if they have any colour-vision deficiency, optional.)
4. On a scale of 1–5, how easy was it to answer the questions?
5. One thing you would add or change?

## Results (fill in after testing)
| Participant | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | Ease (1–5) | Main comment |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | | | | | | | | | | | | |
| P2 | | | | | | | | | | | | |
| P3 | | | | | | | | | | | | |

## Revision log
| # | Feedback (who) | Problem observed | Change made | Status |
|---|---|---|---|---|
| R1 | | | | |
| R2 | | | | |
| R3 | | | | |

## Changes already made during self-testing (before peer tests)
| Change | Reason |
|---|---|
| Install-tier legend ordered low → high | Legend was listed in reverse (1M+ first), which contradicted the bar order |
| "Small n" labels and grey bars for groups under 100 apps | Prevents over-reading tiny categories (e.g. paid apps in a niche category) |
| Table view for the main chart | Accessibility: two colours have < 3:1 contrast on white, so a text alternative is provided |
| Trends denominator changed to each release year's 100K+ apps | Keeps the trend focused on what users installed, not developer release supply |
| Observed line solid; 2021–2022 forecast dashed | Makes forecast status readable without relying on colour |
