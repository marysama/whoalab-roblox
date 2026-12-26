"""Original clothing/ground textures for WhoaLab Roblox proof v3.
Technique only (catalog-style shirt/pants texture on torso/legs, textured
ground tinted Roblox green). All artwork drawn here, no catalog assets,
no third-party files. Output: assets/textures/*.png
"""
import os, random
from PIL import Image, ImageDraw

random.seed(11)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "textures")
os.makedirs(OUT, exist_ok=True)

def hoodie(path, base, accent, dark):
    im = Image.new("RGB", (512, 512), base); d = ImageDraw.Draw(im)
    # fabric shading bands
    for x in range(0, 512, 4):
        v = int(10 * ((x // 4) % 2))
        d.line([(x, 0), (x, 512)], fill=tuple(max(0, c - v) for c in base))
    # chest stripe + original lightning badge
    d.rectangle([0, 150, 512, 205], fill=accent)
    d.polygon([(286, 215), (225, 330), (262, 330), (238, 415), (330, 285), (292, 285), (322, 215)], fill=(255, 214, 0), outline=dark)
    # zipper + collar
    d.rectangle([250, 40, 262, 512], fill=dark)
    for y in range(50, 500, 18): d.rectangle([246, y, 266, y + 7], fill=(220, 225, 235))
    d.polygon([(190, 0), (322, 0), (282, 70), (230, 70)], fill=dark)
    # kangaroo pocket + hem + cuffs shading
    d.polygon([(150, 400), (362, 400), (395, 500), (117, 500)], fill=tuple(max(0, c - 28) for c in base), outline=dark, width=6)
    d.rectangle([0, 486, 512, 512], fill=dark)
    d.rectangle([0, 0, 42, 512], fill=tuple(max(0, c - 35) for c in base))
    d.rectangle([470, 0, 512, 512], fill=tuple(max(0, c - 35) for c in base))
    im.save(path)

def jeans(path, base, stitch):
    im = Image.new("RGB", (512, 512), base); d = ImageDraw.Draw(im)
    for x in range(0, 512, 3):
        v = random.randint(0, 16)
        d.line([(x, 0), (x, 512)], fill=tuple(max(0, c - v) for c in base))
    d.rectangle([0, 0, 512, 58], fill=tuple(max(0, c - 30) for c in base))
    for x in (60, 236, 276, 452): d.rectangle([x, 0, x + 22, 66], fill=tuple(max(0, c - 45) for c in base))
    # pockets with stitching
    for x0 in (28, 356):
        d.arc([x0, 55, x0 + 128, 190], 0, 180, fill=stitch, width=7)
        d.line([(x0, 62), (x0, 150)], fill=stitch, width=7)
    d.line([(256, 58), (256, 512)], fill=tuple(max(0, c - 55) for c in base), width=10)
    for y in range(70, 500, 26):
        d.line([(240, y), (240, y + 14)], fill=stitch, width=5)
        d.line([(272, y), (272, y + 14)], fill=stitch, width=5)
    # knee rips + cuffs + shoes strip
    for x0 in (95, 335):
        d.rounded_rectangle([x0, 300, x0 + 82, 338], 16, fill=(225, 232, 240))
        for i in range(5): d.line([(x0 + 6, 306 + i * 7), (x0 + 76, 306 + i * 7)], fill=base, width=3)
    d.rectangle([0, 452, 512, 512], fill=tuple(max(0, c - 38) for c in base))
    im.save(path)

def grass(path):
    im = Image.new("RGB", (512, 512), (52, 168, 62)); d = ImageDraw.Draw(im)
    for _ in range(9000):
        x, y = random.randrange(512), random.randrange(512)
        g = random.choice([(38, 140, 48), (66, 190, 72), (88, 205, 84), (30, 120, 44), (110, 215, 96)])
        d.line([(x, y), (x + random.randint(-2, 2), y - random.randint(4, 11))], fill=g, width=2)
    for _ in range(260):
        x, y = random.randrange(512), random.randrange(512)
        d.ellipse([x, y, x + 7, y + 5], fill=random.choice([(120, 220, 110), (34, 128, 46)]))
    im.save(path)

hoodie(os.path.join(OUT, "hero_hoodie.png"), (18, 92, 220), (255, 255, 255), (10, 38, 92))
hoodie(os.path.join(OUT, "friend_hoodie.png"), (238, 72, 140), (255, 230, 245), (110, 24, 70))
jeans(os.path.join(OUT, "hero_jeans.png"), (34, 74, 150), (245, 176, 65))
jeans(os.path.join(OUT, "friend_jeans.png"), (96, 52, 170), (255, 205, 235))
grass(os.path.join(OUT, "grass_roblox_green.png"))
print("textures done", os.listdir(OUT))
