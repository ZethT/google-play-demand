# Talk Script: "What 2 Million Apps Say About Demand" (~8 min, solo)

*Italics* = stage directions. `[brackets]` = fill in after your peer usability test. Every other number is real.

---

### 0:00–0:45 · Hook and question
*Slide 1: title*

"There are over two million apps on Google Play, and 54% of them never reach a thousand installs.
So what separates the ones people actually download?

My question was: **on Google Play, how does app demand differ by monetization model and by category, and how
large are those differences in practice?** That last part matters, and I'll come back to it.

My audience is app-store researchers, so at the end I'll tell you what I found and how I think this kind of data
should be studied."

### 0:45–2:15 · What I did: the decisions
*Slide 2: pipeline → Slide 3 when you reach the three decisions*

"I did this project solo, so I owned every stage, from data preparation to the dashboard and a small model.

I made three decisions early, and each one shaped the project.

**First, I dropped the Apple App Store.** Apple doesn't publish installs, only rating counts, and rating counts
measure who left a review, not who downloaded. Comparing those with Google installs would compare two different
things. So I chose one store and one consistent demand measure.

**Second, I didn't use ad-spend data.** App-level ad spend isn't public, and borrowing industry averages would
have meant presenting invented numbers as real. Instead I used what the store records for every app: whether it's
paid, shows ads, or sells in-app purchases. That gives five monetization models.

**Third, I treated installs as ranked buckets.** The store shows ranges like '10,000+', so I treated those public
tiers as ranked data, then checked the result with the dataset's finer `Maximum Installs` count. It gave the same answer."

*Slide 4: data prep*

"The raw data had 2.3 million apps and 24 columns. My cleaning log records every decision. I removed only 135 broken
rows. I kept the 1.08 million apps that were never rated, because dropping them would remove mostly small apps and
make the store look more successful than it is. I also dropped developer emails and names, since the question
doesn't need personal data."

### 2:15–4:15 · What I found
*Slide 5: chart 1, install distribution*

"Demand is extremely skewed. The median app sits at **500+ installs**, and only **2.1%** of apps reach a million.
That's why I used medians and ranks: one blockbuster would distort any average."

*Slide 6: chart 2, reach by monetization*

"Here's the main finding. Only **2.5% of paid apps** reach 100,000 installs. For free apps with **both ads and
in-app purchases**, it's **32%**, about 13 times as many.

**And here's the catch I promised.** With 2.3 million apps, every test is 'significant'. Every p-value I got was
below 0.001, so the p-value tells you almost nothing. The useful number is the **effect size**. Free versus paid
overall is only a **small** effect, r = 0.20. When I split the free apps, paid versus *plain* free is
**negligible**, r = 0.04. The **large** gap, r = 0.61, appears only when an app combines ads and in-app purchases.
So charging money isn't the big divider. The strongest association is with combining ads and in-app purchases."

*Slide 7: category*

"By category, games like Simulation and Role Playing reach big audiences most often, around 35%, while Events and
Business reach only 1–2%. But category is a weaker factor than monetization: Cramér's V is 0.13 versus 0.18. And the
free-over-paid pattern holds inside **41 of 45 categories**. It disappears only in some game genres like Action and
Strategy, where paid games compete evenly."

### 4:15–6:15 · Live dashboard demo
*Slide 8: LIVE DEMO, then switch to the browser tab with `dashboard/google_play_demand_dashboard.html`*

"Static charts tell one story. The dashboard lets you test it.

At the top are the **filters**: category, monetization model, star rating, and what 'high demand' means.
The **summary tiles** below update with every click.

*(Click the "1M+ installs" chip.)* If I raise the bar to a million installs, the ranking stays the same: Free + Ads +
IAP at 13%, Paid at 0.2%. So my conclusion doesn't depend on one cut-off.

*(Uncheck all ratings except 4.5–5.0.)* If I keep only apps rated 4.5 stars or higher, the gap is still there:
32% versus 4%. So the gap persists among highly rated apps. Ratings come after launch, though, so this can't rule out other explanations.

*(Reset. Click "Education" in the category chart.)* Clicking a bar **filters every other chart**. Education is the
biggest category but only 4.8% of its apps reach 100K. *(Hover over a bar.)* Hovering shows the exact share and the
sample size, and small groups are greyed out and marked 'small n', so nobody over-reads them.

I had [3] people test this dashboard. [Main feedback], so I [change you made]."

### 6:15–6:45 · Prediction (bonus)
*Slide 9*

"Finally: can choices made before launch (category, monetization, price) predict whether an app reaches 100K?
Accuracy is a trap here. A model that always says 'no' is 92% accurate because only 8% of apps succeed. So I used
ROC AUC: my model scores **0.75** against a baseline of 0.50. I deliberately left out rating count, because it's
almost a copy of installs and would let the model cheat. The model also works much better in some categories
than others, so most of demand depends on things this dataset doesn't capture."

### 6:45–7:30 · Bias, limits and recommendation
*Slide 10*

"Four limits. **Survivorship:** removed apps aren't in the data. **Snapshot:** June 2021, one storefront.
**Buckets:** '1,000,000+' hides the difference between one million and 4.9 million. **Correlation:** I can't say
ads *cause* installs. Popular apps may simply be the ones worth building an in-app store for.

So my recommendation has two parts.
**On the findings:** on Google Play, demand concentrates in free apps that combine ads and in-app purchases;
paid and plain free apps are a small-audience niche.
**On method:** if you study this kind of data, treat installs as ranks, report effect sizes rather than p-values,
and never compare one store's installs with another store's ratings."

### 7:30–8:00 · What I learned
"The biggest thing I learned is that the most important decisions happened before any analysis. Dropping a dataset
and refusing to invent ad-spend numbers made my findings smaller, but defensible. And with big data, the question
isn't 'is it significant?', it's 'how big is it?'. Thank you, and I'm happy to take questions."

---
**If time runs short, cut:** the prediction section (6:15–6:45) first, then the Education step of the demo.
