# Talk Script: "The App Gold Rush" (~8 min, solo)

*Italics* = stage directions. `[brackets]` = fill in after your peer usability test. Every number comes from an executed notebook.
Each `## Slide N` section below is also that slide's speaker notes (slides/build_slides.py reads this file).

---

## Slide 1 · 0:00–0:20 · Title
"Between 2010 and 2020, building an Android app became so easy that everyone joined in. It was a gold rush. My project replays that decade of Google Play to find out who actually got noticed."

## Slide 2 · 0:20–0:55 · Goal and the chain of questions
"The course example used the Titanic: who survived the sinking, and what did survivors have in common? I asked the same kind of question about apps: in a flood of apps, which ones got noticed, meaning reached 100,000 installs, and what did they have in common?

I'll answer it as a chain of eight questions. For each one I state an assumption, test it with a graph, and give a verdict. I did this project solo, so I did every stage."

## Slide 3 · 0:55–1:25 · Why this dataset
"The data is a public Kaggle snapshot of 2.3 million Google Play apps from June 2021. I chose it because it records installs for every app. Apple's data only has rating counts. It also records each app's business model and release date, which lets me replay the history.

What it can't tell us: installs are ranges, removed apps are missing, and there's no usage data. So 'noticed' means downloaded, not kept."

## Slide 4 · 1:25–1:50 · Cleaning
"I removed only 135 broken rows. I kept over a million never-rated apps, because deleting them would make the store look more successful than it is. Because older apps had more time to collect installs, I always compare apps released in the same year. And with 2.3 million apps every p-value is tiny, so I report effect sizes."

## Slide 5 · 1:50–2:10 · Step 1: the flood
"First question: how crowded did the store get? 4,600 new apps in 2010, and 545,000 in 2020, 117 times more. Confirmed: it became a huge crowd. Early years are undercounted, because removed apps are missing."

## Slide 6 · 2:10–2:30 · Step 2: most apps sank
"Did most apps get noticed? No. The median app has 500 installs, more than half never reach a thousand, and only 2% reach a million. So the real question is: what do the few winners share?"

## Slide 7 · 2:30–3:05 · Step 3: what is related to installs
"So I compared every column on one scale, from zero to one. Number of ratings is by far the strongest, but that's tricky: people see it before installing, and every install can add a rating, so it works both ways. Release year is next, but that's just age. Among the things a developer chooses, the business model is strongest, ahead of category. Price and size barely matter. So next I check reviews, then business model."

## Slide 8 · 3:05–3:40 · Step 4: do star ratings explain it?
"Users read reviews before installing, so I assumed better-rated apps would win more. I compared apps with the same number of ratings. The result was the opposite: 4.5-to-5-star apps were the least likely to reach 100K, 9.8% versus 23 to 29%. Verdict: not supported. That doesn't mean stars hurt downloads. Small apps often get friendly five-star ratings from a few fans."

## Slide 9 · 3:40–4:20 · Step 5: the winning business model
"Business model. Only 2.5% of paid apps reach 100K, versus 32% of free apps that have both ads and in-app purchases, 13 times more. And it's not just 'free beats paid': paid versus plain free is almost no difference, r equals 0.04. The big gap, r equals 0.61, is with ads plus in-app purchases. It holds in 41 of 45 categories.

Verdict: a link, not a cause. These flags were recorded in 2021, so some winners may have added ads after they got popular."

## Slide 10 · 4:20–4:50 · Step 6: how it changed over time
"How did this change over the decade? Paid apps fell from 17% of new apps to 1%. Free apps with ads and in-app purchases are only 5% of 2020's new apps, but 30% of 2020's popular apps, up from 17%. Confirmed: the market moved to 'free to download, earn money later.'"

## Slide 11 · 4:50–5:30 · Step 7: what users installed
"What kinds of apps did users install most? For each release year, I looked at which categories the popular apps came from, so every app is compared with apps of the same age. Simulation grew from under 1% of the popular apps to 5.5%, Entertainment from 5.5 to almost 10%, plus Action and Adventure. News, Books and Maps shrank. My forecast says this continues slowly, though honestly it only barely beats 'same as last year'. The trend: installs moved from reading and utility apps to games and entertainment."

## Slide 12 · 5:30–5:50 · Step 8: portrait of a winner
"Putting it together, here's the top 2%: 39% are free with ads and in-app purchases, versus 5% of other apps, and 41% are games, versus 16%. They're also bigger and older. These are shared traits, not proven reasons."

## Slide 13 · 5:50–7:00 · Live demo
*Switch to the browser tab with `dashboard/google_play_demand_dashboard.html`.*

"The dashboard lets you test the story yourself. *(Click 1M+.)* Raise the bar to a million installs and the same models win. *(Keep 4.5–5.0 stars.)* Keep only well-rated apps and the gap is still 31.6% versus 3.7%. *(Reset, click a category.)* Clicking a category filters every chart, and hovering shows the sample size. *(Trends tab, pick Simulation.)* Here's a category's share of popular apps by year, with the forecast.

I had [3] people test this dashboard. [Main feedback], so I [change you made]."

## Slide 14 · 7:00–8:00 · Goal met, recommendation, lesson
"Did I meet the goal? For *what happened*, yes. The store flooded and most apps sank. Paid faded and free apps with ads and in-app purchases won. Installs shifted to games and entertainment. And star ratings don't separate the winners.

For *why*, no. This data can't tell us why users chose an app, whether they kept using it, or whether ads cause installs. That needs review text, retention and marketing data.

My recommendation for anyone studying app success: treat installs as ranks, compare apps of the same age, report effect sizes, and don't treat star ratings as proof of quality.

What I learned: every question you ask the data can change the story, so check each assumption before you claim it. Thank you."

---
**If time runs short, cut:** Slide 4's test sentence and the category click in the demo. Keep the reviews step and the "link, not cause" verdict.
