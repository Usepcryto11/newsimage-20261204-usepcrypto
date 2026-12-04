#!/usr/bin/env python3
"""Draw the news-image-20261204 front page: one 1024x1024 PNG summing up
Friday 4 December 2026's world news. Pure PIL, system fonts only, no
network, fully deterministic. Run: python3 draw.py [out.png]

Layout: newspaper front page — masthead with the day's date, one big lead
story, a two-column grid of six stories, a full-width eighth story, and a
navy "Also Today" footer strip with the secondary items.
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 236)
INK = (18, 18, 18)
RED = (178, 34, 34)
NAVY = (31, 42, 68)
GREY = (90, 86, 78)
FAINT = (200, 192, 178)

DEJAVU = "/usr/share/fonts/truetype/dejavu"
SERIF_B = f"{DEJAVU}/DejaVuSerif-Bold.ttf"
SERIF = f"{DEJAVU}/DejaVuSerif.ttf"
SANS = f"{DEJAVU}/DejaVuSans.ttf"
SANS_B = f"{DEJAVU}/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_lines(draw, text, fnt, width):
    """Greedy word wrap; every returned line fits inside width."""
    out, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else f"{cur} {word}"
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(draw, x, y, text, fnt, fill, width, leading):
    """Draw wrapped paragraph; return the y below its last line."""
    for line in wrap_lines(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def globe(draw, cx, cy, r, flip):
    """Small line-drawn globe motif for the masthead."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=3)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=2)
    draw.line([cx, cy - r, cx, cy + r], fill=NAVY, width=2)
    draw.ellipse([cx - 12, cy - r, cx + 12, cy + r], outline=NAVY, width=2)
    span = (20, 160) if flip else (200, 340)
    draw.arc([cx - r, cy - r, cx + r, cy + r], span[0], span[1],
             fill=NAVY, width=2)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Double frame around the whole page.
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=4)
    d.rectangle([20, 20, W - 21, H - 21], outline=INK, width=1)

    # ---------- Masthead ----------
    mast = load(SERIF_B, 62)
    title = "THE WORLD TODAY"
    d.text(((W - d.textlength(title, font=mast)) / 2, 34), title,
           font=mast, fill=INK)
    globe(d, 78, 66, 26, flip=False)
    globe(d, W - 78, 66, 26, flip=True)

    d.line([40, 112, W - 40, 112], fill=INK, width=2)
    date_f = load(SANS_B, 23)
    date = "FRIDAY, 4 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=date_f)) / 2, 120), date,
           font=date_f, fill=RED)
    tag_f = load(SANS, 13)
    tag = "THE DAY'S WORLD NEWS  \u2022  ONE PAGE  \u2022  ALL THE STORIES THAT MATTERED"
    d.text(((W - d.textlength(tag, font=tag_f)) / 2, 150), tag,
           font=tag_f, fill=GREY)
    d.line([40, 176, W - 40, 176], fill=INK, width=3)
    d.line([40, 181, W - 40, 181], fill=INK, width=1)

    kick_f = load(SANS_B, 14)
    head_f = load(SERIF_B, 29)
    body_f = load(SANS, 16)

    # ---------- Lead story: Kim heads home ----------
    y = 196
    d.text((40, y), "CHINA  \u2022  DIPLOMACY", font=kick_f, fill=RED)
    y += 22
    y = para(d, 40, y,
             "Kim Jong Un heads home after his first state visit to "
             "China in 15 years",
             head_f, INK, W - 80, 35)
    y += 4
    y = para(d, 40, y,
             "After a three-day trip to Beijing and Tianjin, the North "
             "Korean leader says ties advanced to \u201ca new higher "
             "stage\u201d. He toured Tianjin Port, a smart dairy factory "
             "and the Ancient Culture Street, and took a night cruise on "
             "the Haihe River.",
             body_f, INK, W - 80, 21)
    d.line([40, y + 8, W - 40, y + 8], fill=INK, width=2)

    # ---------- Two-column grid: stories 2-7 ----------
    stories = [
        ("UNITED STATES  \u2022  TECHNOLOGY",
         "Huang grilled in the Senate over AI chips and China",
         "Nvidia's Jensen Huang tells senators AI chips were likely "
         "smuggled into China, and faces questions over Alice Huang."),
        ("SYRIA  \u2022  SAUDI ARABIA",
         "Syria's navy chief killed at Saudi naval base",
         "Mohammed al-Saud and three officers die; officials blame a "
         "Houthi strike, the ministries call it a training accident."),
        ("INDIA",
         "India passes Delimitation Bills; parliament to grow to 850 seats",
         "Rajya Sabha passes both bills 177\u201365, adding a 33% "
         "women's quota to a bigger parliament."),
        ("SUDAN  \u2022  DIPLOMACY",
         "UAE quits the Sudan Quad",
         "The Emirates withdraws from the international group working "
         "on the Sudan conflict, citing differences over peace."),
        ("UNITED NATIONS  \u2022  HUNGER",
         "UN appeals for $2.8bn to fight hunger in the Horn of Africa",
         "Guterres warns famine signs are \u201cflashing red\u201d; Sudan, "
         "South Sudan and Somalia are the worst hot spots."),
        ("UNITED STATES  \u2022  NOBEL PRIZE",
         "Trump: Nobel Prize is \u201cpolitically controlled\u201d",
         "Trump cheers the ouster of the Nobel Peace Prize committee "
         "chief; Norway's ruling party moves to axe him."),
    ]
    col_w = 452
    xs = [40, 532]
    grid_top = y + 22
    row_h = 112
    cell_head = load(SERIF_B, 19)
    cell_body = load(SANS, 14)
    for i, (kick, head, summ) in enumerate(stories):
        col, row = i % 2, i // 2
        x = xs[col]
        yy = grid_top + row * row_h
        d.text((x, yy), kick, font=kick_f, fill=RED)
        yy += 20
        yy = para(d, x, yy, head, cell_head, INK, col_w, 23)
        yy += 2
        para(d, x, yy, summ, cell_body, INK, col_w, 18)
        if col == 0:
            d.line([506, grid_top - 2, 506, grid_top + 3 * row_h - 14],
                   fill=FAINT, width=1)
        if row < 2:
            d.line([x, grid_top + (row + 1) * row_h - 12, x + col_w,
                    grid_top + (row + 1) * row_h - 12],
                   fill=FAINT, width=1)

    band_top = grid_top + 3 * row_h + 2
    d.line([40, band_top, W - 40, band_top], fill=INK, width=2)

    # ---------- Story 8: Carney drops the 2030 target (full width) ----------
    y = band_top + 10
    d.rectangle([40, y, 48, y + 62], fill=RED)
    d.text((60, y), "CANADA  \u2022  CLIMATE", font=kick_f, fill=RED)
    y += 20
    y = para(d, 60, y,
             "Carney drops Canada's 2030 climate target as major-projects "
             "bill advances",
             load(SERIF_B, 21), INK, W - 100, 25)
    y += 2
    para(d, 60, y,
         "Canada's prime minister abandons the 2030 emissions goal as his "
         "bill to fast-track major projects moves forward.",
         load(SANS, 14), INK, W - 100, 18)

    # ---------- Footer strip: Also Today ----------
    foot_top = 800
    d.rectangle([28, foot_top, W - 28, H - 28], fill=NAVY)
    d.text((48, foot_top + 12), "ALSO TODAY", font=load(SANS_B, 15),
           fill=PAPER)
    d.line([48, foot_top + 36, W - 48, foot_top + 36],
           fill=(120, 130, 155), width=1)
    items = [
        "Turkey: magnitude 5.5 earthquake strikes \u00c7orum province.",
        "Nepal: death toll from the August floods jumps to 5,366.",
        "Gukesh draws game 7 of the World Chess Championship in Geneva.",
        "Strongest El Ni\u00f1o ever recorded set to peak in Dec\u2013Jan, says UN.",
        "AI proof of the Riemann Hypothesis raises $1M Clay prize questions.",
        "New Covid variant PJ.2.1 \u201cPerijove\u201d spreads across the US.",
        "Russia expands its Rassvet satellite network, its Starlink rival.",
        "Russian strikes hit Kyiv's opera house; at least ten civilians killed.",
        "Haaland milestone as Man City win; Arsenal's lead cut.",
    ]
    item_f = load(SANS, 13)
    col_x = [48, 532]
    yy = foot_top + 46
    for i, item in enumerate(items):
        x = col_x[i % 2]
        row = i // 2
        d.text((x, yy + row * 26), "\u2022  " + item, font=item_f,
               fill=(232, 230, 222))

    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
