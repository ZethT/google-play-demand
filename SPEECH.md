# Talk Script: "The App Gold Rush" (~7 min, solo)

*Italics* = what to do. `[brackets]` = fill in after your peer test of the dashboard. Every number comes from the notebooks.
Each `## Slide N` section below is also that slide's speaker notes (slides/build_slides.py reads this file).

---

## Slide 1 · 0:00–0:20 · Intro
"Hi, I'm Zeth Tang. My project is 'The App Gold Rush'. From 2010 to 2020, making an Android app got so easy that everyone made one. I wanted to know: which apps actually got noticed?"

## Slide 2 · 0:20–0:40 · Goal
"An app 'got noticed' if it reached 100,000 installs. I ask what those apps had in common, in eight steps: a question, a guess, a chart, and an answer. I did this project alone."

## Slide 3 · 0:40–1:05 · Why this dataset
"My data is 2.3 million Google Play apps from Kaggle, collected in June 2021. Every app shows its installs, how it makes money, and when it came out. Apple's data doesn't show installs.

Limits: installs are ranges, deleted apps are missing, and there's no usage data. So 'noticed' means downloaded, not kept."

## Slide 4 · 1:05–1:25 · Cleaning
"I removed only 135 broken rows. I kept over a million unrated apps, so the store doesn't look more successful than it is. Older apps had more time to get installs, so for trends I compare apps from the same year."

## Slide 5 · 1:25–1:40 · Step 1: the flood
"Step one: 4,600 new apps came out in 2010, and 545,000 in 2020. That's 117 times more. The store got very crowded."

## Slide 6 · 1:40–1:55 · Step 2: most apps sank
"Step two: most apps were never noticed. More than half never reach 1,000 installs. Only 2% reach a million."

## Slide 7 · 1:55–2:25 · Step 3: what goes with more installs
"Step three: I scored every column from zero to one by how closely it moves with installs. Number of ratings scores highest, but it goes both ways: people read ratings before installing, and installs add ratings. Release year is next, mostly because of age. Of the developer's own choices, how the app makes money scores highest."

## Slide 8 · 2:25–2:55 · Step 4: do star ratings explain it?
"Step four: I guessed higher-rated apps would win more. Among apps with a similar number of ratings, it was the opposite: 4.5-to-5-star apps were the least likely to reach 100,000. So my guess was wrong. Small apps often get five stars from a few friends."

## Slide 9 · 2:55–3:30 · Step 5: how winners make money
"Step five: only 2.5% of paid apps reach 100,000 installs, versus 32% of free apps with both ads and in-app purchases. That's 13 times more. Paid and plain free apps do about the same; the big jump comes with ads plus in-app purchases.

But they go together; that doesn't prove one causes the other. Some popular apps may have added ads after they got big."

## Slide 10 · 3:30–3:55 · Step 6: change over time
"Step six: in 2010, 17% of new apps cost money. By 2020, only 1%. Free apps with ads and in-app purchases were just 5% of new apps, but 30% of the popular ones. The store moved to 'free to download, pay later'."

## Slide 11 · 3:55–4:30 · Step 7: what got popular
"Step seven: each year, which kinds of apps were the popular ones? Games and entertainment grew. Simulation went from under 1% to 5.5%, Entertainment from 5.5% to almost 10%. News, Books and Maps shrank. My forecast says this continues slowly, but it's only a little better than guessing 'same as last year'."

## Slide 12 · 4:30–4:45 · Step 8: the top 2%
"Step eight: among the top 2% of apps, 39% are free with ads and in-app purchases, versus 5% of others, and 41% are games, versus 16%. These are shared traits, not proven reasons."

## Slide 13 · 4:45–6:00 · Live demo
*Switch to the browser tab with `dashboard/google_play_demand_dashboard.html`.*

"You can check this yourself on my dashboard.

*(Click 1M+.)* At a million installs, the same kinds of apps still win.

*(Keep only 4.5–5.0 stars.)* With only highly rated apps, the gap stays: 31.6% versus 3.7%.

*(Trends tab, pick Simulation.)* Here's a category's share of popular apps each year, with the forecast.

I had [3] people test it. They said [main feedback], so I [change you made]."

## Slide 14 · 6:00–7:00 · Conclusion
"So, what happened? The store flooded and most apps were never noticed. Paid apps faded, and free apps with ads and in-app purchases led among the winners. Popular apps shifted to games and entertainment. Star ratings didn't pick out the winners.

What this data can't tell us is why people chose an app, whether they kept using it, or whether ads cause installs.

My advice: compare apps of the same age, and don't treat star ratings as proof of quality. What I learned: check each guess before you believe it. Thank you."

---
**If time runs short, cut:** the Trends-tab click in the demo.
