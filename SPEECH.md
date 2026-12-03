# Talk Script: "The App Gold Rush" (~8 min, solo)

*Italics* = what to do. `[brackets]` = fill in after your peer test of the dashboard. Every number comes from the notebooks.
Each `## Slide N` section below is also that slide's speaker notes (slides/build_slides.py reads this file).

---

## Slide 1 · 0:00–0:30 · Intro and title
"Hi everyone, I'm Zeth Tang. My project is called 'The App Gold Rush'. Almost everyone has a phone full of apps, but have you ever wondered how many apps nobody ever downloads? That's what I wanted to find out.

From 2010 to 2020, making an Android app got so easy that everyone made one. It was like a gold rush. I looked back at those years on Google Play to see which apps actually got noticed."

## Slide 2 · 0:20–0:50 · Goal
"Every app in my data has a release date, so I can look back year by year. One thing to know: apps that were deleted before 2021 are not in the data.

My question is simple. With so many apps, which ones got noticed? I say an app 'got noticed' if it reached 100,000 installs. And what did those apps have in common?

I answer this in eight steps: a question, a guess, a chart, and an answer. I did this project alone."

## Slide 3 · 0:50–1:20 · Why this dataset
"My data is 2.3 million Google Play apps, collected in June 2021, from Kaggle. I picked it because every app shows how many installs it has, how it makes money, and when it came out. Apple's data doesn't show installs.

What it can't tell us: installs are ranges like '10,000 plus', deleted apps are missing, and we don't know if people kept using an app. So 'noticed' means downloaded, not kept."

## Slide 4 · 1:20–1:45 · Cleaning
"I removed only 135 broken rows. I kept over a million apps that had no ratings, because removing them would make the store look more successful than it really is. Older apps had more time to get installs, so when I look at trends, I compare apps from the same year."

## Slide 5 · 1:45–2:05 · Step 1: the flood
"Step one: how crowded did the store get? 4,600 new apps came out in 2010. 545,000 came out in 2020. That's 117 times more. So yes, the store got very crowded."

## Slide 6 · 2:05–2:25 · Step 2: most apps sank
"Step two: did most apps get noticed? No. The middle app has about 500 installs. More than half never reach 1,000. Only 2% reach a million. So the real question is: what do the few winners have in common?"

## Slide 7 · 2:25–3:00 · Step 3: what goes with more installs
"Step three: I gave every column a score from zero to one, for how closely it moves with installs. This is a quick first look, not proof.

Number of ratings scores highest, but it goes both ways: people see it before installing, and installs add ratings. Release year is next, mostly because older apps had more time. Of the things a developer chooses, how the app makes money scores highest, ahead of category."

## Slide 8 · 3:00–3:35 · Step 4: do star ratings explain it?
"Step four: people read reviews before they install, so I guessed that higher-rated apps would win more.

I compared apps with about the same number of ratings, and found the opposite. In every group, apps with 4.5 to 5 stars were the least likely to reach 100,000 installs. For example, 9.8% versus 23 to 29%. So my guess was wrong. That doesn't mean good stars hurt an app. Small apps often get five stars from a few friends."

## Slide 9 · 3:35–4:15 · Step 5: how the winners make money
"Step five: how do the winners make money? Only 2.5% of paid apps reach 100,000 installs. For free apps with both ads and in-app purchases, it's 32%. That's 13 times more.

And it's not just 'free beats paid'. Paid apps and plain free apps do almost the same. The big jump comes with ads plus in-app purchases. I also checked inside each category, and free apps beat paid apps in 41 of 45 categories.

But this shows the two go together, not that one causes the other. The data is from 2021, so some popular apps may have added ads after they got big."

## Slide 10 · 4:15–4:45 · Step 6: how it changed over time
"Step six: how did this change over the years? In 2010, 17% of new apps cost money. By 2020, only 1% did. Free apps with ads and in-app purchases were only 5% of new apps in 2020, but they were 30% of the popular ones. So the store moved to 'free to download, pay later'."

## Slide 11 · 4:45–5:25 · Step 7: what kinds of apps got popular
"Step seven: each year, which kinds of apps did the popular apps come from? I counted each popular app once, so a few giant apps can't take over.

Games and fun apps grew. Simulation games went from under 1% of popular apps to 5.5%. Entertainment went from 5.5% to almost 10%. Action and Adventure games grew too. News, Books and Maps apps shrank.

My forecast says this keeps going slowly. But it's only a little better than guessing 'same as last year'."

## Slide 12 · 5:25–5:45 · Step 8: what the top 2% have in common
"Step eight: what do the top 2% of apps have in common? 39% are free with ads and in-app purchases, compared to 5% of other apps. 41% are games, compared to 16%. These are things they share, not proven reasons for their success."

## Slide 13 · 5:45–7:00 · Live demo
*Switch to the browser tab with `dashboard/google_play_demand_dashboard.html`.*

"Now you can check the story yourself.

*(Click 1M+.)* If I raise the bar to a million installs, the same kinds of apps still win.

*(Keep only 4.5–5.0 stars.)* If I keep only highly rated apps, the gap is still there: 31.6% versus 3.7%.

*(Reset, then click a category.)* When I click a category, every chart updates. If I hover, it shows how many apps are in each group.

*(Trends tab, pick Simulation.)* Here I pick a category and see its share of popular apps each year, plus the forecast.

I had [3] people try this dashboard. They said [main feedback], so I [change you made]."

## Slide 14 · 7:00–8:00 · What I found and what I learned
"So, did I reach my goal? For *what happened*, yes. The store got flooded and most apps were never noticed. Paid apps faded, and free apps with ads and in-app purchases were common among the winners. Popular apps moved toward games and fun. And star ratings didn't pick out the winners.

For *why* it happened, no. This data can't tell us why people chose an app, whether they kept using it, or whether ads cause more installs. For that, we'd need review text, usage data and marketing data.

My advice: compare apps of the same age, look at how big the difference is, and don't trust star ratings as a sign of quality.

What I learned: every question you ask the data can change the story, so check each guess before you believe it. Thank you."

---
**If time runs short, cut:** the category click in the demo. Keep the reviews step and the "go together, not cause" part.
