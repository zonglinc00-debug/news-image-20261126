#!/usr/bin/env python3
"""Build entry.png: a newspaper front page summing up the world news of
Thursday 26 November 2026. Deterministic: no network, no randomness, fixed
fonts and layout. Rebuild with: python3 build_image.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 253, 246)
INK = (20, 20, 20)
RED = (139, 0, 0)
GREY = (96, 96, 96)
MARGIN = 26
COL_W = 472


def load_font(names, size):
    for name in names:
        for base in ("/usr/share/fonts/truetype/noto",
                     "/usr/share/fonts/truetype/dejavu"):
            path = os.path.join(base, name)
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_TITLE = lambda s: load_font(["NotoSerifDisplay-Black.ttf", "DejaVuSerif-Bold.ttf"], s)
F_HEAD = lambda s: load_font(["NotoSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"], s)
F_SERIF = lambda s: load_font(["NotoSerif-Regular.ttf", "DejaVuSerif.ttf"], s)
F_SANS = lambda s: load_font(["NotoSans-Regular.ttf", "DejaVuSans.ttf"], s)
F_SANSB = lambda s: load_font(["NotoSans-Bold.ttf", "DejaVuSans-Bold.ttf"], s)


def wrap(draw, text, font, width):
    """Greedy word wrap, returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, width, lh, fill=INK, max_lines=None):
    lines = wrap(draw, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def draw_flow(draw, x, y, width, parts, lh):
    """Draw [(text, font), ...] as one flowing paragraph; returns new y.
    parts[0] is the bold lead-in, the rest regular text."""
    words = []
    for text, font in parts:
        for w in text.split():
            words.append((w, font))
    cx, cy = x, y
    space_w = {}
    for _, f in parts:
        space_w[id(f)] = draw.textlength(" ", font=f)
    for word, font in words:
        ww = draw.textlength(word, font=font)
        if cx > x and cx + ww > x + width:
            cx, cy = x, cy + lh
        draw.text((cx, cy), word, font=font, fill=INK)
        cx += ww + space_w[id(font)]
    return cy + lh


def rule(draw, x, y, w, h=1):
    draw.rectangle([x, y, x + w, y + h], fill=INK)


# ---------------------------------------------------------------- content
LEAD1_KICKER = "TRADE WAR"
LEAD1_HEAD = "Washington proposes new tariffs on 14 trading partners"
LEAD1_SUM = ("The US Trade Representative proposes duties of up to 20\u201340% on goods "
             "from China, the EU, Japan, South Korea, India and nine others, citing "
             "excess factory capacity after a Section 301 probe. Partners push back; "
             "India faces up to 25%, or 17% under a deal.")

LEAD2_KICKER = "THANKSGIVING"
LEAD2_HEAD = "Storm postpones Macy\u2019s parade; FedEx jet off runway"
LEAD2_SUM = ("New York puts its centenary Thanksgiving parade off to Saturday as a huge "
             "storm bears down. A FedEx cargo plane overshoots the runway at Miami "
             "airport on a peak travel day.")

LEAD3_KICKER = "EUROPE"
LEAD3_HEAD = "EU leaders meet over \u20ac1.7tn budget and \u20ac45bn for Ukraine"
LEAD3_SUM = ("A special European Council opens two days of talks on the 2028\u201334 "
             "financial framework and fresh Ukraine aid, on top of the \u20ac90bn "
             "support loan for 2026\u201327.")

REGIONS = [
    ("NORTH AMERICA", [
        ("Birthright order blocked \u2014 ", "A federal court blocks President Trump\u2019s new executive order on birthright citizenship."),
        ("Iowa blast \u2014 ", "The US Army detonates toxic explosives in Iowa and calls it a success; Trump rebukes the state\u2019s new governor-elect."),
        ("Nvidia halt \u2014 ", "Nvidia halts server shipments to four Southeast Asian countries, a report says."),
    ]),
    ("EUROPE", [
        ("Migration falls \u2014 ", "UK net migration drops to 77,000, the lowest since 1997 apart from the Covid years."),
        ("Depardieu trial \u2014 ", "French actor G\u00e9rard Depardieu to stand trial for rape after losing an appeal."),
        ("20-year sentence \u2014 ", "A Russian court jails a Colombian fighter for 20 years over his Ukraine war role."),
    ]),
    ("MIDDLE EAST", [
        ("Saudi under fire \u2014 ", "Houthi missile and drone attacks target the Saudi ports of Jeddah and Jazan and the Ras Tanura refinery."),
        ("Gaza strike \u2014 ", "An Israeli strike kills a Hamas security official and his family in Gaza."),
        ("Netanyahu trial \u2014 ", "Judges suggest prosecutors drop the only bribery charge in the prime minister\u2019s corruption trial."),
    ]),
    ("ASIA-PACIFIC", [
        ("Nuclear \u2018irreversible\u2019 \u2014 ", "Kim Jong Un inspects nuclear facilities and calls North Korea\u2019s expansion irreversible."),
        ("Korea hikes rates \u2014 ", "The Bank of Korea lifts its rate to 3.25% as AI-driven chip exports boom."),
        ("Mine flooding \u2014 ", "A flooded gold mine in West Java leaves 16 dead and 10 missing."),
    ]),
    ("AFRICA", [
        ("Cairo inferno \u2014 ", "A fuel-tanker fire on the Ring Road kills 31 and injures 21 in Greater Cairo."),
        ("Ebola surge \u2014 ", "Confirmed Ebola cases in DR Congo pass 12,000, the second-largest outbreak on record."),
        ("Sudan\u2019s return \u2014 ", "Families returning to Khartoum find their homes uninhabitable after years of fighting."),
    ]),
    ("MARKETS & TECH", [
        ("Seoul in tears \u2014 ", "A South Korean anchor breaks down live on air as the stock market crashes."),
        ("Huang in therapy \u2014 ", "Nvidia\u2019s Jensen Huang says he is in therapy as the comeback rally fades."),
        ("Shares for children \u2014 ", "Elon Musk promises two SpaceX shares for every child in America."),
    ]),
]

TIMELINE = [
    ("00:00", "Macy\u2019s Thanksgiving Day Parade postponed to Saturday"),
    ("01:56", "Jolie and Pitt settle their French winery fight"),
    ("03:07", "US Army detonates toxic explosives in Iowa"),
    ("05:07", "Cairo Ring Road inferno kills 31"),
    ("06:09", "FedEx cargo plane leaves the runway at Miami"),
    ("08:13", "China\u2013Mongolia\u2013Russia rail service restarts after six years"),
]

SOURCES = ("Sources: Reuters \u00b7 Associated Press \u00b7 Euronews \u00b7 Al Jazeera \u00b7 SCMP \u00b7 NDTV \u00b7 Open Chronicle  "
           "\u2014  All stories reported on Thursday 26 November 2026. Times UTC, converted from source local times.")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    full = W - 2 * MARGIN

    # Masthead
    title = "THE WORLD IN ONE DAY"
    tf = F_TITLE(58)
    d.text(((W - d.textlength(title, font=tf)) / 2, 20), title, font=tf, fill=INK)
    df = F_SANSB(15)
    dateline = "THURSDAY, 26 NOVEMBER 2026   \u00b7   27 STORIES   \u00b7   6 REGIONS   \u00b7   ALL TIMES UTC"
    d.text(((W - d.textlength(dateline, font=df)) / 2, 94), dateline, font=df, fill=INK)
    rule(d, MARGIN, 122, full, 3)
    rule(d, MARGIN, 127, full, 1)

    # Lead 1: tariffs
    y = 140
    d.text((MARGIN, y), LEAD1_KICKER, font=F_SANSB(13), fill=RED)
    y += 20
    y = draw_wrapped(d, MARGIN, y, LEAD1_HEAD, F_HEAD(35), full, 42, max_lines=2)
    y += 4
    y = draw_wrapped(d, MARGIN, y, LEAD1_SUM, F_SERIF(15), full, 20, max_lines=3)
    rule(d, MARGIN, 312, full, 1)

    # Leads 2 and 3, two columns
    y0 = 324
    for i, (kick, head, summ) in enumerate(
            [(LEAD2_KICKER, LEAD2_HEAD, LEAD2_SUM),
             (LEAD3_KICKER, LEAD3_HEAD, LEAD3_SUM)]):
        x = MARGIN + i * (COL_W + 28)
        d.text((x, y0), kick, font=F_SANSB(12), fill=RED)
        y = draw_wrapped(d, x, y0 + 18, head, F_HEAD(23), COL_W, 28, max_lines=2)
        draw_wrapped(d, x, y + 4, summ, F_SERIF(14), COL_W, 18, max_lines=3)
    rule(d, MARGIN, 464, full, 1)

    # Region grid: 3 rows x 2 columns
    row_y = [476, 604, 732]
    for idx, (name, items) in enumerate(REGIONS):
        col = idx % 2
        row = idx // 2
        x = MARGIN + col * (COL_W + 28)
        y = row_y[row]
        d.text((x, y), name, font=F_SANSB(14), fill=INK)
        rule(d, x, y + 20, COL_W, 1)
        y += 28
        for lead, text in items:
            y = draw_flow(d, x, y, COL_W,
                          [(lead, F_SANSB(13)), (text, F_SANS(13))], 15)
            y += 2
    rule(d, MARGIN, 868, full, 1)

    # UTC timeline
    y = 878
    d.text((MARGIN, y), "THE DAY IN UTC", font=F_SANSB(14), fill=INK)
    y += 26
    for i, (t, text) in enumerate(TIMELINE):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (COL_W + 28)
        yy = y + row * 22
        d.text((x, yy), t, font=F_SANSB(13), fill=RED)
        d.text((x + 52, yy), text, font=F_SANS(13), fill=INK)

    # Footer
    draw_wrapped(d, MARGIN, 970, SOURCES, F_SANS(11), full, 14,
                 fill=GREY, max_lines=2)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
