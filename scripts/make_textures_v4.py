"""Original wrap-around clothing textures for WhoaLab Roblox proof v4.

Catalog technique only: one atlas per garment with front | side | back
panels (each 512x512) so the texture wraps torso/legs instead of a flat
front panel. Sleeve textures carry sleeve -> cuff -> skin hand along V.
All artwork drawn here; no catalog assets, no third-party files.
Output: assets/textures/*_wrap.png, *_sleeve.png
"""
import os, random
from PIL import Image, ImageDraw

random.seed(27)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")
os.makedirs(OUT, exist_ok=True)
P = 512

def shade(c, v):
    return tuple(max(0, min(255, x + v)) for x in c)

def fabric(d, x0, base, dark):
    for x in range(x0, x0 + P, 4):
        v = -10 * ((x // 4) % 2)
        d.line([(x, 0), (x, P)], fill=shade(base, v))
    # soft vertical fold shading
    for fx in (70, 180, 330, 440):
        d.rectangle([x0 + fx, 0, x0 + fx + 26, P], fill=shade(base, -16))
        d.rectangle([x0 + fx + 26, 0, x0 + fx + 34, P], fill=shade(base, 12))

def shirt_wrap(path, base, accent, dark, badge):
    im = Image.new("RGB", (P * 3, P), base); d = ImageDraw.Draw(im)
    for i in range(3):
        fabric(d, i * P, base, dark)
        x0 = i * P
        # chest stripe wraps all panels at same height
        d.rectangle([x0, 150, x0 + P, 205], fill=accent)
        d.rectangle([x0, 205, x0 + P, 218], fill=dark)
        # hem + collar band
        d.rectangle([x0, 486, x0 + P, P], fill=dark)
        d.rectangle([x0, 0, x0 + P, 26], fill=dark)
    # FRONT: zipper, collar V, badge, kangaroo pocket
    d.rectangle([250, 26, 262, P], fill=dark)
    for y in range(50, 500, 18):
        d.rectangle([246, y, 266, y + 7], fill=(220, 225, 235))
    d.polygon([(190, 0), (322, 0), (282, 72), (230, 72)], fill=dark)
    if badge == "bolt":
        d.polygon([(150, 235), (95, 345), (128, 345), (108, 425), (190, 300), (154, 300), (182, 235)],
                  fill=(255, 214, 0), outline=dark)
    else:
        d.ellipse([330, 240, 420, 330], fill=(255, 255, 255), outline=dark, width=6)
        d.polygon([(375, 262), (392, 300), (430, 300), (400, 324), (412, 362), (375, 338),
                   (338, 362), (350, 324), (320, 300), (358, 300)], fill=(255, 190, 40), outline=dark)
    d.polygon([(150, 405), (362, 405), (395, 500), (117, 500)], fill=shade(base, -28), outline=dark, width=6)
    # SIDE: seam stitching + small logo dot, stripe continues
    x0 = P
    for y in range(30, 500, 26):
        d.line([(x0 + 36, y), (x0 + 36, y + 14)], fill=accent, width=5)
        d.line([(x0 + P - 36, y), (x0 + P - 36, y + 14)], fill=accent, width=5)
    d.ellipse([x0 + 226, 250, x0 + 286, 310], fill=accent, outline=dark, width=5)
    # BACK: hood lump, big original graphic, no zipper
    x0 = 2 * P
    d.rounded_rectangle([x0 + 156, 30, x0 + 356, 150], 48, fill=shade(base, -34), outline=dark, width=7)
    d.arc([x0 + 196, 55, x0 + 316, 140], 0, 180, fill=dark, width=8)
    if badge == "bolt":
        d.polygon([(x0 + 286, 230), (x0 + 200, 380), (x0 + 246, 380), (x0 + 220, 470),
                   (x0 + 330, 315), (x0 + 282, 315), (x0 + 320, 230)], fill=(255, 214, 0), outline=dark)
    else:
        d.ellipse([x0 + 176, 240, x0 + 336, 400], fill=(255, 255, 255), outline=dark, width=7)
        d.polygon([(x0 + 256, 268), (x0 + 282, 322), (x0 + 340, 322), (x0 + 294, 356),
                   (x0 + 310, 412), (x0 + 256, 378), (x0 + 202, 412), (x0 + 218, 356),
                   (x0 + 172, 322), (x0 + 230, 322)], fill=(255, 190, 40), outline=dark)
    im.save(path)

def pants_wrap(path, base, stitch):
    im = Image.new("RGB", (P * 3, P), base); d = ImageDraw.Draw(im)
    for i in range(3):
        x0 = i * P
        for x in range(x0, x0 + P, 3):
            d.line([(x, 0), (x, P)], fill=shade(base, -random.randint(0, 16)))
        # waistband + belt loops + cuff (wrap all panels)
        d.rectangle([x0, 0, x0 + P, 58], fill=shade(base, -30))
        for lx in (60, 236, 276, 452):
            d.rectangle([x0 + lx, 0, x0 + lx + 22, 66], fill=shade(base, -45))
        d.rectangle([x0, 452, x0 + P, P], fill=shade(base, -38))
        d.rectangle([x0, 452, x0 + P, 464], fill=stitch)
    # FRONT (single leg): pocket arc, fly seam, knee rip
    d.arc([40, 55, 240, 210], 0, 180, fill=stitch, width=8)
    d.line([(40, 62), (40, 170)], fill=stitch, width=8)
    d.line([(452, 58), (452, 300)], fill=shade(base, -55), width=10)
    for y in range(70, 440, 26):
        d.line([(430, y), (430, y + 14)], fill=stitch, width=5)
    d.rounded_rectangle([150, 300, 330, 345], 16, fill=(225, 232, 240))
    for i in range(5):
        d.line([(158, 307 + i * 8), (322, 307 + i * 8)], fill=base, width=3)
    # SIDE: outseam double stitch
    x0 = P
    for sx in (246, 272):
        for y in range(70, 450, 26):
            d.line([(x0 + sx, y), (x0 + sx, y + 14)], fill=stitch, width=6)
    # BACK: patch pocket with stitch + yoke
    x0 = 2 * P
    d.line([(x0, 110), (x0 + P, 150)], fill=stitch, width=6)
    d.rounded_rectangle([x0 + 130, 150, x0 + 382, 330], 18, fill=shade(base, -22), outline=stitch, width=7)
    d.arc([x0 + 190, 190, x0 + 322, 290], 0, 180, fill=stitch, width=6)
    im.save(path)

def sleeve(path, base, accent, dark, skin):
    # V axis: image top = shoulder, bottom = hand. UV v=1 top of image.
    im = Image.new("RGB", (P, P), base); d = ImageDraw.Draw(im)
    fabric(d, 0, base, dark)
    d.rectangle([0, 120, P, 168], fill=accent)          # stripe near shoulder
    d.rectangle([0, 168, P, 180], fill=dark)
    d.rectangle([0, 300, P, 352], fill=dark)             # cuff band
    for x in range(0, P, 32):
        d.line([(x, 300), (x, 352)], fill=accent, width=4)
    d.rectangle([0, 352, P, P], fill=skin)               # hand
    d.rectangle([0, 352, P, 364], fill=shade(skin, -25))
    im.save(path)

shirt_wrap(os.path.join(OUT, "hero_shirt_wrap.png"), (18, 92, 220), (255, 255, 255), (10, 38, 92), "bolt")
shirt_wrap(os.path.join(OUT, "friend_shirt_wrap.png"), (238, 72, 140), (255, 230, 245), (110, 24, 70), "star")
pants_wrap(os.path.join(OUT, "hero_pants_wrap.png"), (34, 74, 150), (245, 176, 65))
pants_wrap(os.path.join(OUT, "friend_pants_wrap.png"), (96, 52, 170), (255, 205, 235))
sleeve(os.path.join(OUT, "hero_sleeve.png"), (18, 92, 220), (255, 255, 255), (10, 38, 92), (250, 204, 26))
sleeve(os.path.join(OUT, "friend_sleeve.png"), (238, 72, 140), (255, 230, 245), (110, 24, 70), (245, 158, 97))
print("v4 textures done", sorted(os.listdir(OUT)))
