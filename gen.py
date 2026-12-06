#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024)."""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (166, 180, 158)
PAPER = (240, 228, 198)
INK = (24, 30, 34)
TEAL = (8, 74, 70)
TEAL2 = (13, 105, 98)
RED = (178, 34, 34)
GOLD = (216, 164, 65)
MUTED = (92, 96, 92)
FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")
rng = random.Random(32305)


def wrap(text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text(x, y, s, fnt, fill=INK, anchor="la"):
    d.text((x, y), s, font=fnt, fill=fill, anchor=anchor)


def block(x, y, s, fnt, width, fill=INK, leading=None, max_lines=9):
    leading = leading or int(fnt.size * 1.16)
    for i, line in enumerate(wrap(s, fnt, width)[:max_lines]):
        text(x, y + i * leading, line, fnt, fill)
    return y + min(len(wrap(s, fnt, width)), max_lines) * leading


def pill(x, y, label):
    col = {"CONFIRMED": (18, 122, 74), "REPORTED": (176, 116, 18),
           "CLAIM": (168, 42, 42), "WATCH": (70, 84, 150)}[label]
    w = d.textlength(label, font=BOLD(9)) + 14
    d.rounded_rectangle([x, y, x + w, y + 15], 7, fill=col)
    text(x + w / 2, y + 7.5, label, BOLD(9), (255, 255, 255), "mm")
    return x + w


def num_badge(x, y, n, col=RED):
    d.ellipse([x, y, x + 26, y + 26], fill=col, outline=(255, 255, 255), width=2)
    text(x + 13, y + 13, str(n), BOLD(13 if n < 10 else 11), (255, 255, 255), "mm")


def sky(box, top, bottom):
    x0, y0, x1, y1 = box
    for i in range(int(y1 - y0)):
        t = i / max(1, (y1 - y0 - 1))
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.line([x0, y0 + i, x1, y0 + i], fill=c)


def flame(cx, cy, s):
    d.polygon([(cx - s, cy), (cx, cy - 2.2 * s), (cx + s, cy)], fill=(232, 96, 28))
    d.polygon([(cx - s * .55, cy), (cx, cy - 1.5 * s), (cx + s * .55, cy)],
              fill=(250, 190, 60))


def building(x, y, w, h, col, win=(250, 220, 140)):
    d.rectangle([x, y - h, x + w, y], fill=col)
    for wy in range(int(y - h + 6), int(y - 6), 11):
        for wx in range(int(x + 5), int(x + w - 5), 10):
            if rng.random() > .35:
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def scene(kind, box):
    x0, y0, x1, y1 = box
    if y1 - y0 < 80:
        global d
        tile = Image.new("RGB", (int((x1 - x0) * 2), 104), PAPER)
        saved = d
        d = ImageDraw.Draw(tile, "RGBA")
        scene_draw(kind, (0, 0, tile.width, 104))
        d = saved
        img.paste(tile.resize((int(x1 - x0), int(y1 - y0))), (int(x0), int(y0)))
        d.rectangle(box, outline=(60, 62, 60), width=1)
        return
    scene_draw(kind, box)


def scene_draw(kind, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, gy = (x0 + x1) / 2, y1 - 8
    if kind == "tunnel":
        sky(box, (70, 78, 92), (150, 140, 128))
        d.polygon([(x0, y1), (x0 + w * .22, y0 + 8), (x1 - w * .18, y0 + 8),
                   (x1, y1)], fill=(86, 92, 88))
        d.rounded_rectangle([cx - w * .30, y0 + h * .22, cx + w * .30, y1],
                            46, fill=(18, 18, 20))
        d.rectangle([cx - w * .20, gy - 30, cx + w * .05, gy - 8], fill=(196, 60, 34))
        d.rectangle([cx - w * .16, gy - 42, cx - w * .02, gy - 30], fill=(230, 120, 40))
        for fx in (-.16, -.05, .07, .16):
            flame(cx + w * fx, gy - 16, 13)
        for i in range(7):
            sx = cx - 50 + i * 16
            d.ellipse([sx, y0 + 12 + (i % 3) * 9, sx + 30, y0 + 34 + (i % 3) * 9],
                      fill=(60, 60, 64, 170))
        d.rectangle([x0, gy, x1, y1], fill=(52, 52, 54))
        d.line([x0 + 8, gy + 4, x1 - 8, gy + 4], fill=(240, 220, 120), width=3)
    elif kind == "ballot":
        sky(box, (96, 168, 190), (232, 226, 190))
        d.ellipse([x1 - 58, y0 + 8, x1 - 20, y0 + 46], fill=(250, 205, 80))
        d.rectangle([x0, gy - 16, x1, y1], fill=(120, 96, 62))
        for i, col in enumerate([(178, 34, 34), (24, 96, 160), (24, 140, 80),
                                 (230, 160, 30), (110, 60, 150)]):
            bx = x0 + 18 + i * (w - 40) / 5
            d.rounded_rectangle([bx, gy - 58, bx + 34, gy - 14], 5, fill=col)
            d.ellipse([bx + 8, gy - 52, bx + 26, gy - 34], fill=(30, 30, 34))
            d.ellipse([bx + 11, gy - 72, bx + 23, gy - 60], fill=(245, 245, 245),
                      outline=INK)
        for px in (x0 + 30, cx - 8, x1 - 46):
            d.ellipse([px, gy - 82, px + 17, gy - 65], fill=(112, 72, 48))
            d.rectangle([px + 2, gy - 66, px + 15, gy - 16], fill=(38, 70, 110))
    elif kind == "barrage":
        sky(box, (24, 34, 66), (92, 96, 120))
        for i in range(9):
            bx = x0 + 6 + i * w / 9
            building(bx, gy, w / 10, 34 + (i * 23) % 52, (36, 44, 62))
        d.rectangle([x0, gy, x1, y1], fill=(28, 42, 54))
        for i in range(6):
            sx, sy = x0 + 18 + i * w / 6, y0 + 14 + (i % 2) * 16
            d.line([sx, sy, sx + 34, sy + 34], fill=(250, 170, 70), width=3)
            flame(sx + 38, sy + 44, 8)
        d.rectangle([x1 - 74, gy - 26, x1 - 8, gy], fill=(120, 138, 150))
        for i in range(4):
            d.arc([x1 - 70 + i * 16, gy - 22, x1 - 54 + i * 16, gy + 4],
                  180, 360, fill=(210, 230, 240), width=3)
    elif kind == "intercept":
        sky(box, (18, 30, 64), (110, 110, 130))
        for i in range(7):
            building(x0 + 8 + i * w / 7, gy, w / 8.5, 26 + (i * 17) % 40,
                     (44, 52, 72))
        d.line([x0 + 16, y1 - 24, cx - 8, y0 + 26], fill=(250, 190, 80), width=3)
        d.line([x1 - 20, y0 + 16, cx + 6, y0 + 30], fill=(240, 90, 70), width=3)
        for r in (22, 14, 7):
            d.ellipse([cx - r, y0 + 28 - r, cx + r, y0 + 28 + r],
                      fill=(250, 200, 80) if r > 8 else (255, 245, 200))
        d.rectangle([x0, gy, x1, y1], fill=(30, 36, 48))
    elif kind == "fort":
        sky(box, (150, 190, 220), (240, 230, 200))
        d.rectangle([x0, gy - 8, x1, y1], fill=(150, 128, 92))
        d.rectangle([x0 + 18, gy - 62, x1 - 18, gy - 8], fill=(196, 170, 130))
        for i in range(8):
            d.rectangle([x0 + 22 + i * (w - 44) / 8, gy - 74,
                         x0 + 36 + i * (w - 44) / 8, gy - 60], fill=(176, 148, 108))
        d.rectangle([cx - 14, gy - 44, cx + 14, gy - 8], fill=(90, 70, 50))
        d.line([cx, gy - 74, cx, gy - 112], fill=INK, width=3)
        d.rectangle([cx, gy - 112, cx + 34, gy - 96], fill=(178, 34, 34))
        for i in range(4):
            d.line([cx, gy - 112 + i * 4, cx + 34, gy - 112 + i * 4],
                   fill=(245, 245, 245), width=2)
        d.ellipse([x1 - 52, y0 + 8, x1 - 14, y0 + 46], fill=(252, 250, 240),
                  outline=INK, width=2)
        d.line([x1 - 33, y0 + 27, x1 - 33, y0 + 14], fill=INK, width=3)
        d.line([x1 - 33, y0 + 27, x1 - 22, y0 + 27], fill=INK, width=3)
    elif kind == "jet":
        sky(box, (70, 140, 190), (200, 228, 240))
        d.rectangle([x0, gy - 26, x1, y1], fill=(24, 96, 140))
        for i in range(6):
            d.arc([x0 + 8 + i * w / 6, gy - 24, x0 + 40 + i * w / 6, gy - 6],
                  180, 360, fill=(190, 225, 245), width=2)
        d.polygon([(cx - 62, y0 + 44), (cx + 58, y0 + 30), (cx + 70, y0 + 40),
                   (cx - 30, y0 + 54)], fill=(90, 104, 118))
        d.polygon([(cx - 6, y0 + 42), (cx + 16, y0 + 14), (cx + 30, y0 + 40)],
                  fill=(70, 84, 100))
        d.polygon([(cx - 58, y0 + 44), (cx - 76, y0 + 22), (cx - 44, y0 + 40)],
                  fill=(70, 84, 100))
        d.line([cx - 60, y0 + 52, x0 + 14, y0 + 74], fill=(240, 150, 60), width=3)
        d.polygon([(x1 - 66, gy - 30), (x1 - 18, gy - 30), (x1 - 28, gy - 16),
                   (x1 - 56, gy - 16)], fill=(230, 120, 30))
        d.rectangle([x1 - 52, gy - 44, x1 - 32, gy - 30], fill=(245, 245, 245))
    elif kind == "mine":
        sky(box, (190, 170, 140), (240, 226, 196))
        d.polygon([(x0, gy), (x0 + w * .34, y0 + 16), (x0 + w * .62, gy)],
                  fill=(140, 112, 84))
        d.polygon([(x0 + w * .4, gy), (x0 + w * .74, y0 + 26), (x1, gy)],
                  fill=(116, 92, 70))
        d.polygon([(cx - 26, gy), (cx, gy - 40), (cx + 26, gy)], fill=(30, 28, 28))
        d.line([x0 + 22, gy - 8, cx - 30, gy - 34], fill=(80, 64, 48), width=4)
        d.line([x1 - 22, gy - 8, cx + 30, gy - 34], fill=(80, 64, 48), width=4)
        d.rectangle([x0, gy, x1, y1], fill=(104, 84, 62))
        flame(x0 + 34, gy - 4, 9)
        flame(x1 - 36, gy - 4, 9)
    elif kind == "bitcoin":
        sky(box, (26, 30, 52), (54, 60, 96))
        for gy2 in range(int(y0 + 14), int(y1 - 8), 18):
            d.line([x0 + 8, gy2, x1 - 8, gy2], fill=(90, 100, 140), width=1)
        pts = [(x0 + 14, y0 + 26), (x0 + w * .3, y0 + 34), (x0 + w * .48, y0 + 58),
               (x0 + w * .66, y0 + 50), (x1 - 16, gy - 8)]
        d.line(pts, fill=(240, 90, 70), width=4)
        d.ellipse([x0 + 16, y0 + 10, x0 + 62, y0 + 56], fill=(242, 169, 0))
        text(x0 + 39, y0 + 33, "B", BOLD(30), (255, 255, 255), "mm")
        text(x1 - 12, y0 + 12, "$50k", BOLD(14), (255, 220, 140), "ra")
        text(x1 - 12, gy - 22, "$41-45k", BOLD(14), (255, 160, 140), "ra")
    elif kind == "power":
        sky(box, (30, 36, 60), (84, 88, 110))
        for i in range(6):
            building(x0 + 8 + i * w / 6, gy, w / 7.5, 30 + (i * 19) % 38,
                     (38, 44, 58), win=(70, 76, 92))
        d.line([cx - 34, gy, cx, y0 + 14], fill=(210, 214, 220), width=4)
        d.line([cx + 34, gy, cx, y0 + 14], fill=(210, 214, 220), width=4)
        d.line([cx - 42, y0 + 30, cx + 42, y0 + 30], fill=(210, 214, 220), width=4)
        d.line([x0 + 6, y0 + 24, cx - 42, y0 + 30], fill=(170, 176, 186), width=2)
        d.line([cx + 42, y0 + 30, x1 - 6, y0 + 20], fill=(170, 176, 186), width=2)
        d.polygon([(cx + 8, y0 + 44), (cx - 8, y0 + 74), (cx + 2, y0 + 74),
                   (cx - 10, gy - 4), (cx + 14, y0 + 66), (cx + 3, y0 + 66)],
                  fill=(250, 205, 60))
        d.rectangle([x0, gy, x1, y1], fill=(26, 30, 40))
    elif kind == "forum":
        sky(box, (120, 180, 200), (238, 232, 205))
        d.rectangle([x0 + 24, gy - 52, x1 - 24, gy], fill=(232, 224, 205))
        d.pieslice([cx - 52, gy - 104, cx + 52, gy - 28], 180, 360, fill=TEAL2)
        d.line([cx, gy - 104, cx, gy - 118], fill=GOLD, width=3)
        d.ellipse([cx - 5, gy - 126, cx + 5, gy - 116], fill=GOLD)
        for i in range(6):
            bx = x0 + 36 + i * (w - 72) / 6
            d.rectangle([bx, gy - 44, bx + 10, gy], fill=(120, 140, 150))
        d.rectangle([x0, gy, x1, y1], fill=(96, 130, 110))
    elif kind == "tanker":
        sky(box, (240, 190, 150), (250, 226, 190))
        d.rectangle([x0, gy - 24, x1, y1], fill=(30, 104, 140))
        d.polygon([(x0 + 18, gy - 34), (x1 - 18, gy - 34), (x1 - 40, gy - 12),
                   (x0 + 40, gy - 12)], fill=(52, 60, 70))
        d.rectangle([x0 + 34, gy - 52, x1 - 70, gy - 34], fill=(150, 60, 44))
        d.rectangle([x1 - 62, gy - 74, x1 - 34, gy - 34], fill=(235, 232, 224))
        for fx in (.34, .48, .62):
            flame(x0 + w * fx, gy - 50, 12)
        for i in range(5):
            sx = cx - 40 + i * 20
            d.ellipse([sx, y0 + 8 + (i % 2) * 10, sx + 34, y0 + 32 + (i % 2) * 10],
                      fill=(70, 66, 64, 165))
    elif kind == "plant":
        sky(box, (150, 170, 190), (232, 230, 214))
        d.rectangle([x0 + 20, gy - 46, x0 + 92, gy], fill=(150, 156, 162))
        d.polygon([(cx + 6, gy), (cx + 22, gy - 78), (cx + 54, gy - 78),
                   (cx + 70, gy)], fill=(170, 176, 182))
        d.ellipse([cx + 12, gy - 88, cx + 64, gy - 72], fill=(240, 240, 240))
        flame(x0 + 56, gy - 44, 16)
        for i in range(5):
            sx = x0 + 34 + i * 18
            d.ellipse([sx, y0 + 10 + (i % 3) * 8, sx + 32, y0 + 34 + (i % 3) * 8],
                      fill=(88, 88, 92, 170))
        d.rectangle([x0, gy, x1, y1], fill=(110, 124, 104))
        text(x1 - 10, y0 + 10, "radiation\nnormal", BOLD(11), TEAL, "ra")
    elif kind == "podium":
        sky(box, (140, 190, 225), (240, 236, 218))
        d.rectangle([x0 + 26, gy - 66, x1 - 26, gy], fill=(248, 247, 242))
        d.polygon([(x0 + 18, gy - 66), (cx, gy - 92), (x1 - 18, gy - 66)],
                  fill=(226, 222, 210))
        for i in range(6):
            bx = x0 + 40 + i * (w - 80) / 6
            d.rectangle([bx, gy - 60, bx + 9, gy], fill=(210, 206, 194))
        d.polygon([(cx - 20, gy), (cx + 20, gy), (cx + 13, gy - 40),
                   (cx - 13, gy - 40)], fill=(70, 52, 40))
        d.ellipse([cx - 17, gy - 60, cx + 17, gy - 42], fill=(30, 52, 110))
        text(cx, gy - 51, "WH", BOLD(11), (255, 255, 255), "mm")
        d.rectangle([x0, gy, x1, y1], fill=(96, 140, 96))
    d.rectangle(box, outline=(60, 62, 60), width=1)


HEROES = [
    (1, "tunnel", "CHINA · DISASTER", "Fujian tunnel truck fire kills 26",
     "WHY IT MATTERS: among the day's deadliest incidents; "
     "tunnel safety in focus.",
     "Wire reports", "CONFIRMED"),
    (2, "ballot", "GAMBIA · ELECTION", "Gambia votes as Barrow seeks a third term",
     "WHY IT MATTERS: 1.15M voters, marble ballots and 7 candidates "
     "test a young democracy.",
     "Election officials", "CONFIRMED"),
    (3, "barrage", "UKRAINE · WAR", "Kyiv and Kaniv hit in overnight barrage",
     "WHY IT MATTERS: 123 drones and 25 cruise missiles; 4 killed. "
     "Kaniv dam hit is a CLAIM; traffic closed.",
     "Ukrainian officials", "CONFIRMED"),
]

CARDS = [
    (4, "intercept", "SAUDI ARABIA · AIR DEFENCE",
     "Houthi missile downed over Riyadh",
     "Third night; Farasan pier limited damage.", "Saudi / wire", "REPORTED"),
    (5, "fort", "UNITED STATES · MILITARY JUSTICE",
     "Fort Hood firing squad set 1pm CST",
     "Hasan scheduled; first since 1961. 2009 killed 13.",
     "US Army", "CONFIRMED"),
    (6, "jet", "HORMUZ · MILITARY",
     "US F-16 down near Hormuz off Oman",
     "Pilot ejected, rescued by drone boat. Cause disputed: CLAIM.",
     "US / Iran claims", "CLAIM"),
    (7, "mine", "PAKISTAN · ATTACK",
     "Reko Diq mine attack: 5 killed, hostages held",
     "About 24-30 hostages incl. foreigners; 950+ secured.",
     "Officials / wire", "REPORTED"),
    (8, "bitcoin", "MARKETS · CRYPTO",
     "Bitcoin below $50k in a $41-45k range",
     "Quantum and AI encryption fears cited intraday.",
     "Market reports", "REPORTED"),
    (9, "power", "UKRAINE · ENERGY",
     "All-day power cuts after grid strikes",
     "Outages follow attacks on the power network.",
     "Grid operator", "CONFIRMED"),
    (10, "forum", "QATAR · DIPLOMACY",
     "Doha Forum opens; Iran-US stalemate",
     "Araghchi among speakers.",
     "Forum / wire", "REPORTED"),
    (11, "tanker", "UAE · SHIPPING",
     "Tankers hit and on fire off Fujairah",
     "Incidents near Hormuz raise shipping risk.",
     "Maritime reports", "REPORTED"),
    (12, "plant", "RUSSIA · EXPLOSION",
     "Sarov explosion kills 5; radiation normal",
     "Blast reported 4-5 Dec; readings said normal.",
     "Russian reports", "REPORTED"),
    (13, "podium", "UNITED STATES · WHITE HOUSE",
     "Waltz named White House press secretary",
     "New face for the briefing room announced.",
     "White House / wire", "REPORTED"),
]

ALSO = [
    (14, "Qassem launches protest campaign", "Party / wire", "REPORTED"),
    (15, "Artex hackers claim; China denies", "Claim / denial", "CLAIM"),
    (16, "Bolton: 6 months prison (4 Dec)", "Court", "CONFIRMED"),
    (17, "US jobs -6,000 in November (4 Dec)", "Labour data", "CONFIRMED"),
    (18, "Tunisia migrant deaths: 23 (4 Dec)", "Wire", "REPORTED"),
    (19, "WATCH: Gambia marble-vote count", "Election desk", "WATCH"),
    (20, "WATCH: Kaniv dam claim, road shut", "Ukraine desk", "WATCH"),
    (21, "WATCH: Fujian tunnel inquiry", "China desk", "WATCH"),
    (22, "WATCH: Reko Diq hostage talks", "Pakistan desk", "WATCH"),
    (23, "WATCH: Hormuz F-16 cause inquiry", "Gulf desk", "WATCH"),
    (24, "WATCH: Fort Hood 1pm CST schedule", "US desk", "WATCH"),
    (25, "WATCH: Riyadh air-defence alerts", "Gulf desk", "WATCH"),
    (26, "WATCH: Fujairah tanker fires", "Maritime", "WATCH"),
    (27, "WATCH: Bitcoin $41-45k range holds?", "Markets", "WATCH"),
    (28, "WATCH: Ukraine grid repairs", "Energy desk", "WATCH"),
    (29, "WATCH: Doha Forum Iran-US signals", "Diplomacy", "WATCH"),
    (30, "WATCH: Sarov radiation readings", "Russia desk", "WATCH"),
    (31, "WATCH: Waltz briefing transition", "US desk", "WATCH"),
    (32, "WATCH: Hezbollah protest turnout", "Lebanon desk", "WATCH"),
    (33, "WATCH: Artex attribution dispute", "Cyber desk", "WATCH"),
    (34, "Farasan pier: limited damage", "Saudi / wire", "REPORTED"),
    (35, "Gambia: 7 candidates, marble ballots", "Election officials", "CONFIRMED"),
]

KPIS = [("26", "Fujian dead"), ("1.15M", "Gambia voters"), ("123", "drones overnight"),
        ("4", "Kyiv/Kaniv killed"), ("5 + ~30", "Reko Diq dead/hostages"),
        ("1961", "last US military execution"), ("3rd", "night over Riyadh")]


def card(x, y, w, h, item, hero=False):
    n, kind, kicker, head, deck, src, status = item
    d.rounded_rectangle([x, y, x + w, y + h], 8,
                        fill=(16, 50, 48) if hero else PAPER,
                        outline=(120, 118, 106), width=1)
    sh = 92 if hero else 40
    scene(kind, (x + 6, y + 6, x + w - 6, y + 6 + sh))
    num_badge(x + 10, y + 10, n, TEAL if hero else RED)
    ty = y + 12 + sh
    text(x + 10, ty, kicker, BOLD(10 if hero else 8.5), GOLD if hero else TEAL2)
    ty += 15 if hero else 12
    ty = block(x + 10, ty, head, SERIF(19 if hero else 13), w - 20,
               fill=(250, 246, 232) if hero else INK,
               leading=22 if hero else 15, max_lines=3 if hero else 2)
    ty = block(x + 10, ty + 2, deck, SANS(11.5 if hero else 9.5), w - 20,
               fill=(214, 232, 224) if hero else (52, 56, 56),
               leading=14 if hero else 11, max_lines=4 if hero else 2)
    pill(x + 10, y + h - 21, status)
    text(x + w - 10, y + h - 18, src, SANS(9.5),
         (190, 214, 206) if hero else MUTED, "ra")


# ---- masthead (teal) ----
d.rectangle([0, 0, W, 90], fill=TEAL)
d.rectangle([0, 86, W, 90], fill=GOLD)
text(22, 12, "WORLD BRIEFING", SERIF(40), (250, 246, 232))
text(24, 60, "35 STORIES · 13 PICTURED · EVERY NUMBER SOURCED", BOLD(12),
     (190, 226, 214))
text(W - 22, 10, "Saturday", SERIF(30), GOLD, "ra")
text(W - 22, 46, "5 December 2026", SERIF(30), (250, 246, 232), "ra")

# ---- ticker (red) ----
d.rectangle([0, 90, W, 118], fill=RED)
text(14, 97, "LIVE", BOLD(13), (255, 255, 255))
ticker = ("Fujian fire kills 26  •  Gambia votes, Barrow seeks 3rd term  •  "
          "123 drones over Kyiv/Kaniv  •  Bitcoin $41-45k  •  Fort Hood 1pm CST")
text(62, 98, ticker, BOLD(12), (255, 240, 230))

# ---- KPI strip ----
kx, kw = 14, (W - 28 - 6 * 6) / 7
for i, (val, lab) in enumerate(KPIS):
    x = kx + i * (kw + 6)
    d.rounded_rectangle([x, 124, x + kw, 172], 7, fill=TEAL,
                        outline=GOLD, width=1)
    text(x + kw / 2, 128, val, BOLD(21), GOLD if i % 2 == 0 else (250, 246, 232), "ma")
    block(x + 6, 152, lab, BOLD(8.5), kw - 12, fill=(190, 226, 214),
          leading=10, max_lines=2)

# ---- heroes ----
hw = (W - 28 - 16) / 3
for i, item in enumerate(HEROES):
    card(14 + i * (hw + 8), 178, hw, 218, item, hero=True)

# ---- 10 pictured cards, 5 x 2 ----
cw = (W - 28 - 32) / 5
for i, item in enumerate(CARDS):
    card(14 + (i % 5) * (cw + 8), 404 + (i // 5) * 146, cw, 140, item)

# ---- bottom: map left, ALSO dark right ----
by, bh = 698, 254
d.rounded_rectangle([14, by, 522, by + bh], 8, fill=(52, 96, 110),
                    outline=(120, 118, 106), width=1)
text(26, by + 8, "WHERE IT HAPPENED", BOLD(13), GOLD)
text(510, by + 9, "pins = story numbers", SANS(10), (210, 230, 232), "ra")
mx0, my0, mx1, my1 = 24, by + 34, 512, by + bh - 12
d.rectangle([mx0, my0, mx1, my1], fill=(96, 150, 175))
for gy2 in range(int(my0), int(my1), 36):
    d.line([mx0, gy2, mx1, gy2], fill=(255, 255, 255, 90), width=1)
for gx2 in range(int(mx0), int(mx1), 44):
    d.line([gx2, my0, gx2, my1], fill=(255, 255, 255, 90), width=1)


def land(pts, col=(150, 176, 128)):
    d.polygon([(mx0 + px * (mx1 - mx0), my0 + py * (my1 - my0)) for px, py in pts],
              fill=col, outline=(104, 130, 96))


land([(0.03, 0.18), (0.20, 0.08), (0.30, 0.16), (0.28, 0.34), (0.20, 0.44),
      (0.13, 0.40), (0.06, 0.34)])                                    # N America
land([(0.20, 0.50), (0.29, 0.52), (0.30, 0.72), (0.24, 0.94), (0.19, 0.78),
      (0.17, 0.60)])                                                  # S America
land([(0.44, 0.16), (0.55, 0.10), (0.58, 0.24), (0.52, 0.34), (0.45, 0.32)])
land([(0.45, 0.38), (0.58, 0.36), (0.62, 0.52), (0.56, 0.80), (0.49, 0.84),
      (0.44, 0.60)], (176, 186, 128))                                 # Africa
land([(0.58, 0.12), (0.86, 0.08), (0.96, 0.22), (0.90, 0.42), (0.78, 0.52),
      (0.70, 0.44), (0.64, 0.58), (0.60, 0.40), (0.57, 0.26)],
     (158, 182, 132))                                                 # Asia
land([(0.82, 0.68), (0.95, 0.66), (0.96, 0.82), (0.85, 0.86)], (186, 176, 128))

PINS = {1: (0.85, 0.35), 2: (0.448, 0.47), 3: (0.56, 0.21), 4: (0.605, 0.41),
        5: (0.185, 0.30), 6: (0.66, 0.38), 7: (0.695, 0.32), 9: (0.54, 0.27),
        10: (0.635, 0.46), 11: (0.675, 0.45), 12: (0.63, 0.17), 13: (0.255, 0.27),
        14: (0.585, 0.33), 15: (0.81, 0.44)}
for n, (px, py) in PINS.items():
    x, y = mx0 + px * (mx1 - mx0), my0 + py * (my1 - my0)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=RED,
              outline=(255, 255, 255), width=2)
    text(x, y, str(n), BOLD(10), (255, 255, 255), "mm")

d.rounded_rectangle([530, by, 1010, by + bh], 8, fill=(58, 42, 52))
text(544, by + 8, "ALSO TODAY · 14-35", BOLD(14), GOLD)
text(996, by + 10, "numbered briefs", SANS(10), (170, 190, 196), "ra")
for i, (n, head, src, status) in enumerate(ALSO):
    col, row = divmod(i, 11)
    x = 544 + col * 238
    y = by + 34 + row * 19.4
    d.ellipse([x, y, x + 17, y + 17], fill=TEAL2)
    text(x + 8.5, y + 8.5, str(n), BOLD(9), (255, 255, 255), "mm")
    lines = wrap(head, BOLD(9.5), 214)
    text(x + 21, y - 1, lines[0], BOLD(9.5), (246, 242, 230))
    text(x + 21, y + 10, src + " · " + status, SANS(7.5), (160, 182, 188))

# ---- DATE CHECK + footer ----
fy = 960
d.rounded_rectangle([14, fy, 640, 1010], 7, fill=(255, 246, 214),
                    outline=GOLD, width=2)
text(26, fy + 6, "DATE CHECK", BOLD(12), RED)
block(118, fy + 5,
      "Bolton, US jobs and Tunisia are 4 Dec finals — kept out of the leads.",
      SANS(11.5), 510, leading=14, max_lines=1)
block(118, fy + 24,
      "Hormuz cause and the Kaniv dam hit are CLAIMs, not confirmed facts.",
      SANS(11.5), 510, leading=14, max_lines=1)
block(654, fy + 4,
      "Sources: wire reports, officials and market data named on each card. "
      "Pills mark CONFIRMED / REPORTED / CLAIM / WATCH.",
      SANS(10.5), 356, fill=MUTED, leading=13, max_lines=3)
text(1010, 1002, "5 Dec 2026 · World Briefing", BOLD(9), TEAL, "ra")

if __name__ == "__main__":
    img.save("entry.png")
    print("entry.png", img.size)
