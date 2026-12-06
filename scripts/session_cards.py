#!/usr/bin/env python3
"""Generate varied session-open cards (1080x1350) for Tokyo, London, New York.

Usage: python3 scripts/session_cards.py [outdir]   -> sessions/<city>_<01..12>.jpg
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "assets", "logo.png")
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FS = "/usr/share/fonts/truetype/google-fonts/Poppins-SemiBold.ttf"
FR = "/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf"
if not os.path.exists(FS):
    FS = FB

SESS = {
    "tokyo":   ("ASIA SESSION",   "TOKYO",    "USD/JPY · NIKKEI · BTC"),
    "london":  ("EUROPE SESSION", "LONDON",   "EUR/USD · GBP/USD · DAX"),
    "newyork": ("US SESSION",     "NEW YORK", "S&P 500 · NASDAQ · GOLD"),
}

# (bg top, bg bottom, glow, accent, text)
THEMES = [
    ((12, 14, 40), (44, 24, 96), (60, 110, 230), (80, 140, 255), (255, 255, 255)),
    ((8, 28, 32), (6, 70, 70), (20, 190, 170), (40, 230, 200), (255, 255, 255)),
    ((30, 8, 20), (110, 20, 50), (240, 70, 110), (255, 110, 140), (255, 255, 255)),
    ((22, 16, 6), (80, 56, 10), (240, 180, 40), (255, 205, 70), (255, 255, 255)),
    ((6, 10, 18), (20, 30, 48), (90, 120, 160), (150, 190, 240), (240, 245, 255)),
    ((18, 6, 36), (70, 20, 120), (180, 80, 255), (200, 130, 255), (255, 255, 255)),
    ((6, 24, 12), (12, 72, 40), (40, 200, 110), (70, 235, 140), (255, 255, 255)),
    ((36, 14, 6), (120, 50, 14), (255, 120, 40), (255, 150, 70), (255, 255, 255)),
    ((240, 244, 250), (205, 216, 236), (120, 150, 220), (30, 80, 200), (14, 20, 40)),
    ((4, 4, 6), (24, 24, 30), (200, 200, 210), (230, 230, 240), (255, 255, 255)),
    ((10, 20, 46), (8, 60, 110), (40, 160, 255), (90, 200, 255), (255, 255, 255)),
    ((40, 8, 8), (90, 14, 30), (255, 60, 60), (255, 200, 80), (255, 255, 255)),
]
MOTIFS = ["candles", "area", "clock", "globe", "bars", "skyline"]


def gradient(c1, c2):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return img


def glow(img, xy, r, col, alpha=110):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r], fill=col + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r // 2))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def series(rng, n, up=True):
    v, out = 0.0, []
    for _ in range(n):
        v += rng.uniform(-1, 1.6 if up else 0.8)
        out.append(v)
    lo, hi = min(out), max(out)
    return [(x - lo) / (hi - lo + 1e-9) for x in out]


def motif(d, kind, rng, theme, y0, y1, light):
    acc = theme[3]
    green, red = ((20, 160, 90), (220, 50, 70)) if light else ((40, 220, 150), (240, 70, 90))
    faint = tuple(int(c * 0.35 + (255 if light else 0) * 0) for c in acc)
    if kind == "candles":
        s = series(rng, 30)
        prev = s[0]
        for i, v in enumerate(s):
            x = 50 + i * 33
            y = y1 - v * (y1 - y0)
            col = green if v >= prev else red
            d.line([(x, y - 22), (x, y + 22)], fill=col, width=3)
            d.rectangle([x - 8, min(y, y1 - prev * (y1 - y0)) - 4, x + 8, max(y, y1 - prev * (y1 - y0)) + 4], fill=col)
            prev = v
    elif kind == "area":
        s = series(rng, 60)
        pts = [(40 + i * (W - 80) / 59, y1 - v * (y1 - y0)) for i, v in enumerate(s)]
        d.polygon(pts + [(W - 40, y1 + 40), (40, y1 + 40)], fill=tuple(int(c * 0.35) for c in acc) if not light else (190, 205, 235))
        d.line(pts, fill=acc, width=6, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=acc)
    elif kind == "clock":
        r = min(170, (y1 - y0) // 2 - 10); cx, cy = W - 80 - r, (y0 + y1) // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=acc, width=8)
        for k in range(12):
            a = math.radians(k * 30)
            r1 = r - (34 if k % 3 == 0 else 20)
            d.line([(cx + r1 * math.sin(a), cy - r1 * math.cos(a)), (cx + (r - 8) * math.sin(a), cy - (r - 8) * math.cos(a))], fill=acc, width=6 if k % 3 == 0 else 3)
        d.line([(cx, cy), (cx + 0, cy - r * 0.62)], fill=acc, width=10)
        d.line([(cx, cy), (cx + r * 0.5, cy + 0)], fill=acc, width=10)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=acc)
        s = series(rng, 18)
        for i, v in enumerate(s):
            x = 60 + i * 26
            d.rectangle([x, y1 - v * 140, x + 14, y1], fill=green if i % 4 else red)
    elif kind == "globe":
        r = min(230, (y1 - y0) // 2 + 10); cx, cy = W - 60 - r, (y0 + y1) // 2
        for k in range(-3, 4):
            ry = r * math.cos(math.radians(k * 25))
            yy = cy + r * math.sin(math.radians(k * 25))
            d.ellipse([cx - ry, yy - 10, cx + ry, yy + 10], outline=acc, width=2)
        for k in range(6):
            rx = r * abs(math.cos(math.radians(k * 30)))
            d.ellipse([cx - rx, cy - r, cx + rx, cy + r], outline=acc, width=2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=acc, width=5)
        for _ in range(9):
            a, b = rng.uniform(0, 6.28), rng.uniform(0.2, 0.95)
            x, y = cx + r * b * math.cos(a), cy + r * b * math.sin(a)
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=acc)
    elif kind == "bars":
        n = 22
        for i in range(n):
            h = rng.uniform(0.15, 1.0) * (y1 - y0)
            x = 50 + i * ((W - 100) / n)
            col = green if rng.random() > 0.35 else red
            d.rounded_rectangle([x, y1 - h, x + 28, y1], radius=8, fill=col)
        d.line([(40, y1 + 6), (W - 40, y1 + 6)], fill=acc, width=3)
    elif kind == "skyline":
        x = 30
        while x < W - 30:
            w = rng.randint(50, 110)
            h = rng.randint(80, int((y1 - y0) * 0.95))
            col = tuple(int(c * (0.30 + rng.random() * 0.25)) for c in acc) if not light else (170, 185, 215)
            d.rectangle([x, y1 - h, x + w, y1], fill=col)
            for wy in range(int(y1 - h) + 18, int(y1) - 10, 34):
                for wx in range(x + 10, x + w - 14, 22):
                    if rng.random() > 0.45:
                        d.rectangle([wx, wy, wx + 9, wy + 14], fill=acc)
            x += w + rng.randint(6, 16)
        s = series(rng, 40)
        pts = [(40 + i * (W - 80) / 39, y0 - 40 + (1 - v) * 120) for i, v in enumerate(s)]
        d.line(pts, fill=acc, width=5)


def card(city, idx, out):
    tag, name, pairs = SESS[city]
    theme = THEMES[(idx + {"tokyo": 0, "london": 4, "newyork": 8}[city]) % len(THEMES)]
    kind = MOTIFS[(idx + {"tokyo": 0, "london": 2, "newyork": 4}[city]) % len(MOTIFS)]
    centered = idx % 3 == 1
    rng = random.Random(f"{city}-{idx}")
    light = sum(theme[0]) > 500
    img = gradient(theme[0], theme[1])
    img = glow(img, (rng.choice([200, 540, 880]), rng.choice([380, 700, 1000])), 420, theme[2], 90 if not light else 60)
    d = ImageDraw.Draw(img)
    txt = theme[4]
    sub = tuple(int(c * 0.82 + (0 if light else 30)) for c in txt) if not light else (60, 70, 100)

    # header
    logo = Image.open(LOGO).convert("RGBA").resize((100, 100))
    hx = (W - 100 - 24 - d.textlength("KRITO EDGA NEWS", font=ImageFont.truetype(FB, 40))) / 2 if centered else 60
    img.paste(logo, (int(hx), 60), logo)
    d.text((hx + 124, 110), "KRITO EDGA NEWS", font=ImageFont.truetype(FB, 40), fill=txt, anchor="lm")

    # motif region
    layout_top = idx % 2 == 0
    if layout_top:
        m0, m1, t0 = 230, 560, 640
    else:
        m0, m1, t0 = 900, 1170, 300
    motif(d, kind, rng, theme, m0, m1, light)

    # tag pill
    tf = ImageFont.truetype(FB, 38)
    tw = d.textlength(tag, font=tf) + 60
    px = (W - tw) / 2 if centered else 60
    d.rounded_rectangle([px, t0, px + tw, t0 + 70], radius=35, fill=theme[3])
    d.text((px + tw / 2, t0 + 35), tag, font=tf, fill=(10, 12, 24) if not light else (255, 255, 255), anchor="mm")

    # big name
    size = 150 if len(name) <= 6 else 128
    nf = ImageFont.truetype(FB, size)
    while d.textlength(name, font=nf) > W - 120:
        size -= 6
        nf = ImageFont.truetype(FB, size)
    ax = W / 2 if centered else 60
    anc = "ma" if centered else "la"
    d.text((ax, t0 + 100), name, font=nf, fill=txt, anchor=anc)
    of = ImageFont.truetype(FB, size)
    d.text((ax, t0 + 100 + size * 1.05), "OPEN", font=of, fill=theme[3], anchor=anc)
    d.text((ax, t0 + 100 + size * 2.25), pairs, font=ImageFont.truetype(FR, 44), fill=sub, anchor=anc)

    d.text((W / 2 if centered else 60, H - 70), "News & information only – not investment advice",
           font=ImageFont.truetype(FR, 30), fill=sub, anchor="ms" if centered else "ls")
    img.convert("RGB").save(out, quality=90)


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "sessions")
    os.makedirs(outdir, exist_ok=True)
    for city in SESS:
        for i in range(12):
            card(city, i, os.path.join(outdir, f"{city}_{i + 1:02d}.jpg"))
    print("done")
