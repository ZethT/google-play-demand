"""Build the final 8-minute presentation deck.

Run from the repository root:
    .venv/bin/python slides/build_slides.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "Final_Presentation.pptx"
FIGURES = ROOT / "figures"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

BG = RGBColor(250, 251, 252)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(31, 41, 51)
MUTED = RGBColor(92, 107, 120)
LIGHT = RGBColor(230, 236, 241)
PALE_BLUE = RGBColor(230, 243, 250)
BLUE = RGBColor(0, 114, 178)  # requested accent
ORANGE = RGBColor(230, 159, 0)  # Okabe-Ito
GREEN = RGBColor(0, 158, 115)  # Okabe-Ito
FONT = "Aptos"


NOTES = [
    """0:00–0:45 · Hook and question

There are over two million apps on Google Play, and 54% of them never reach a thousand installs.
So what separates the ones people actually download?

My question was: on Google Play, how does app demand differ by monetization model and by category, and how large are those differences in practice? That last part matters, and I'll come back to it.

My audience is app-store researchers, so at the end I'll tell you what I found and how I think this kind of data should be studied.""",
    """0:45–2:15 · What I did: the decisions

I did this project solo, so I owned every stage, from data preparation to the dashboard and a small model.""",
    """0:45–2:15 · What I did: the decisions (continued)

I made three decisions early, and each one shaped the project.

First, I dropped the Apple App Store. Apple doesn't publish installs, only rating counts, and rating counts measure who left a review, not who downloaded. Comparing those with Google installs would compare two different things. So I chose one store and one consistent demand measure.

Second, I didn't use ad-spend data. App-level ad spend isn't public, and borrowing industry averages would have meant presenting invented numbers as real. Instead I used what the store records for every app: whether it's paid, shows ads, or sells in-app purchases. That gives five monetization models.

Third, I treated installs as ranked buckets. The store shows ranges like '10,000+', so I treated those public tiers as ranked data, then checked the result with the dataset's finer `Maximum Installs` count. It gave the same answer.""",
    """0:45–2:15 · Data prep

The raw data had 2.3 million apps and 24 columns. My cleaning log records every decision. I removed only 135 broken rows. I kept the 1.08 million apps that were never rated, because dropping them would remove mostly small apps and make the store look more successful than it is. I also dropped developer emails and names, since the question doesn't need personal data.""",
    """2:15–4:15 · What I found

Demand is extremely skewed. The median app sits at 500+ installs, and only 2.1% of apps reach a million. That's why I used medians and ranks: one blockbuster would distort any average.""",
    """2:15–4:15 · What I found (continued)

Here's the main finding. Only 2.5% of paid apps reach 100,000 installs. For free apps with both ads and in-app purchases, it's 32%, about 13 times as many.

And here's the catch I promised. With 2.3 million apps, every test is 'significant'. Every p-value I got was below 0.001, so the p-value tells you almost nothing. The useful number is the effect size. Free versus paid overall is only a small effect, r = 0.20. When I split the free apps, paid versus plain free is negligible, r = 0.04. The large gap, r = 0.61, appears only when an app combines ads and in-app purchases. So charging money isn't the big divider. The strongest association is with combining ads and in-app purchases.""",
    """2:15–4:15 · Category

By category, games like Simulation and Role Playing reach big audiences most often, around 35%, while Events and Business barely reach 2%. But category is a weaker factor than monetization: Cramér's V is 0.13 versus 0.18. And the free-over-paid pattern holds inside 41 of 45 categories. It disappears only in some game genres like Action and Strategy, where paid games compete evenly.""",
    """4:15–6:15 · Live dashboard demo

Switch to browser and open `dashboard/google_play_demand_dashboard.html`.

Static charts tell one story. The dashboard lets you test it.

At the top are the filters: category, monetization model, star rating, and what 'high demand' means. The summary tiles below update with every click.

(Click the "1M+ installs" chip.) If I raise the bar to a million installs, the ranking stays the same: Free + Ads + IAP at 13%, Paid at 0.2%. So my conclusion doesn't depend on one cut-off.

(Uncheck all ratings except 4.5–5.0.) If I keep only apps rated 4.5 stars or higher, the gap is still there: 32% versus 4%. So the gap persists among highly rated apps. Ratings come after launch, though, so this can't rule out other explanations.

(Reset. Click "Education" in the category chart.) Clicking a bar filters every other chart. Education is the biggest category but only 4.8% of its apps reach 100K. (Hover over a bar.) Hovering shows the exact share and the sample size, and small groups are greyed out and marked 'small n', so nobody over-reads them.

I had [3] people test this dashboard. [Main feedback], so I [change you made].""",
    """6:15–6:45 · Prediction (bonus)

Finally: can choices made before launch (category, monetization, price) predict whether an app reaches 100K?
Accuracy is a trap here. A model that always says 'no' is 92% accurate because only 8% of apps succeed. So I used ROC AUC: my model scores 0.75 against a baseline of 0.50. I deliberately left out rating count, because it's almost a copy of installs and would let the model cheat. The model also works much better in some categories than others, so most of demand depends on things this dataset doesn't capture.""",
    """6:45–8:00 · Limits, recommendation, and what I learned

Four limits. Survivorship: removed apps aren't in the data. Snapshot: June 2021, one storefront. Buckets: '1,000,000+' hides the difference between one million and 4.9 million. Correlation: I can't say ads cause installs. Popular apps may simply be the ones worth building an in-app store for.

So my recommendation has two parts.
On the findings: on Google Play, demand concentrates in free apps that combine ads and in-app purchases; paid and plain free apps are a small-audience niche.
On method: if you study this kind of data, treat installs as ranks, report effect sizes rather than p-values, and never compare one store's installs with another store's ratings.

The biggest thing I learned is that the most important decisions happened before any analysis. Dropping a dataset and refusing to invent ad-spend numbers made my findings smaller, but defensible. And with big data, the question isn't 'is it significant?', it's 'how big is it?'. Thank you, and I'm happy to take questions.""",
]


def set_background(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, text, x, y, w, h, *, size=22, color=INK, bold=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.04,
             font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.space_after = Pt(0)
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_rich_lines(slide, lines, x, y, w, h, *, size=20, gap=8,
                   bullet=False, bullet_color=BLUE):
    """Add lines of [(text, bold, color), ...] runs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, segments in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        if bullet:
            r = p.add_run()
            r.text = "●  "
            r.font.color.rgb = bullet_color
            r.font.size = Pt(size - 2)
        for txt, bold, color in segments:
            r = p.add_run()
            r.text = txt
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
    return box


def add_title(slide, title, number, *, size=32):
    add_text(slide, title, 0.6, 0.27, 12.0, 0.62, size=size, bold=True,
             valign=MSO_ANCHOR.MIDDLE)
    line = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.6),
                                  Inches(0.97), Inches(1.0), Inches(0.055))
    line.fill.solid(); line.fill.fore_color.rgb = BLUE; line.line.fill.background()
    add_text(slide, f"{number:02d}", 12.45, 7.08, 0.38, 0.22, size=10,
             color=MUTED, align=PP_ALIGN.RIGHT)


def add_card(slide, x, y, w, h, *, fill=WHITE, line=LIGHT, radius=True):
    typ = MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE if radius else MSO_AUTO_SHAPE_TYPE.RECTANGLE
    shp = slide.shapes.add_shape(typ, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    shp.line.width = Pt(1)
    return shp


def add_label(slide, text, x, y, w, *, fill=PALE_BLUE, color=BLUE):
    shp = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(0.36))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill; shp.line.fill.background()
    add_text(slide, text, x, y + 0.015, w, 0.3, size=12, color=color, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_picture_contain(slide, path, x, y, w, h):
    """Place an image inside a box without changing its aspect ratio."""
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    return slide.shapes.add_picture(str(path), Inches(px), Inches(py),
                                    width=Inches(pw), height=Inches(ph))


def add_notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    tf.text = text


def build_deck():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # 1 — Title
    s = prs.slides.add_slide(blank); set_background(s)
    bar = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, Inches(0.18), SLIDE_H)
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
    add_label(s, "GOOGLE PLAY • 2,312,809 APPS", 0.85, 1.05, 3.25)
    add_text(s, "What 2 Million Apps\nSay About Demand", 0.8, 1.55, 8.9, 1.75,
             size=38, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "How demand differs by monetization model and category", 0.85, 3.48,
             8.8, 0.55, size=22, color=MUTED)
    add_text(s, "Zeth Tang", 0.85, 5.38, 3.0, 0.42, size=22, bold=True)
    add_text(s, "CS133 • Fall 2026\nDecember 3, 2026", 0.85, 5.84, 3.5, 0.75,
             size=18, color=MUTED)
    # Abstract demand motif.
    for i, (height, shade) in enumerate([(0.65, LIGHT), (1.05, LIGHT), (1.55, PALE_BLUE),
                                         (2.15, BLUE), (2.85, BLUE)]):
        x = 10.15 + i * 0.48
        shp = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                                 Inches(x), Inches(6.22 - height), Inches(0.28), Inches(height))
        shp.fill.solid(); shp.fill.fore_color.rgb = shade; shp.line.fill.background()
    add_text(s, "01", 12.45, 7.08, 0.38, 0.22, size=10, color=MUTED,
             align=PP_ALIGN.RIGHT)
    add_notes(s, NOTES[0])

    # 2 — Question + owned pipeline
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "One question, one end-to-end owner", 2)
    add_text(s, "How does app demand differ by monetization model and category —\nand how large are those differences in practice?",
             0.72, 1.25, 11.9, 1.12, size=25, bold=True, align=PP_ALIGN.CENTER,
             valign=MSO_ANCHOR.MIDDLE)
    add_label(s, "SOLO: I OWNED EVERY STAGE", 4.55, 2.62, 4.22)
    stages = ["Prepare", "Analyze", "Visualize", "Predict", "Evaluate"]
    for i, stage in enumerate(stages):
        x = 0.72 + i * 2.52
        add_card(s, x, 3.4, 2.02, 1.12, fill=WHITE, line=BLUE)
        add_text(s, str(i + 1), x + 0.14, 3.58, 0.34, 0.34, size=15, color=WHITE,
                 bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        circ = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(x + 0.11), Inches(3.54),
                                  Inches(0.4), Inches(0.4))
        circ.fill.solid(); circ.fill.fore_color.rgb = BLUE; circ.line.fill.background()
        # Re-add number above the circle after it is created.
        add_text(s, str(i + 1), x + 0.11, 3.55, 0.4, 0.35, size=14, color=WHITE,
                 bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, stage, x + 0.56, 3.58, 1.32, 0.34, size=19, bold=True,
                 valign=MSO_ANCHOR.MIDDLE)
        if i < len(stages) - 1:
            conn = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x + 2.06),
                                          Inches(3.96), Inches(x + 2.45), Inches(3.96))
            conn.line.color.rgb = BLUE; conn.line.width = Pt(2)
    add_text(s, "Data preparation → statistics → static charts + dashboard → model → evaluation",
             1.1, 5.22, 11.1, 0.45, size=18, color=MUTED, align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[1])

    # 3 — Three decisions
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Three early decisions made the comparison defensible", 3)
    cards = [
        ("01", "One store, one measure", "Apple dropped", "Ratings measure reviews, not downloads.\nGoogle install tiers stay comparable."),
        ("02", "Recorded behavior", "Monetization, not ad spend", "Paid • ads • in-app purchases\nFive observed models; no invented proxy."),
        ("03", "Respect the scale", "Install tiers as ranks", "Public buckets are ordered data.\nChecked with Maximum Installs: same answer."),
    ]
    for i, (num, kicker, headline, body) in enumerate(cards):
        x = 0.62 + i * 4.23
        add_card(s, x, 1.42, 3.82, 4.72, fill=WHITE, line=LIGHT)
        add_label(s, num, x + 0.28, 1.72, 0.62)
        add_text(s, kicker.upper(), x + 1.02, 1.76, 2.48, 0.32, size=12,
                 color=MUTED, bold=True)
        add_text(s, headline, x + 0.3, 2.38, 3.2, 0.9, size=23, bold=True,
                 valign=MSO_ANCHOR.MIDDLE)
        add_text(s, body, x + 0.3, 3.55, 3.2, 1.45, size=18, color=MUTED)
        if i == 2:
            add_text(s, "✓  robustness check", x + 0.3, 5.42, 2.8, 0.34,
                     size=15, color=GREEN, bold=True)
    add_notes(s, NOTES[2])

    # 4 — Prep
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Cleaning preserved the small apps others might erase", 4)
    stats = [
        ("2,312,944", "raw apps"), ("24", "raw columns"),
        ("135", "broken rows removed"), ("1,082,523", "never-rated apps kept"),
    ]
    for i, (big, label) in enumerate(stats):
        x = 0.72 + (i % 2) * 3.22
        y = 1.48 + (i // 2) * 2.12
        add_card(s, x, y, 2.86, 1.72, fill=WHITE, line=LIGHT)
        add_text(s, big, x + 0.18, y + 0.28, 2.5, 0.55, size=27, bold=True,
                 color=BLUE, align=PP_ALIGN.CENTER)
        add_text(s, label, x + 0.18, y + 0.95, 2.5, 0.4, size=16, color=MUTED,
                 align=PP_ALIGN.CENTER)
    add_card(s, 7.52, 1.48, 5.06, 3.84, fill=PALE_BLUE, line=PALE_BLUE)
    add_text(s, "Why keep unrated apps?", 7.9, 1.9, 4.3, 0.48, size=24, bold=True)
    add_text(s, "Dropping them would remove mostly small apps and make the store look more successful than it is.",
             7.9, 2.62, 4.18, 1.25, size=19, color=INK, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "Data minimization: developer emails and names removed.",
             7.9, 4.32, 4.15, 0.68, size=16, color=MUTED)
    add_text(s, "2,312,809 clean apps", 0.82, 6.15, 11.7, 0.42, size=20,
             bold=True, align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[3])

    # 5 — Distribution
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Demand is so skewed that averages mislead", 5)
    add_picture_contain(s, FIGURES / "01_install_distribution.png", 0.62, 1.12, 12.1, 5.72)
    add_notes(s, NOTES[4])

    # 6 — Main finding
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Ads + in-app purchases—not price—mark the big gap", 6, size=32)
    add_picture_contain(s, FIGURES / "02_reach_100k_by_monetization.png", 0.52, 1.12, 8.72, 4.08)
    add_card(s, 9.42, 1.28, 3.36, 3.72, fill=WHITE, line=LIGHT)
    add_text(s, "EFFECT SIZE", 9.72, 1.58, 2.75, 0.3, size=12, color=MUTED, bold=True)
    add_text(s, "r = 0.04", 9.72, 2.00, 2.75, 0.56, size=27, color=MUTED, bold=True)
    add_text(s, "paid vs plain free\nnegligible", 9.72, 2.5, 2.75, 0.72, size=17, color=MUTED)
    add_text(s, "r = 0.61", 9.72, 3.40, 2.75, 0.56, size=27, color=BLUE, bold=True)
    add_text(s, "paid vs Free + Ads + IAP\nlarge", 9.72, 3.91, 2.75, 0.72, size=17, color=INK)
    add_card(s, 1.05, 5.45, 11.25, 0.85, fill=PALE_BLUE, line=PALE_BLUE)
    add_text(s, "Every p < 0.001 — with 2.3M apps, read effect sizes, not significance.",
             1.28, 5.66, 10.78, 0.4, size=19, color=INK, bold=True,
             align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[5])

    # 7 — Category
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Category is weaker—and free ranks higher in 41 of 45", 7, size=32)
    add_picture_contain(s, FIGURES / "06_free_vs_paid_within_category.png", 0.55, 1.1, 5.2, 5.96)
    add_card(s, 6.12, 1.35, 6.48, 1.25, fill=WHITE, line=LIGHT)
    add_text(s, "V = 0.13", 6.43, 1.62, 2.15, 0.48, size=28, color=MUTED, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "CATEGORY", 6.43, 2.12, 2.15, 0.25, size=11, color=MUTED, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "<", 8.72, 1.60, 0.42, 0.55, size=25, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "V = 0.18", 9.34, 1.62, 2.3, 0.48, size=28, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "MONETIZATION", 9.34, 2.12, 2.3, 0.25, size=11, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "41 / 45", 6.42, 3.18, 2.45, 0.72, size=38, color=BLUE, bold=True)
    add_text(s, "categories: free apps rank higher", 8.86, 3.18, 3.2, 0.72,
             size=18, color=INK)
    add_rich_lines(s, [
        [("Highest reach: ", True, INK), ("Simulation 35%", False, MUTED)],
        [("Lowest reach: ", True, INK), ("Events 1%", False, MUTED)],
        [("Exceptions include ", True, INK), ("Action and Strategy", False, MUTED)],
    ], 6.42, 4.28, 5.7, 1.65, size=18, gap=12, bullet=True)
    add_text(s, "Associated with demand—not evidence of cause.", 6.42, 6.22, 5.8, 0.35,
             size=16, color=MUTED)
    add_notes(s, NOTES[6])

    # 8 — Demo
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Use the dashboard to stress-test the finding", 8)
    add_text(s, "LIVE\nDEMO", 0.72, 1.42, 4.0, 2.02, size=42, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "dashboard/\ngoogle_play_demand_dashboard.html", 0.72, 3.72, 4.0, 0.78,
             size=14, color=MUTED, align=PP_ALIGN.CENTER)
    steps = [
        ("1", "Raise threshold", "Choose 1M+ installs"),
        ("2", "Keep high ratings", "Filter to 4.5–5.0 stars"),
        ("3", "Cross-filter", "Reset, then click Education"),
        ("4", "Read sample size", "Hover for exact share + n"),
    ]
    for i, (num, head, detail) in enumerate(steps):
        y = 1.28 + i * 1.3
        circ = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(5.18), Inches(y),
                                  Inches(0.62), Inches(0.62))
        circ.fill.solid(); circ.fill.fore_color.rgb = BLUE; circ.line.fill.background()
        add_text(s, num, 5.18, y + 0.02, 0.62, 0.52, size=18, color=WHITE, bold=True,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, head, 6.08, y - 0.02, 2.6, 0.36, size=20, bold=True)
        add_text(s, detail, 8.78, y - 0.02, 3.7, 0.42, size=18, color=MUTED)
        if i < 3:
            line = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(5.49),
                                          Inches(y + 0.68), Inches(5.49), Inches(y + 1.17))
            line.line.color.rgb = LIGHT; line.line.width = Pt(2)
    add_text(s, "Filters: category • monetization • star rating • high-demand threshold",
             4.95, 6.48, 7.65, 0.34, size=15, color=MUTED, align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[7])

    # 9 — Prediction
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Prediction beats chance; accuracy misleads", 9, size=32)
    add_text(s, "Can pre-launch choices predict 100K+ installs?", 0.78, 1.22, 11.8, 0.45,
             size=21, color=MUTED, align=PP_ALIGN.CENTER)
    add_card(s, 0.82, 2.0, 3.32, 2.35, fill=WHITE, line=LIGHT)
    add_text(s, "0.50", 1.18, 2.38, 2.6, 0.68, size=39, color=MUTED, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "ROC AUC baseline", 1.18, 3.22, 2.6, 0.38, size=17, color=MUTED,
             align=PP_ALIGN.CENTER)
    add_card(s, 5.0, 1.72, 3.32, 2.92, fill=PALE_BLUE, line=BLUE)
    add_text(s, "0.749", 5.34, 2.21, 2.65, 0.78, size=44, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "model ROC AUC", 5.34, 3.24, 2.65, 0.4, size=18, color=INK,
             bold=True, align=PP_ALIGN.CENTER)
    add_card(s, 9.18, 2.0, 3.32, 2.35, fill=WHITE, line=LIGHT)
    add_text(s, "92%", 9.52, 2.38, 2.65, 0.68, size=39, color=ORANGE, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "accuracy trap", 9.52, 3.22, 2.65, 0.38, size=17, color=MUTED,
             align=PP_ALIGN.CENTER)
    add_text(s, "Always predicting “not 100K+” looks accurate because only 8% succeed.",
             1.0, 5.2, 11.3, 0.55, size=19, color=INK, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(s, "Inputs available before launch: category • monetization • price",
             1.0, 5.92, 11.3, 0.46, size=17, color=MUTED, align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[8])

    # 10 — Limits + recommendation + learning
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Useful conclusions require clear limits", 10, size=32)
    limit_items = [
        ("SURVIVORSHIP", "Removed apps are missing"),
        ("SNAPSHOT", "June 2021 • one storefront"),
        ("BUCKETS", "1M+ hides exact scale"),
        ("CORRELATION", "No causal claim"),
    ]
    for i, (head, body) in enumerate(limit_items):
        x = 0.67 + i * 3.14
        add_card(s, x, 1.25, 2.82, 1.08, fill=WHITE, line=LIGHT)
        add_text(s, head, x + 0.14, 1.45, 2.54, 0.25, size=11, color=BLUE, bold=True,
                 align=PP_ALIGN.CENTER)
        add_text(s, body, x + 0.14, 1.72, 2.54, 0.52, size=15, color=INK,
                 align=PP_ALIGN.CENTER)
    add_card(s, 0.68, 2.7, 5.92, 2.23, fill=PALE_BLUE, line=PALE_BLUE)
    add_label(s, "RECOMMENDATION • FINDING", 0.98, 2.98, 3.3)
    add_text(s, "Demand concentrates in free apps that combine ads + in-app purchases; paid and plain free are small-audience niches.",
             0.98, 3.48, 5.28, 1.1, size=19, bold=True)
    add_card(s, 6.74, 2.7, 5.92, 2.23, fill=WHITE, line=LIGHT)
    add_label(s, "RECOMMENDATION • METHOD", 7.04, 2.98, 3.3)
    add_text(s, "Treat installs as ranks • report effect sizes • never compare installs with ratings across stores.",
             7.04, 3.48, 5.28, 1.1, size=19, bold=True)
    add_text(s, "What I learned", 0.82, 5.38, 2.1, 0.35, size=16, color=BLUE, bold=True)
    add_text(s, "The most important decisions happened before the analysis. With big data, ask “how big?”—not only “is it significant?”",
             2.83, 5.28, 9.45, 0.9, size=20, color=INK, bold=True,
             valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "Thank you", 0.82, 6.48, 11.5, 0.34, size=16, color=MUTED,
             align=PP_ALIGN.CENTER)
    add_notes(s, NOTES[9])

    prs.save(OUT)
    return OUT


def estimate_text_overflow(shape):
    """Conservative text-fit estimate; returns (risk, detail)."""
    if not shape.has_text_frame or not shape.text.strip():
        return False, ""
    tf = shape.text_frame
    width_in = shape.width / 914400
    height_in = shape.height / 914400
    usable_w = max(0.1, width_in - (tf.margin_left + tf.margin_right) / 914400)
    usable_h = max(0.1, height_in - (tf.margin_top + tf.margin_bottom) / 914400)
    total_h = 0.0
    for p in tf.paragraphs:
        txt = p.text or " "
        sizes = [r.font.size.pt for r in p.runs if r.font.size]
        pt = max(sizes) if sizes else 18
        # Average glyph width is roughly 0.50 em for Aptos; allow 8% slack.
        chars_per_line = max(1, usable_w * 72 / (pt * 0.50))
        lines = max(1, math.ceil(len(txt) / chars_per_line))
        total_h += lines * pt * 1.18 / 72
        total_h += (p.space_after.pt if p.space_after else 0) / 72
    # This is an "obvious overflow" screen, not a layout-engine replacement.
    # PowerPoint's font metrics and internal leading are a little tighter than
    # this estimate, so reserve a modest tolerance before flagging a box.
    return total_h > usable_h * 1.20, f"need≈{total_h:.2f}in have={usable_h:.2f}in"


def validate(path):
    prs = Presentation(path)
    assert prs.slide_width == SLIDE_W and prs.slide_height == SLIDE_H
    total_pics = 0
    for idx, slide in enumerate(prs.slides, 1):
        pic_count = 0
        risks = []
        for shape in slide.shapes:
            if shape.left < 0 or shape.top < 0 or shape.left + shape.width > prs.slide_width or shape.top + shape.height > prs.slide_height:
                raise AssertionError(f"Slide {idx}: shape outside slide bounds")
            if shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                pic_count += 1
                total_pics += 1
            risk, detail = estimate_text_overflow(shape)
            if risk:
                risks.append(detail)
        notes = slide.notes_slide.notes_text_frame.text.strip()
        if not notes:
            raise AssertionError(f"Slide {idx}: missing speaker notes")
        title = next((sh.text.strip().replace("\n", " ") for sh in slide.shapes
                      if sh.has_text_frame and sh.text.strip()), "(untitled)")
        print(f"Slide {idx:02d}: {title[:62]} | pictures={pic_count} | notes=yes | text-fit={'OK' if not risks else 'CHECK'}")
        if risks:
            raise AssertionError(f"Slide {idx}: possible text overflow: {risks}")
    print(f"Validated {len(prs.slides)} slides, {total_pics} pictures; all shapes are within 13.333 × 7.5 in bounds.")


if __name__ == "__main__":
    output = build_deck()
    validate(output)
    print(f"Wrote {output}")
