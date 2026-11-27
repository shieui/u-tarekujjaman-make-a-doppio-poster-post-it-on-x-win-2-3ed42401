#!/usr/bin/env python3
"""Render the Doppio poster (1024x1024) for the make.fun bounty.

Creative: "Your meeting ended. Your notes are already done."
A before/after poster: left, the messy reality of a meeting (Bangla + English
mixed mid-sentence, nobody sure who owns what); right, the tidy Doppio
summary card with speaker labels and action items. The hook is universal
meeting pain, and the Bangla-English code-switch is the distinctive,
relatable detail that makes people stop, like and repost.

The official Doppio logo is rendered unaltered from the exact SVG the
bounty brief gives (Outfit 700 from Google Fonts), on the light background
so its original #3B2C56 is kept as-is.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
CREAM = (251, 246, 238)
PLUM = (59, 44, 86)
CORAL = (240, 102, 74)
PEACH = (244, 164, 126)
WHITE = (255, 255, 255)
INK_SOFT = (90, 76, 110)
GREY = (140, 130, 150)

FONTS = os.path.expanduser("~/.local/share/fonts/")
BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

def render_logo():
    """Render the official Doppio logo exactly as the brief's SVG specifies,
    at 4x supersampling with PIL (same geometry, same Outfit 700, same
    colours): plum disc, coral disc, peach disc clipped to the plum disc,
    and 'Doppio' with its second 'p' in coral. Light background, so the
    original #3B2C56 is kept as-is."""
    S = 4  # supersample
    W0, H0 = 330 * S, 100 * S
    img = Image.new("RGBA", (W0, H0), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    plum = (59, 44, 86, 255)
    coral = (240, 102, 74, 255)
    peach = (244, 164, 126, 255)

    def circle(cx, cy, r, fill):
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                  fill=fill)

    circle(42, 46, 26, plum)
    circle(62, 58, 22, coral)
    # peach disc clipped to the plum disc, drawn on top (SVG order)
    layer = Image.new("RGBA", (W0, H0), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse([(62 - 22) * S, (58 - 22) * S, (62 + 22) * S, (58 + 22) * S],
               fill=peach)
    mask = Image.new("L", (W0, H0), 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([(42 - 26) * S, (46 - 26) * S, (42 + 26) * S, (46 + 26) * S],
               fill=255)
    from PIL import ImageChops
    la = ImageChops.multiply(layer.split()[3], mask)
    layer.putalpha(la)
    img = Image.alpha_composite(img, layer)
    # alpha_composite returns a NEW image: the old Draw object still points
    # at the discarded one, so re-create it or the wordmark below is lost
    d = ImageDraw.Draw(img)
    # text: Dop + p(coral) + io, Outfit 700, 50px, baseline y=68
    fnt = ImageFont.truetype(FONTS + "QGYyz_MVcBeNP4NjuGObqx1XmO1I4deyC4E.ttf",
                             50 * S)
    x = 100 * S
    for part, col in (("Dop", plum), ("p", coral), ("io", plum)):
        d.text((x, 68 * S), part, font=fnt, fill=col, anchor="ls")
        x += d.textlength(part, font=fnt)
    return img.resize((1320, 400), Image.LANCZOS)


# ---- official Doppio logo, rendered unaltered from the exact SVG ----
logo_path = os.path.join(HERE, "logo.png")
render_logo().save(logo_path)
print("logo saved", logo_path)


def font(weight, size):
    names = {400: "QGYyz_MVcBeNP4NjuGObqx1XmO1I4TC1C4E.ttf",
             600: "QGYyz_MVcBeNP4NjuGObqx1XmO1I4e6yC4E.ttf",
             700: "QGYyz_MVcBeNP4NjuGObqx1XmO1I4deyC4E.ttf",
             800: "QGYyz_MVcBeNP4NjuGObqx1XmO1I4bCyC4E.ttf",
             900: "QGYyz_MVcBeNP4NjuGObqx1XmO1I4ZmyC4E.ttf"}
    return ImageFont.truetype(FONTS + names[weight], size)


# ---- official Doppio logo, rendered unaltered from the exact SVG ----
logo_path = os.path.join(HERE, "logo.png")
render_logo().save(logo_path)
print("logo saved", logo_path)

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")

# ---- soft decorative blobs (subtle, corners) ----
d.ellipse([-140, -140, 180, 180], fill=PEACH + (60,))
d.ellipse([880, 900, 1180, 1180], fill=CORAL + (40,))
d.ellipse([900, -90, 1120, 130], fill=PEACH + (45,))

# ---- logo ----
logo = Image.open(logo_path)  # 1320x400, transparent
logo = logo.resize((352, 107), Image.LANCZOS)
img.paste(logo, (56, 46), logo)

# ---- top-right pill: free tier ----
pill_txt = "FREE · 2 HRS / MONTH · NO CARD"
pf = font(700, 24)
tw = d.textlength(pill_txt, font=pf)
px0, py0 = 1024 - 56 - int(tw) - 44, 62
d.rounded_rectangle([px0, py0, px0 + int(tw) + 44, py0 + 46], radius=23,
                    outline=CORAL, width=3)
d.text((px0 + 22, py0 + 9), pill_txt, font=pf, fill=CORAL)

# ---- headline ----
y = 208
d.text((56, y), "Your meeting ended.", font=font(900, 82), fill=PLUM)
d.text((56, y + 92), "Your notes are", font=font(900, 82), fill=PLUM)
d.text((56, y + 184), "already done.", font=font(900, 82), fill=CORAL)

sub = "Doppio listens, transcribes & summarises — in 60+ languages."
d.text((58, y + 292), sub, font=font(600, 30), fill=INK_SOFT)

# ---- before / after cards ----
cy, ch = 560, 268
# left card: the messy meeting
d.rounded_rectangle([56, cy, 456, cy + ch], radius=26, fill=WHITE,
                    outline=(232, 222, 208), width=2)
d.text((84, cy + 22), "BEFORE · THE MEETING", font=font(700, 22), fill=GREY)
bubbles = [
    ("আচ্ছা, so the deadline is Friday?", BENGALI, 22),
    ("wait — who takes this action?", None, 26),
    ("hmm, did we decide… or not?", None, 26),
]
def draw_mixed(draw, xy, text, bn_font, latin_font, fill):
    """Draw a Bangla+Latin mixed line: Bengali runs in the Bengali font
    (raqm shaping), Latin runs in Outfit. Returns the total width."""
    x, y = xy
    # split into runs by script
    runs, cur, cur_bn = [], "", None
    for ch in text:
        is_bn = "\u0980" <= ch <= "\u09ff"
        if cur_bn is None or is_bn == cur_bn:
            cur += ch
            cur_bn = is_bn
        else:
            runs.append((cur, cur_bn))
            cur, cur_bn = ch, is_bn
    if cur:
        runs.append((cur, cur_bn))
    total = 0
    for part, is_bn in runs:
        fnt = bn_font if is_bn else latin_font
        le = ImageFont.Layout.RAQM if is_bn else ImageFont.Layout.BASIC
        draw.text((x, y), part, font=fnt, fill=fill, layout_engine=le)
        w = raqm_width(part, fnt) if is_bn else draw.textlength(part, font=fnt)
        total += w
        x += w
    return total


def mixed_width(draw, text, bn_font, latin_font):
    total = 0
    runs, cur, cur_bn = [], "", None
    for ch in text:
        is_bn = "\u0980" <= ch <= "\u09ff"
        if cur_bn is None or is_bn == cur_bn:
            cur += ch
            cur_bn = is_bn
        else:
            runs.append((cur, cur_bn))
            cur, cur_bn = ch, is_bn
    if cur:
        runs.append((cur, cur_bn))
    for part, is_bn in runs:
        fnt = bn_font if is_bn else latin_font
        if is_bn:
            total += raqm_width(part, fnt)
        else:
            total += draw.textlength(part, font=fnt)
    return total


def raqm_width(txt, fnt):
    """Measure shaped (raqm) text width by rendering to a temp image."""
    tmp = Image.new("RGBA", (1200, 80), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tmp)
    dt.text((10, 10), txt, font=fnt, fill=(0, 0, 0, 255),
            layout_engine=ImageFont.Layout.RAQM)
    bb = tmp.getbbox()
    return (bb[2] - bb[0]) if bb else 0


by = cy + 62
for txt, fpath, size in bubbles:
    if fpath:
        bn_fnt = ImageFont.truetype(fpath, size)
        lat_fnt = font(600, size)
        twd = mixed_width(d, txt, bn_fnt, lat_fnt)
        d.rounded_rectangle([84, by, 84 + int(twd) + 28, by + 46], radius=23,
                            fill=(245, 238, 228))
        draw_mixed(d, (98, by + 8), txt, bn_fnt, lat_fnt, PLUM)
    else:
        fnt = font(600, size)
        twd = d.textlength(txt, font=fnt)
        d.rounded_rectangle([84, by, 84 + int(twd) + 28, by + 46], radius=23,
                            fill=(245, 238, 228))
        d.text((98, by + 8), txt, font=fnt, fill=PLUM)
    by += 58

# arrow between cards
ax, ay = 488, cy + ch // 2
d.ellipse([ax - 34, ay - 34, ax + 34, ay + 34], fill=CORAL)
d.line([ax - 16, ay, ax + 14, ay], fill=WHITE, width=6)
d.polygon([(ax + 14, ay - 11), (ax + 14, ay + 11), (ax + 26, ay)], fill=WHITE)

# right card: Doppio summary (dark plum)
d.rounded_rectangle([568, cy, 968, cy + ch], radius=26, fill=PLUM)
d.text((596, cy + 22), "AFTER · DOPPIO", font=font(700, 22), fill=PEACH)


def check_row(yy, text):
    d.ellipse([596, yy + 4, 622, yy + 30], fill=CORAL)
    d.line([601, yy + 17, 606, yy + 23, 617, yy + 10], fill=WHITE, width=3)
    d.text((636, yy), text, font=font(600, 26), fill=(235, 228, 245))


check_row(cy + 62, "Summary ready in seconds")
check_row(cy + 108, "Action items assigned")
check_row(cy + 154, "Ask Doppio — answers with")
d.text((636, cy + 200), "timestamps, speaker labels", font=font(600, 26),
       fill=(235, 228, 245))

# ---- bottom fact pills ----
pills = ["60+ languages", "No bot joins", "Audio never stored"]
pf2 = font(700, 27)
widths = [int(d.textlength(p, font=pf2)) + 66 for p in pills]
total = sum(widths) + 2 * 20
x = (W - total) // 2
py = 872
for p, wdt in zip(pills, widths):
    d.rounded_rectangle([x, py, x + wdt, py + 52], radius=26, fill=WHITE,
                        outline=PLUM, width=2)
    d.ellipse([x + 18, py + 19, x + 32, py + 33], fill=CORAL)
    d.text((x + 44, py + 10), p, font=pf2, fill=PLUM)
    x += wdt + 20

d.text((512, 950), "heydoppio.com", font=font(800, 30), fill=CORAL, anchor="mm")

out = os.path.join(HERE, "poster.png")
img.save(out, optimize=True)
print("saved", out)
