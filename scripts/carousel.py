#!/usr/bin/env python3
"""Weekly Instagram carousel (1080x1350 JPEG slides) for Krito Edga News.

Usage: python3 scripts/carousel.py spec.json
spec.json:
{
  "slug": "2026-12-12",                       # output folder carousel/<slug>/
  "theme": 0,                                 # 0..5 colour theme (rotate weekly)
  "cover": {"kicker": "WEEK IN MARKETS", "title": "5 things that moved markets", "sub": "Dec 8 – Dec 12"},
  "slides": [ {"tag": "BITCOIN", "title": "BTC back above $95K", "points": ["...", "..."], "stat": "+6.2%"} ],
  "outro": {"title": "Which one surprised you?", "sub": "Follow @krauzeedgars · Telegram @kritoedganews"}
}
Writes carousel/<slug>/01.jpg … NN.jpg and prints the paths.
"""
import json, os, sys, textwrap
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "assets", "logo.png")
FD = "/usr/share/fonts/truetype/google-fonts/"
def font(name, size):
    for n in (name, "Poppins-Bold.ttf"):
        p = os.path.join(FD, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype("DejaVuSans-Bold.ttf", size)

# bg top, bg bottom, accent
THEMES = [
    ((10, 14, 38), (36, 22, 88), (90, 150, 255)),
    ((6, 26, 30), (6, 66, 66), (40, 230, 200)),
    ((22, 16, 6), (78, 54, 10), (255, 205, 70)),
    ((18, 6, 36), (66, 20, 116), (200, 130, 255)),
    ((6, 22, 12), (12, 68, 40), (70, 235, 140)),
    ((34, 10, 10), (96, 18, 32), (255, 120, 110)),
]


def bg(theme, seed):
    c1, c2, acc = THEMES[theme % len(THEMES)]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = 200 + (seed * 290) % 700
    ImageDraw.Draw(layer).ellipse([x - 380, 120, x + 380, 880], fill=acc + (70,))
    layer = layer.filter(ImageFilter.GaussianBlur(160))
    img = Image.alpha_composite(img.convert("RGBA"), layer)
    # subtle grid
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(grid)
    for gx in range(0, W, 90):
        g.line([(gx, 0), (gx, H)], fill=(255, 255, 255, 12))
    return Image.alpha_composite(img, grid), acc


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def footer(img, idx, total, acc):
    d = ImageDraw.Draw(img)
    if os.path.exists(LOGO):
        lg = Image.open(LOGO).convert("RGBA")
        lg.thumbnail((86, 86))
        img.alpha_composite(lg, (70, H - 140))
    d.text((172, H - 122), "KRITO EDGA NEWS", font=font("Poppins-Bold.ttf", 30), fill=(255, 255, 255))
    d.text((172, H - 84), "@kritoedganews", font=font("Poppins-Regular.ttf", 24), fill=(200, 205, 220))
    # progress dots
    x0 = W - 70 - total * 26
    for i in range(total):
        r = 8 if i == idx else 6
        cx = x0 + i * 26 + 10
        d.ellipse([cx - r, H - 100 - r, cx + r, H - 100 + r], fill=acc if i == idx else (150, 150, 165))


def text_block(d, y, text, f, fill, maxw=W - 160, gap=10):
    for line in wrap(d, text, f, maxw):
        d.text((80, y), line, font=f, fill=fill)
        y += f.size + gap
    return y


def cover(spec, theme, total):
    img, acc = bg(theme, 0)
    d = ImageDraw.Draw(img)
    c = spec["cover"]
    d.rounded_rectangle([80, 230, 80 + d.textlength(c.get("kicker", ""), font=font("Poppins-SemiBold.ttf", 30)) + 48, 290], 30, fill=acc)
    d.text((104, 236), c.get("kicker", ""), font=font("Poppins-SemiBold.ttf", 30), fill=(10, 12, 24))
    y = text_block(d, 340, c["title"], font("Poppins-Bold.ttf", 92), (255, 255, 255), gap=6)
    if c.get("sub"):
        d.text((80, y + 30), c["sub"], font=font("Poppins-Regular.ttf", 38), fill=(210, 215, 230))
    d.text((80, H - 262), "Swipe", font=font("Poppins-SemiBold.ttf", 40), fill=acc)
    ax = 80 + d.textlength("Swipe", font=font("Poppins-SemiBold.ttf", 40)) + 24
    d.line([(ax, H - 236), (ax + 60, H - 236)], fill=acc, width=6)
    d.polygon([(ax + 60, H - 250), (ax + 82, H - 236), (ax + 60, H - 222)], fill=acc)
    footer(img, 0, total, acc)
    return img


def slide(s, n, theme, idx, total):
    img, acc = bg(theme, idx)
    d = ImageDraw.Draw(img)
    d.text((80, 150), f"{n:02d}", font=font("Poppins-Bold.ttf", 150), fill=acc)
    if s.get("tag"):
        d.text((310, 205), s["tag"].upper(), font=font("Poppins-SemiBold.ttf", 34), fill=(220, 225, 240))
    y = text_block(d, 360, s["title"], font("Poppins-Bold.ttf", 66), (255, 255, 255), gap=6)
    y += 30
    if s.get("stat"):
        sf = font("Poppins-Bold.ttf", 54)
        wv = d.textlength(s["stat"], font=sf)
        d.rounded_rectangle([80, y, 80 + wv + 50, y + 84], 20, outline=acc, width=4)
        d.text((105, y + 6), s["stat"], font=sf, fill=acc)
        y += 120
    pf = font("Poppins-Regular.ttf", 38)
    for p in s.get("points", [])[:3]:
        d.ellipse([84, y + 18, 100, y + 34], fill=acc)
        lines = wrap(d, p, pf, W - 220)
        for ln in lines:
            d.text((124, y), ln, font=pf, fill=(225, 230, 242))
            y += 50
        y += 18
    footer(img, idx, total, acc)
    return img


def outro(spec, theme, total):
    img, acc = bg(theme, total)
    d = ImageDraw.Draw(img)
    o = spec.get("outro", {})
    y = text_block(d, 420, o.get("title", "What do you think?"), font("Poppins-Bold.ttf", 84), (255, 255, 255), gap=6)
    d.text((80, y + 40), "Comment  ·  Save  ·  Share",
           font=font("Poppins-SemiBold.ttf", 40), fill=acc)
    if o.get("sub"):
        text_block(d, y + 120, o["sub"], font("Poppins-Regular.ttf", 36), (210, 215, 230))
    footer(img, total - 1, total, acc)
    return img


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    theme = int(spec.get("theme", 0))
    slides = spec["slides"][:8]
    total = len(slides) + 2
    out = os.path.join(ROOT, "carousel", spec["slug"])
    os.makedirs(out, exist_ok=True)
    imgs = [cover(spec, theme, total)] + [slide(s, i + 1, theme, i + 1, total) for i, s in enumerate(slides)] + [outro(spec, theme, total)]
    for i, im in enumerate(imgs, 1):
        p = os.path.join(out, f"{i:02d}.jpg")
        im.convert("RGB").save(p, "JPEG", quality=90)
        print(p)


if __name__ == "__main__":
    main()
