"""Build the final 8-minute presentation deck.

Run from the repository root:
    .venv/bin/python slides/build_slides.py
"""

from __future__ import annotations
import re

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


def _load_notes():
    """Speaker notes = the matching '## Slide N' section of SPEECH.md (single source of truth)."""
    text = (ROOT / 'SPEECH.md').read_text(encoding='utf-8')
    parts = re.split(r'^## Slide (\d+) · ', text, flags=re.M)
    notes = {}
    for i in range(1, len(parts), 2):
        body = parts[i + 1].split('\n---')[0].strip()
        notes[int(parts[i])] = body
    return [notes[k] for k in sorted(notes)]


NOTES = _load_notes()

# Notes follow the compressed ~8-minute script in SPEECH.md. The peer-test placeholders remain deliberately blank.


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
    # Keep the folio below content cards and chart footers. On the question-chain
    # slides, the old y=7.08 position sat inside the verdict card.
    add_text(slide, f"{number:02d}", 12.45, 7.24, 0.38, 0.19, size=9,
             color=MUTED, align=PP_ALIGN.RIGHT, margin=0.01)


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


def add_picture_contain(slide, path, x, y, w, h, *, alt_text=""):
    """Place an image inside a box without changing its aspect ratio."""
    with Image.open(path) as im:
        iw, ih = im.size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pic = slide.shapes.add_picture(str(path), Inches(px), Inches(py),
                                   width=Inches(pw), height=Inches(ph))
    if alt_text:
        pic._element.nvPicPr.cNvPr.set("descr", alt_text)
    return pic


def add_notes(slide, text):
    tf = slide.notes_slide.notes_text_frame
    tf.text = text


STEPS = ["Flood", "Most sank", "Factors", "Reviews?", "Business model", "Over time", "Popular mix", "Top 2%"]
VERDICT_COLORS = {"CONFIRMED": GREEN, "FIRST LOOK": BLUE,
                  "NOT SUPPORTED": RGBColor(213, 94, 0), "LINK, NOT CAUSE": ORANGE}


def add_tracker(slide, active):
    x = 0.6
    widths = [1.05, 1.25, 1.15, 1.2, 1.7, 1.35, 2.35, 1.1]
    for i, (step, w) in enumerate(zip(STEPS, widths)):
        on = i == active
        done = i < active
        shp = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.13),
                                     Inches(w), Inches(0.34))
        shp.fill.solid()
        shp.fill.fore_color.rgb = BLUE if on else (PALE_BLUE if done else WHITE)
        shp.line.color.rgb = BLUE if (on or done) else LIGHT
        add_text(slide, f"{i + 1}  {step}", x, 1.145, w, 0.3, size=11, bold=on,
                 color=WHITE if on else (BLUE if done else MUTED), align=PP_ALIGN.CENTER,
                 valign=MSO_ANCHOR.MIDDLE, margin=0.02)
        x += w + 0.08


def chain_slide(prs, blank, num, step, title, figure, question, assumption, shows, verdict, verdict_note,
                notes, *, title_size=28):
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, title, num, size=title_size)
    add_tracker(s, step)
    add_picture_contain(
        s, FIGURES / figure, 0.45, 1.62, 8.35, 5.5,
        alt_text=f"Chart for {title}. It answers: {question} Finding: {shows}",
    )
    x, w = 8.98, 3.82
    y = 1.62
    for label, body, h, fill in [("QUESTION", question, 1.02, PALE_BLUE), ("ASSUMPTION", assumption, 1.16, WHITE),
                                 ("WHAT THE GRAPH SHOWS", shows, 1.56, WHITE)]:
        add_card(s, x, y, w, h, fill=fill, line=LIGHT)
        add_text(s, label, x + 0.18, y + 0.08, w - 0.3, 0.26, size=10.5, color=BLUE if label == "QUESTION" else MUTED, bold=True)
        add_text(s, body, x + 0.18, y + 0.34, w - 0.32, h - 0.4, size=13.5, color=INK, bold=label == "QUESTION")
        y += h + 0.1
    vc = VERDICT_COLORS[verdict]
    add_card(s, x, y, w, 1.45, fill=WHITE, line=vc)
    tag = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(x + 0.18), Inches(y + 0.14),
                             Inches(2.1), Inches(0.34))
    tag.fill.solid(); tag.fill.fore_color.rgb = vc; tag.line.fill.background()
    add_text(s, "VERDICT: " + verdict, x + 0.18, y + 0.15, 2.1, 0.3, size=11, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0.02)
    add_text(s, verdict_note, x + 0.18, y + 0.55, w - 0.32, 0.85, size=13, color=INK)
    add_notes(s, notes)
    return s


def build_deck():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    prs.core_properties.title = "The App Gold Rush: Who Got Noticed on Google Play, 2010–2020"
    prs.core_properties.subject = "CS133 final presentation; observational analysis of a June 2021 Google Play snapshot"
    prs.core_properties.author = "Zeth Tang"
    blank = prs.slide_layouts[6]
    N = NOTES

    # 1 — Title
    s = prs.slides.add_slide(blank); set_background(s)
    bar = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, Inches(0.18), SLIDE_H)
    bar.fill.solid(); bar.fill.fore_color.rgb = BLUE; bar.line.fill.background()
    add_label(s, "JUNE 2021 SNAPSHOT • 2,312,809 APPS", 0.85, 1.0, 4.6)
    add_text(s, "The App Gold Rush", 0.8, 1.55, 8.9, 1.0, size=48, bold=True, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "Who got noticed on Google Play—and how the pattern changed", 0.85, 2.65, 11.5, 0.6, size=24, color=MUTED)
    add_text(s, "Zeth Tang", 0.85, 5.38, 3.0, 0.42, size=22, bold=True)
    add_text(s, "CS133 • Fall 2026", 0.85, 5.84, 4.0, 0.4, size=16, color=MUTED)
    heights = [0.35, 0.6, 1.0, 1.7, 2.9]
    for i, h in enumerate(heights):
        b = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(9.6 + i * 0.62), Inches(5.9 - h),
                               Inches(0.42), Inches(h))
        b.fill.solid(); b.fill.fore_color.rgb = BLUE if i >= 3 else LIGHT; b.line.fill.background()
    add_text(s, "new apps per year", 9.6, 6.0, 3.0, 0.3, size=12, color=MUTED)
    add_notes(s, N[0])

    # 2 — Goal and roadmap
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Goal: look back at 10 years of Google Play", 2, size=29)
    add_card(s, 0.6, 1.3, 5.9, 2.35, fill=PALE_BLUE, line=PALE_BLUE)
    add_text(s, "THE SITUATION", 0.85, 1.45, 5.4, 0.3, size=12, color=BLUE, bold=True)
    add_text(s, "2.3M apps in a June 2021 snapshot.\nMost were never noticed.", 0.85, 1.8, 5.4, 1.0, size=20, bold=True)
    add_text(s, "Release dates let us look back year by year", 0.85, 2.95, 5.4, 0.48, size=14, color=MUTED)
    add_card(s, 6.85, 1.3, 5.9, 2.35, fill=WHITE, line=BLUE)
    add_text(s, "MY QUESTION", 7.1, 1.45, 5.4, 0.3, size=12, color=BLUE, bold=True)
    add_text(s, "Who got noticed in the app flood?\nWhat did the winners have in common?", 7.1, 1.8, 5.4, 1.0, size=20, bold=True)
    add_text(s, "Outcome: reached 100K+ installs • Factors: business model, category, reviews", 7.1, 2.95, 5.4, 0.55, size=14, color=MUTED)
    add_text(s, "THE CHAIN OF QUESTIONS", 0.6, 3.95, 6.0, 0.3, size=12, color=MUTED, bold=True)
    qs = ["How crowded did it get?", "Did most apps get noticed?", "What is related to installs?",
          "Do star ratings explain it?", "Which business model won?", "How did that change?",
          "What did users install most?", "What does a winner look like?"]
    for i, q in enumerate(qs):
        col, row = i % 4, i // 4
        x, y = 0.6 + col * 3.07, 4.35 + row * 1.15
        add_card(s, x, y, 2.9, 0.95, fill=WHITE, line=LIGHT)
        add_text(s, str(i + 1), x + 0.15, y + 0.12, 0.4, 0.4, size=20, color=BLUE, bold=True)
        add_text(s, q, x + 0.6, y + 0.12, 2.2, 0.75, size=14.5, color=INK)
    add_text(s, "Each step: question → assumption → graph → verdict.   Solo project: I did every stage.", 0.6, 6.72, 12.0, 0.35, size=13, color=MUTED)
    add_notes(s, N[1])

    # 3 — Why this dataset
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Why this dataset: installs + release dates", 3)
    cols = [
        ("WHAT IT IS", ["2.3M Google Play apps, 24 columns", "Scraped June 2021 (one snapshot)", "Kaggle: gauthamp10 · DbCL-1.0", "Release dates 2010–2021, 48 categories"], BLUE),
        ("WHY I CHOSE IT", ["Install bucket for every app", "Business model: paid · ads · in-app purchases", "Release dates show each year", "Big enough to compare every category"], GREEN),
        ("WHAT IT CAN'T TELL US", ["Installs are ranges (“10,000+”)", "Removed apps are missing", "No usage or retention data", "No review text, only stars"], ORANGE),
    ]
    for i, (head, items, col) in enumerate(cols):
        x = 0.62 + i * 4.23
        add_card(s, x, 1.42, 3.82, 4.9, fill=WHITE, line=LIGHT)
        bar = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(x), Inches(1.42), Inches(3.82), Inches(0.09))
        bar.fill.solid(); bar.fill.fore_color.rgb = col; bar.line.fill.background()
        add_text(s, head, x + 0.3, 1.72, 3.3, 0.4, size=15, color=MUTED, bold=True)
        for j, item in enumerate(items):
            add_text(s, item, x + 0.3, 2.35 + j * 0.95, 3.3, 0.85, size=18, color=INK)
    add_text(s, "So “noticed” means downloads (reach), not whether people kept using the app.", 0.62, 6.55, 12.0, 0.4, size=15, color=BLUE, bold=True)
    add_notes(s, N[2])

    # 4 — Prep
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Cleaning kept the apps nobody noticed", 4)
    stats = [("2,312,944", "raw apps"), ("135", "broken rows removed"), ("1,082,523", "never-rated apps kept"),
             ("2,312,809", "clean apps")]
    for i, (v, lab) in enumerate(stats):
        x, y = 0.62 + (i % 2) * 3.05, 1.45 + (i // 2) * 1.85
        add_card(s, x, y, 2.8, 1.6)
        add_text(s, v, x + 0.25, y + 0.25, 2.4, 0.6, size=28, color=BLUE, bold=True)
        add_text(s, lab, x + 0.25, y + 0.95, 2.4, 0.45, size=15, color=MUTED)
    add_card(s, 6.95, 1.45, 5.75, 3.45, fill=PALE_BLUE, line=PALE_BLUE)
    add_rich_lines(s, [
        [("Why keep unrated apps? ", True, INK), ("Deleting them would remove mostly small apps and make the store look more successful than it is.", False, INK)],
        [("Install ranges as ranks. ", True, INK), ("“10,000+” is a range, so I compare order and shares, not averages.", False, INK)],
        [("Fair by age. ", True, INK), ("Older apps had more time, so trend charts compare apps released the same year.", False, INK)],
        [("Privacy. ", True, INK), ("Developer emails and names removed.", False, INK)],
    ], 7.2, 1.7, 5.3, 3.1, size=15, gap=9)
    add_text(s, "Tests used: Mann-Whitney, Kruskal-Wallis + Holm post-hoc, chi-square (Cramér's V), Spearman. With 2.3M apps every p < 0.001, so I report effect sizes.",
             0.62, 5.35, 12.0, 0.8, size=15, color=MUTED)
    add_notes(s, N[3])

    chain_slide(prs, blank, 5, 0, "Step 1 · The store flooded: 117× more new apps", "11_store_flood.png",
                "How crowded did Google Play get?",
                "If releases grew much faster than people's attention, getting noticed got harder.",
                "4,641 new apps in 2010 → 544,872 in 2020 (apps still listed in 2021).",
                "CONFIRMED", "A huge crowd. Early years are undercounted: removed apps are missing.", N[4])
    chain_slide(prs, blank, 6, 1, "Step 2 · Most apps sank without being noticed", "01_install_distribution.png",
                "Did most apps get noticed?",
                "In a flood, most apps should stay small.",
                "Median app: 500+ installs. 54% never reach 1,000. Only 2.1% reach 1M+.",
                "CONFIRMED", "Getting noticed is rare, so I study what the few winners share.", N[5])
    chain_slide(prs, blank, 7, 2, "Step 3 · What goes with more installs? A first look", "13_what_relates_to_installs.png",
                "Which recorded factors go with more installs?",
                "Score every column from 0 (no link) to 1 (perfect link).",
                "Number of ratings 0.70 and release year 0.12 lead. Among developer choices, business model is strongest (0.10), ahead of category (0.06).",
                "FIRST LOOK", "A quick ranking, not proof. Next: check reviews, then business model.", N[6])
    chain_slide(prs, blank, 8, 3, "Step 4 · Stars do not separate winners within review bands", "14_stars_within_review_bands.png",
                "Within similar rating counts, do higher stars go with more installs?",
                "If stars matter, higher-rated apps should reach 100K+ more often within each rating-count band.",
                "In every band, 4.5–5★ apps have the lowest 100K+ rate (for 101–1K ratings: 9.8% vs 23–29%).",
                "NOT SUPPORTED", "Stars do not separate winners here. Broad bands and small-app 5★ inflation limit the claim.", N[7], title_size=27)
    chain_slide(prs, blank, 9, 4, "Step 5 · The strongest business-model link: ads + IAP", "02_reach_100k_by_monetization.png",
                "Which business model reached 100K+ most often?",
                "How an app earns money is linked to how far it reaches.",
                "Paid 2.5% vs Free + Ads + IAP 32.1% (13×). Paid ≈ plain free (r = 0.04); the big gap is ads + IAP (r = 0.61). Separately, free outranks paid in 41/45 testable categories.",
                "LINK, NOT CAUSE", "Strong link. Recorded in 2021, so winners may have added ads later.", N[8], title_size=27)
    chain_slide(prs, blank, 10, 5, "Step 6 · Paid faded; ads + IAP grew among popular apps", "12_business_model_shift.png",
                "How did the business model change from 2010 to 2020?",
                "If the mix shifted toward earn-later models, paid share should fall while ads + IAP grows among popular apps.",
                "Paid: 17% → 1% of new apps. Free + Ads + IAP: only 5% of 2020 apps, but 30% of 2020's popular apps (up from 17%).",
                "CONFIRMED", "The observed mix shifted toward “free to download, earn later.”", N[9], title_size=27)
    chain_slide(prs, blank, 11, 6, "Step 7 · Popular apps moved toward games and fun", "16_what_users_installed_by_year.png",
                "Each year, which categories did the popular apps come from?",
                "Count each popular app once, so a few giant apps can't take over.",
                "Up: Simulation 0.6 → 5.5%, Entertainment 5.5 → 9.8%, Action, Adventure. Down: News 4.1 → 0.6%, Books, Maps. Forecast: slow continuation.",
                "CONFIRMED", "More popular apps were games and entertainment. This counts apps, not downloads.", N[10], title_size=27)
    chain_slide(prs, blank, 12, 7, "Step 8 · What the top 2% have in common", "15_portrait_of_a_winner.png",
                "What is more common among apps with 1M+ installs?",
                "If the earlier steps are right, top apps should more often be games with ads + in-app purchases.",
                "39% are Free + Ads + IAP (vs 5% of others); 41% are games (vs 16%). Bigger (26 vs 10 MB) and older (2016 vs 2019).",
                "CONFIRMED", "Shared traits, not proven reasons.", N[11], title_size=27)

    # 13 — Demo
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Demo: four checks that can challenge the story", 13)
    add_text(s, "LIVE\nDEMO", 0.72, 1.42, 4.0, 2.02, size=42, color=BLUE, bold=True,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "dashboard/\ngoogle_play_demand_dashboard.html", 0.72, 3.72, 4.0, 0.78,
             size=14, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(s, "If the browser fails, the four expected checks remain visible here.", 0.9, 4.72, 3.65, 0.62,
             size=13, color=MUTED, align=PP_ALIGN.CENTER)
    steps = [("1", "Raise the bar", "Switch 100K+ to 1M+: winners stay the same"),
             ("2", "Well-rated only", "Keep 4.5–5★: gap still 31.6% vs 3.7%"),
             ("3", "Click a category", "Every chart filters; hover shows sample size"),
             ("4", "Trends tab", "Pick a category: its share of popular apps by year")]
    for i, (num, head, detail) in enumerate(steps):
        y = 1.38 + i * 1.3
        circ = s.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, Inches(5.18), Inches(y), Inches(0.62), Inches(0.62))
        circ.fill.solid(); circ.fill.fore_color.rgb = BLUE; circ.line.fill.background()
        add_text(s, num, 5.18, y + 0.02, 0.62, 0.52, size=18, color=WHITE, bold=True,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_text(s, head, 6.05, y + 0.02, 2.4, 0.5, size=19, bold=True)
        add_text(s, detail, 8.5, y + 0.06, 4.3, 0.6, size=15, color=MUTED)
    add_notes(s, N[12])

    # 14 — Goal met
    s = prs.slides.add_slide(blank); set_background(s)
    add_title(s, "Goal met for what happened, not for why", 14)
    add_card(s, 0.6, 1.3, 6.0, 3.0, fill=PALE_BLUE, line=PALE_BLUE)
    add_text(s, "ANSWERED", 0.85, 1.45, 5.5, 0.3, size=12, color=GREEN, bold=True)
    add_rich_lines(s, [[("The store flooded; most apps sank.", False, INK)],
                       [("Paid faded; ads + in-app purchases is common among hits.", False, INK)],
                       [("Popular apps moved toward games and fun.", False, INK)],
                       [("Stars don't separate winners within review bands.", False, INK)]],
                   0.85, 1.85, 5.6, 2.35, size=19, gap=10, bullet=True, bullet_color=GREEN)
    add_card(s, 6.75, 1.3, 6.0, 3.0, fill=WHITE, line=LIGHT)
    add_text(s, "NOT ANSWERED (data doesn't have it)", 7.0, 1.45, 5.5, 0.3, size=12, color=RGBColor(213, 94, 0), bold=True)
    add_rich_lines(s, [[("Why users chose an app", False, INK)],
                       [("Whether they kept using it (retention)", False, INK)],
                       [("Whether ads cause installs, or the reverse", False, INK)],
                       [("Next: review text, retention, marketing data", False, MUTED)]],
                   7.0, 1.85, 5.6, 2.35, size=19, gap=10, bullet=True, bullet_color=RGBColor(213, 94, 0))
    add_card(s, 0.6, 4.5, 12.15, 1.15, fill=WHITE, line=BLUE)
    add_text(s, "RECOMMENDATION", 0.85, 4.6, 3.0, 0.3, size=12, color=BLUE, bold=True)
    add_text(s, "To study app success fairly: treat installs as ranks, compare apps of the same age, report effect sizes, and don't treat star ratings as proof of quality.",
             0.85, 4.92, 11.7, 0.7, size=15, color=INK)
    add_text(s, "What I learned", 0.6, 5.95, 2.2, 0.4, size=16, color=BLUE, bold=True)
    add_text(s, "Every question you ask the data changes the story, so check each assumption before you claim it.", 2.75, 5.92, 10.0, 0.7, size=17, bold=True)
    add_text(s, "Thank you", 0.6, 6.75, 3.0, 0.35, size=14, color=MUTED)
    add_notes(s, N[13])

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
