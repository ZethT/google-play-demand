# Talk Script: "What 2 Million Apps Say About Demand" (~8 min, solo)

*Italics* = stage directions. `[brackets]` = fill in after your peer usability test. Every other number comes from an executed notebook.
Each `## Slide N` section below is also that slide's speaker notes (slides/build_slides.py reads this file).

---

## Slide 1 · 0:00–0:30 · Title and question
"There are over two million apps on Google Play, and 54% never reach a thousand installs. So what separates the apps people actually download, and which kinds of apps are trending?

I asked two questions: how does demand differ by monetization model and category, and how large are those differences? And what is trending each year, and what might trend next?"

## Slide 2 · 0:30–0:45 · One owner, whole pipeline
"I did this project solo, so I owned every stage: preparing the data, the statistics, the static charts, the dashboard, and the forecast and prediction models."

## Slide 3 · 0:45–1:20 · Why this dataset
"My data is a public Kaggle dataset: 2.3 million Google Play apps with 24 columns, scraped in June 2021.

I chose it for three reasons. It records installs for every app, a direct demand measure; the Apple dataset only has rating counts, which measure reviews, not downloads. It records real business choices for every app: paid, ads, in-app purchases. And it has release dates, which make the yearly trend question possible.

Three things to watch: installs are ranges like '10,000+', it's one snapshot so removed apps are missing, and 47% of apps have never been rated."

## Slide 4 · 1:20–1:45 · Three early decisions
"That led to three decisions. One store and one demand measure. Real monetization flags instead of an invented ad-spend number. And install ranges treated as ordered ranks, which I double-checked with the dataset's finer Maximum Installs count. It gave the same answer."

## Slide 5 · 1:45–2:10 · Preparation
"I removed only 135 broken rows. I kept the 1.08 million never-rated apps, because deleting them would mostly remove small apps and make the store look more successful than it is. I also removed developer emails and names, since the question doesn't need personal data."

## Slide 6 · 2:10–2:30 · Demand is skewed
"Demand is extremely skewed. The median app is in the 500-plus bucket, and only 2.1% reach a million. That's why I use ranks, medians and threshold shares instead of averages."

## Slide 7 · 2:30–3:05 · Main finding
"Only 2.5% of paid apps reach 100,000 installs. For free apps with both ads and in-app purchases, it's 32.1%, about thirteen times as many.

With 2.3 million apps every p-value is tiny, so the effect size is what matters. Paid versus plain free is negligible, r = 0.04. The large gap, r = 0.61, is paid versus free with ads and in-app purchases. Charging money alone isn't the divider."

## Slide 8 · 3:05–3:25 · Category
"Category matters too, but less: Cramér's V is 0.13, versus 0.18 for monetization. Free ranks above paid inside 41 of 45 categories; the gap mostly disappears in a few game genres like Action and Strategy."

## Slide 9 · 3:25–4:20 · What's trending, and the age trap
"Now trends. A snapshot creates a trap: installs pile up with age. 47.6% of 2010 apps had reached 100K by 2021, but only 3.7% of 2020 apps. So I never compare raw installs across years.

Instead, I look at each category's share of new releases. Within Games, Adventure grew from 0.4% to 6.8% of releases, and Sports fell from 31.5% to 10.3%. Within Apps, Music & Audio grew and Tools shrank.

For success, I compare each category only with apps released the same year. Simulation reaches 100K at 3.6 times its year's average, every single year. Business is at about a third of the average almost every year."

## Slide 10 · 4:20–5:00 · Forecast and reviews
"My forecast, tested on 2019 and 2020, predicts small, gradual shifts: Adventure, Action and Simulation up in Games; Education, Music & Audio and Food & Drink up in Apps; Sports and Tools down. Honestly, it only barely beats 'next year looks like this year', 0.54 versus 0.56 points of error, and most predicted changes are smaller than the uncertainty.

Why not use reviews? Rating count moves almost in lockstep with installs, ρ = 0.835, because reviews come after downloads. Using it would let a model cheat. And star ratings are misleading: 23% of apps with 2 to 10 reviews show a perfect 5.0, versus under 1% with a hundred or more."

## Slide 11 · 5:00–6:15 · Live dashboard demo
*Switch to the browser tab with `dashboard/google_play_demand_dashboard.html`.*

"The dashboard lets you test the story yourself.

*(Monetization tab, click 1M+.)* At a million installs the ranking holds: 13.4% for free with ads and in-app purchases versus 0.2% for paid. *(Keep only 4.5–5.0 stars.)* Among highly rated apps it's still 31.6% versus 3.7%. *(Reset, click Education.)* Clicking a bar filters every chart, and hovering shows the sample size.

*(Trends tab.)* Here I pick Games or Apps and a category to see its release share over time, the same-year comparison heatmap, and the dashed forecast with its error band.

I had [3] people test this dashboard. [Main feedback], so I [change you made]."

## Slide 12 · 6:15–6:40 · Prediction
"Can choices made before launch predict reaching 100K? Accuracy is a trap: always saying 'no' is 92% accurate, because only 8% succeed. My model's ROC AUC is 0.749 versus 0.50 for guessing. Useful, but most of demand depends on things this dataset doesn't contain."

## Slide 13 · 6:40–8:00 · Limits, recommendation, what I learned
"Four limits. Removed apps are missing. It's one June 2021 snapshot. Install ranges hide differences inside each range. And everything is association, not cause: I can't say ads cause installs or that a genre causes success.

My findings: demand concentrates in free apps that combine ads and in-app purchases, and the category mix shifts slowly. My method advice: treat installs as ranks, compare apps within the same release year, report effect sizes and test error, and keep review counts out of explanatory models.

The biggest lesson: the most important choices came before any model: picking a fair measure, keeping the unsuccessful apps, fixing the app-age comparison, and refusing a feature that leaks the answer. With big data, the question isn't 'is it significant?' It's 'how large is it, and is the comparison fair?' Thank you."

---
**If time runs short, cut:** Slide 12 (prediction) first, then the Education click in the demo. Keep the release-year caveat.
