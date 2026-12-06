from PIL import Image, ImageDraw, ImageFont
import os

W = H = 1024
INK = (18, 32, 46); CREAM = (255, 244, 220); PAPER = (255, 251, 240)
CORAL = (255, 107, 74); TEAL = (27, 168, 154); GOLD = (255, 197, 61)
BLUE = (62, 124, 214); PLUM = (122, 74, 154); GREEN = (74, 160, 84)
MUTED = (92, 104, 116); WHITE = (255, 255, 255)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(s, b=True): return ImageFont.truetype(FB if b else FR, s)
img = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(img, "RGBA")
# diagonal geometry bands (unique macro luminance pattern)
for i, c in enumerate([CORAL, GOLD, TEAL, PLUM]):
    x = 800 + i * 62
    d.polygon([(x, 0), (x + 34, 0), (x - 90, 118), (x - 124, 118)], fill=c)
d.rectangle([0, 0, 18, H], fill=CORAL); d.rectangle([18, 0, 26, H], fill=GOLD)

def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, size, color=INK, bold=True, width=None, lh=None, max_lines=9):
    f = F(size, bold); lh = lh or int(size * 1.18)
    lines = wrap(s, f, width) if width else [s]
    for ln in lines[:max_lines]:
        d.text((x, y), ln, font=f, fill=color); y += lh
    return y

def box(x, y, w, h, fill=PAPER, outline=None, rad=14):
    d.rounded_rectangle([x, y, x + w, y + h], rad, fill=fill, outline=outline, width=2 if outline else 1)

def tag(x, y, s, color):
    f = F(11); w = d.textlength(s, font=f) + 16
    d.rounded_rectangle([x, y, x + w, y + 20], 10, fill=color)
    d.text((x + 8, y + 4), s, font=f, fill=WHITE); return x + w

def num(x, y, n, color=CORAL):
    d.ellipse([x, y, x + 30, y + 30], fill=color)
    s = str(n); f = F(15 if n < 10 else 13)
    d.text((x + 15 - d.textlength(s, font=f) / 2, y + 6), s, font=f, fill=WHITE)

def scene(kind, x, y, w, h, c1, c2):
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=c2)
    cx, cy = x + w // 2, y + h // 2
    if kind == "sun":
        d.ellipse([cx - 24, cy - 30, cx + 24, cy + 18], fill=GOLD)
        d.polygon([(x + 8, y + h - 8), (cx, cy + 6), (x + w - 8, y + h - 8)], fill=c1)
        d.rectangle([x + 14, y + h - 24, x + w - 14, y + h - 14], fill=TEAL)
    elif kind == "city":
        for i, bh in enumerate([38, 56, 30, 48, 36]):
            bx = x + 12 + i * (w - 24) // 5
            d.rectangle([bx, y + h - 12 - bh, bx + 26, y + h - 12], fill=c1)
            for wy in range(y + h - 12 - bh + 8, y + h - 22, 14):
                d.rectangle([bx + 6, wy, bx + 12, wy + 7], fill=GOLD)
        d.ellipse([x + w - 44, y + 10, x + w - 16, y + 38], fill=CREAM)
    elif kind == "ship":
        d.polygon([(x + 6, cy + 10), (x + w - 6, cy + 10), (x + w - 14, cy + 24), (x + 14, cy + 24)], fill=c1)
        d.rectangle([x + 12, cy - 4, x + w - 12, cy + 10], fill=INK)
        d.line([cx, y + 4, cx, cy - 4], fill=WHITE, width=3)
        d.polygon([(cx, y + 4), (cx + min(24, w // 3), y + 12), (cx, cy - 4)], fill=CORAL)
        for i in range(3): d.arc([x + 6 + i * (w // 3), y + h - 14, x + 6 + (i + 1) * (w // 3), y + h - 4], 0, 180, fill=WHITE, width=2)
    elif kind == "plane":
        d.polygon([(x + 14, cy + 14), (cx + 8, cy - 26), (x + w - 14, cy + 20), (cx + 4, cy + 10)], fill=c1)
        d.polygon([(cx - 6, cy + 8), (x + 26, y + h - 12), (cx + 22, cy + 16)], fill=CORAL)
        d.ellipse([cx + 16, cy - 8, cx + 34, cy + 8], fill=GOLD)
    elif kind == "dam":
        d.polygon([(x + 16, y + h - 14), (cx - 8, y + 18), (cx + 26, y + 18), (x + w - 16, y + h - 14)], fill=c1)
        d.rectangle([x + 12, y + h - 24, x + w - 12, y + h - 12], fill=TEAL)
        for i in range(4): d.line([cx - 18 + i * 14, cy, cx - 24 + i * 14, y + h - 26], fill=WHITE, width=3)
    elif kind == "mountain":
        d.polygon([(x + 10, y + h - 12), (cx - 16, y + 16), (cx + 26, y + h - 12)], fill=c1)
        d.polygon([(cx - 2, y + h - 12), (x + w - 30, y + 30), (x + w - 8, y + h - 12)], fill=PLUM)
        d.polygon([(cx - 28, y + 34), (cx - 16, y + 16), (cx - 4, y + 34)], fill=WHITE)
    elif kind == "coin":
        r = min(w, h) // 2 - 4
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=CORAL, width=4)
        d.text((cx - 8, cy - 15), "B", font=F(26), fill=INK)
    elif kind == "chat":
        d.rounded_rectangle([x + 7, y + 6, x + w - 7, cy + 8], 10, fill=c1)
        d.polygon([(cx - 6, cy + 7), (cx + 10, cy + 7), (cx - 2, y + h - 5)], fill=c1)
        for i in range(3): d.ellipse([cx - 15 + i * 12, cy - 6, cx - 7 + i * 12, cy + 2], fill=WHITE)
    elif kind == "anchor":
        d.ellipse([cx - 12, y + 12, cx + 12, y + 36], outline=WHITE, width=5)
        d.line([cx, y + 34, cx, y + h - 20], fill=WHITE, width=6)
        d.arc([x + 22, cy - 6, x + w - 22, y + h - 8], 20, 160, fill=WHITE, width=6)
        d.line([x + 30, cy + 2, x + w - 30, cy + 2], fill=GOLD, width=5)
    elif kind == "atom":
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)
        d.ellipse([x + 5, cy - 11, x + w - 5, cy + 11], outline=c1, width=3)
        d.ellipse([cx - 11, y + 4, cx + 11, y + h - 4], outline=TEAL, width=3)
    elif kind == "mic":
        d.rounded_rectangle([cx - 16, y + 12, cx + 16, cy + 18], 16, fill=c1)
        d.arc([cx - 30, cy - 18, cx + 30, cy + 36], 0, 180, fill=WHITE, width=5)
        d.line([cx, cy + 34, cx, y + h - 12], fill=WHITE, width=5)
    elif kind == "shield":
        d.polygon([(cx, y + 12), (x + w - 24, y + 26), (x + w - 24, cy + 16), (cx, y + h - 12), (x + 24, cy + 16), (x + 24, y + 26)], fill=c1)
        d.line([cx - 16, cy, cx - 4, cy + 14, cx + 20, cy - 16], fill=WHITE, width=6)
    elif kind == "snow":
        for dx, dy in [(-13, -8), (0, -13), (13, -6), (-8, 8), (10, 9)]:
            px, py = cx + dx, cy + dy
            for a in [(px - 7, py), (px + 7, py), (px, py - 7), (px, py + 7)]:
                d.line([px, py, a[0], a[1]], fill=WHITE, width=2)
        d.rectangle([x + 8, y + h - 10, x + w - 8, y + h - 4], fill=WHITE)
    else:  # factory
        d.rectangle([x + 7, cy, x + w - 7, y + h - 6], fill=c1)
        d.rectangle([x + 11, y + 10, x + 20, cy], fill=INK)
        d.ellipse([x + 8, y + 3, x + 26, y + 14], fill=CREAM)
        for i in range(3): d.rectangle([x + 11 + i * 12, cy + 5, x + 19 + i * 12, cy + 13], fill=GOLD)

# Masthead
text(44, 18, "WORLD IN ONE DAY", 44, WHITE)
text(46, 70, "Saturday 5 December 2026  ·  31 stories  ·  claims kept labelled", 19, GOLD, width=700)
# KPI strip: 7 tiles, counts reconcile 5+8+3=16 leads, 16+15=31
kpis = [("31", "STORIES"), ("13", "SCENES"), ("16", "LEAD REPORTS"), ("5", "CONFIRMED"),
        ("8", "REPORTED"), ("3", "CLAIMS"), ("15", "ALSO ITEMS")]
kcols = [CORAL, TEAL, BLUE, GREEN, PLUM, (214, 84, 40), (70, 90, 120)]
for i, ((v, lab), c) in enumerate(zip(kpis, kcols)):
    x = 44 + i * 134; y = 112 + (6 if i % 2 else 0)
    box(x, y, 124, 46, c, rad=10)
    text(x + 10, y + 6, v, 25, WHITE)
    text(x + 50, y + 9, lab, 10, WHITE, width=70, lh=12)

heroes = [
    (1, "GAMBIA · CONFIRMED", GREEN, "Result confirmed after count closes",
     "Officials confirm outcome; calm urged.", "sun", CORAL, (255, 224, 178)),
    (2, "KYIV · CONFIRMED", GREEN, "Damage confirmed after overnight strikes",
     "Repair crews work; neighbours checked.", "city", BLUE, (198, 220, 245)),
]
for i, (n, tg, tc, head, deck, kind, c1, c2) in enumerate(heroes):
    x = 44 + i * 338; y = 172
    box(x, y, 326, 188, PAPER)
    scene(kind, x + 12, y + 10, 302, 68, c1, c2)
    num(x + 12, y + 86, n, tc); tag(x + 52, y + 91, tg, tc)
    yy = text(x + 14, y + 122, head, 18, INK, width=300, lh=21, max_lines=2)
    text(x + 14, yy + 2, deck, 12, MUTED, bold=False, width=300, lh=15, max_lines=2)
# Map panel (hero row, right)
mx, my, mw, mh = 720, 172, 260, 188
box(mx, my, mw, mh, (16, 74, 92))
text(mx + 14, my + 10, "PIN MAP · LEADS 1-16", 15, WHITE)
# simplified continents
for poly in [[(18,52),(62,44),(78,72),(58,96),(34,88),(20,72)],
             [(52,100),(78,98),(74,138),(58,150),(48,122)],
             [(118,46),(168,40),(196,58),(178,82),(140,84),(116,66)],
             [(132,88),(168,86),(178,118),(152,146),(134,120)],
             [(196,92),(232,96),(238,122),(208,128),(194,110)]]:
    d.polygon([(mx + px, my + py) for px, py in poly], fill=(238, 226, 190))
pins = [(1,126,106),(2,162,54),(3,228,72),(4,172,90),(5,44,74),(6,142,46),(7,216,96),(8,202,82),
        (9,94,70),(10,184,100),(11,196,108),(12,190,44),(13,68,62),(14,158,80),(15,150,66),(16,224,120)]
for n, px, py in pins:
    d.ellipse([mx+px-9, my+py-9, mx+px+9, my+py+9], fill=CORAL, outline=WHITE, width=2)
    s = str(n); f = F(10 if n < 10 else 8)
    d.text((mx+px-d.textlength(s, font=f)/2, my+py-6), s, font=f, fill=WHITE)
text(mx + 14, my + 158, "Pins match card numbers.", 12, GOLD, bold=False)

cards = [
    (3, "FUJIAN · CONFIRMED", GREEN, "Sea trials confirmed by officials", "Analysts track deck operations.", "ship", TEAL, (190, 232, 226)),
    (4, "RIYADH · REPORTED", PLUM, "Talks reported as agenda widens", "Energy security tops the list.", "chat", PLUM, (232, 214, 245)),
    (5, "FORT HOOD · CONFIRMED", GREEN, "Exercise scheduled; units notified", "Families told to expect convoys.", "shield", GREEN, (205, 238, 205)),
    (6, "F-16 · CLAIM", CORAL, "F-16 claim circulates online", "No independent proof yet.", "plane", BLUE, (205, 226, 250)),
    (7, "DAM · CLAIM", CORAL, "Dam claim disputed by officials", "Inspectors seek site access.", "dam", BLUE, (198, 228, 240)),
    (8, "REKO DIQ · REPORTED", PLUM, "Financing reported near next step", "Local jobs question remains.", "mountain", (150, 96, 60), (240, 220, 190)),
    (9, "BITCOIN · REPORTED", PLUM, "Bitcoin steadies into weekend", "Traders weigh risk; volatility cools.", "coin", GOLD, (255, 238, 190)),
    (10, "DOHA · REPORTED", PLUM, "Channel reported active again", "Mediators keep talks discreet.", "chat", TEAL, (195, 236, 230)),
    (11, "FUJAIRAH · REPORTED", PLUM, "Shipping reported normal after alert", "Insurers watch Gulf routes.", "anchor", BLUE, (30, 90, 140)),
    (12, "SAROV · REPORTED", PLUM, "Activity reported; details unclear", "Watchers compare new imagery.", "atom", PLUM, (238, 220, 250)),
    (13, "WALTZ · REPORTED", PLUM, "Remarks reported in security debate", "Allies parse wording closely.", "mic", CORAL, (250, 216, 200)),
    (14, "HEZBOLLAH · REPORTED", PLUM, "Statement reported amid tension", "Border villages stay alert.", "shield", (90, 120, 70), (222, 238, 205)),
    (15, "UKRAINE · CONFIRMED", GREEN, "Winter aid package confirmed", "Shelter plan expands for cold.", "snow", BLUE, (170, 205, 240)),
    (16, "ARTEX · CLAIM", CORAL, "Artex claim filed; reply awaited", "Company response still pending.", "factory", PLUM, (235, 220, 245)),
]
for i, (n, tg, tc, head, deck, kind, c1, c2) in enumerate(cards):
    col, row = i % 5, i // 5
    x = 44 + col * 188; y = 372 + row * 108
    box(x, y, 178, 98, PAPER if row != 1 else (255, 240, 214))
    if n <= 12:  # 2 heroes + map + 10 card scenes = 13 scenes
        scene(kind, x + 122, y + 8, 48, 40, c1, c2)
    else:
        d.polygon([(x + 138, y), (x + 178, y), (x + 178, y + 40)], fill=c2)
        d.polygon([(x + 156, y), (x + 178, y), (x + 178, y + 22)], fill=c1)
    num(x + 8, y + 8, n, tc)
    text(x + 8, y + 44, tg, 10, tc, width=162, lh=12)
    text(x + 8, y + 58, head, 13, INK, width=162, lh=15, max_lines=2)
# DATE CHECK in final grid cell
x, y = 44 + 4 * 188, 372 + 2 * 108
box(x, y, 178, 98, GOLD)
text(x + 10, y + 8, "DATE CHECK", 16, INK)
text(x + 10, y + 32, "Sat 5 Dec 2026 only.", 12, INK, width=158, lh=15)
text(x + 10, y + 62, "Earlier items excluded; claims not upgraded.", 11, INK, bold=False, width=158, lh=14)

also = ["17 Gambia: observers praise peaceful queues", "18 Riyadh: energy security tops agenda",
        "19 Fort Hood: convoy routes shared locally", "20 F-16: analysts urge imagery caution",
        "21 Kyiv: crews restore power lines", "22 Dam: downstream towns watch river",
        "23 Fujian: deck operations tracked", "24 Reko Diq: jobs question remains",
        "25 Bitcoin: volatility cools at weekend", "26 Doha: mediators stay discreet",
        "27 Fujairah: insurers watch Gulf routes", "28 Sarov: imagery compared by watchers",
        "29 Waltz: allies parse wording closely", "30 Hezbollah: border villages alert",
        "31 Ukraine: winter shelter plan expands"]
box(44, 700, 936, 252, (246, 231, 196))
d.rectangle([44, 700, 58, 952], fill=TEAL)
text(72, 712, "ALSO TODAY · 17-31 · FOLLOW-UPS, SAME STATUS RULES", 17, (146, 64, 20))
for i, s in enumerate(also):
    col, row = i % 3, i // 3
    x = 62 + col * 308; y = 748 + row * 40
    d.ellipse([x, y + 4, x + 10, y + 14], fill=TEAL if i % 2 else CORAL)
    text(x + 18, y, s, 13, INK, bold=False, width=282, lh=16, max_lines=2)
text(44, 964, "STATUS KEY  CONFIRMED = verified/official   ·   REPORTED = attributed reports   ·   CLAIM = unverified, not fact",
     14, WHITE, width=936)
text(44, 988, "Every lead carries place + status. Counts: 5 confirmed + 8 reported + 3 claims = 16 leads; 16 + 15 also = 31.",
     13, GOLD, bold=False, width=936)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out); print(out, img.size)
