"""Karna gives away his armour: do not remove your stop-loss once the trade is on. Lesson 43 (the stop was the plan).

Episode as in the Vana Parva: born with armour and earrings, warned by Surya, asked by Indra dressed as a Brahmin.
Told with respect: his gift is generosity, and the closing line says so.
"""
import numpy as np
import skia

from bd import story as _story
from bd.story import *  # noqa: F401,F403

F = _story.load("story-02-abhimanyu-exit")                  # figures and the battlefield
GOLD, FIRE, DARK = F.GOLD, F.FIRE, F.DARK
SKIN = 0xFF9A5F3C

META = {
    "id": "story-03-karna-armour",
    "lesson": "43-averaging-down",
    "title": "Karna's armour and your stop-loss",
    "caption": "Karna was born with armour no weapon could break. He gave it away, because someone asked.\n\n"
               "Your stop-loss is your armour. Most traders set one. Then the trade goes wrong, and they remove it.\n\n"
               "Example with assumed numbers: 50 shares bought at ₹200, stop at ₹180.\n\n"
               "• Stop kept: loss of ₹1,000\n"
               "• Stop removed, price falls to ₹120: loss of ₹4,000, four times as much\n\n"
               "Karna gave his armour out of generosity. We give up ours out of hope.\n\n"
               "(Example numbers, not market data. A price gap can make a real loss bigger than planned.)\n\n"
               "What makes traders remove a stop: hope, ego or fear? One word in the comments.",
    "hashtags": ["#mahabharata", "#karna", "#stoploss", "#riskmanagement", "#tradingpsychology"],
    "speed": 1.03,
    "keys": ["Karna", "armour", "away", "Indra", "stop-loss", "remove", "hope", "generosity", "without", "fell"],
}
QTY, ENTRY, STOP, LOW = 50, 200, 180, 120


def title(c, s, y, size, colour=INK, a=1.0):
    """Big text with a dark outline, readable on the bright sky."""
    if a <= 0:
        return
    f = font("bold", size)
    x = 540 - f.measureText(s) / 2
    c.drawString(s, x, y + 6, f, paint(0xFF1A0A1E, .6 * a, blur=16))
    c.drawString(s, x, y, f, paint(0xFF2A1026, .92 * a, stroke=size * .17))
    c.drawString(s, x, y, f, paint(colour, a))


# ---------------------------------------------------------------- figures ---
def armour(c, x, wy, s, t, a=1.0, glowing=1.0):
    """The golden kavach. (x, wy) = waist of the wearer."""
    if a <= 0:
        return
    glow(c, x, wy - 48 * s, 130 * s, GOLD, .55 * a * glowing * (.9 + .1 * np.sin(t * 3)))
    p = smooth_path([(x - 25 * s, wy + 3 * s), (x - 30 * s, wy - 40 * s), (x - 40 * s, wy - 80 * s), (x - 20 * s, wy - 92 * s), (x, wy - 84 * s),
                     (x + 20 * s, wy - 92 * s), (x + 38 * s, wy - 79 * s), (x + 31 * s, wy - 40 * s), (x + 25 * s, wy + 3 * s), (x, wy + 12 * s)])
    g = skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear([(x - 40 * s, wy - 90 * s), (x + 40 * s, wy + 10 * s)],
                   [col(0xFFFFF0B8), col(0xFFF0A92E), col(0xFFA85E12)], [0, .5, 1]))
    c.drawPath(p, g)
    c.save()
    c.clipPath(p, True)
    for r in range(11):                                     # overlapping scales
        for k in range(-4, 5):
            cx, cy = x + (k + .5 * (r % 2)) * 11 * s, wy - 92 * s + r * 10 * s
            c.drawArc(skia.Rect.MakeXYWH(cx - 6.5 * s, cy - 7 * s, 13 * s, 14 * s), 0, 180, False, paint(0xFF7A3E0C, .55 * a, stroke=1.5 * s))
    c.restore()
    c.drawPath(p, paint(0xFFFFF3C8, .95 * a, stroke=2.6 * s))
    ex, ey = x, wy - 52 * s                                 # sun emblem of his father
    for i in range(12):
        an = i * np.pi / 6 + t * .25
        c.drawLine(ex + 11 * s * np.cos(an), ey + 11 * s * np.sin(an), ex + 17 * s * np.cos(an), ey + 17 * s * np.sin(an), paint(0xFFFFF7DC, a, stroke=2.4 * s))
    c.drawCircle(ex, ey, 9.5 * s, paint(0xFFFFF7DC, a))
    c.drawCircle(ex, ey, 6 * s, paint(0xFFE2632B, a))
    for sd in (-1, 1):
        q = smooth_path([(x + sd * 24 * s, wy - 90 * s), (x + sd * 42 * s, wy - 88 * s), (x + sd * 51 * s, wy - 72 * s), (x + sd * 46 * s, wy - 60 * s), (x + sd * 31 * s, wy - 68 * s)])
        c.drawPath(q, paint(0xFFE39A26, a))
        c.drawPath(q, paint(0xFFFFF3C8, .9 * a, stroke=2.2 * s))


def karna(c, x, wy, s, t, arm_a=1.0, hands=None, legs=True, bow=True, cloth=0xFFD9582B):
    """Karna facing right. hands = (front, back) targets; arm_a = how much of the armour he still wears."""
    if legs:
        for sd in (-1, 1):
            fx, fy = x + sd * 30 * s, wy + 122 * s
            limb(c, [(x + sd * 12 * s, wy + 6 * s), (x + sd * 23 * s, wy + 64 * s), (fx, fy)], [16 * s, 12 * s, 8 * s], paint(SKIN))
            c.drawPath(smooth_path([(fx - 10 * s, fy - 3 * s), (fx + 9 * s, fy - 3 * s), (fx + 30 * s, fy + 8 * s), (fx + 27 * s, fy + 13 * s), (fx - 11 * s, fy + 12 * s)]), paint(SKIN))
            c.drawCircle(fx, fy - 6 * s, 9 * s, paint(GOLD, .95, stroke=3.6 * s))
    F.dhoti(c, x, wy, s, cloth, t, stride=.18, h=96)
    hf, hb = hands or ((x + 58 * s, wy - 24 * s), (x - 46 * s, wy + 4 * s))
    F.arm(c, [(x - 30 * s, wy - 78 * s), ((x - 30 * s + hb[0]) / 2 - 10 * s, (wy - 78 * s + hb[1]) / 2 + 10 * s), hb], s, SKIN)
    if bow and not hands:
        bx = hf[0] + 3 * s
        pts = [(bx - 20 * s, wy - 168 * s), (bx - 4 * s, wy - 132 * s), (bx + 9 * s, wy - 80 * s), (bx, wy - 24 * s), (bx + 9 * s, wy + 32 * s), (bx - 4 * s, wy + 84 * s), (bx - 20 * s, wy + 118 * s)]
        c.drawLine(*pts[0], *pts[-1], paint(0xFFFFF0CF, .7, stroke=1.8 * s))
        c.drawPath(smooth_path(pts, False), paint(0xFF5F2F12, stroke=9 * s))
        c.drawPath(smooth_path(pts, False), paint(GOLD, .95, stroke=4 * s))
    F.torso(c, x, wy, s, SKIN)
    armour(c, x, wy, s, t, arm_a)
    F.arm(c, [(x + 27 * s, wy - 78 * s), ((x + 27 * s + hf[0]) / 2 + 9 * s, (wy - 78 * s + hf[1]) / 2 + 12 * s), hf], s, SKIN)
    F.head(c, x + 4 * s, wy - 118 * s, s, SKIN)
    F.crown(c, x + 3 * s, wy - 139 * s, s)
    if arm_a > 0:                                           # the divine earring
        glow(c, x - 2 * s, wy - 108 * s, 34 * s, 0xFFFFE08A, .9 * arm_a)
        c.drawCircle(x - 2 * s, wy - 108 * s, 6.5 * s, paint(0xFFFFF0B8, arm_a, stroke=3.4 * s))


def brahmin(c, x, wy, s, t, a=1.0):
    """An old ascetic facing left: white cloth, topknot, beard, staff, one open hand."""
    c.saveLayerAlpha(None, int(255 * a))
    c.translate(x, 0)
    c.scale(-1, 1)
    skin, white = 0xFFA97450, 0xFFE9DCC6
    for sd in (-1, 1):
        limb(c, [(sd * 9 * s, wy + 6 * s), (sd * 14 * s, wy + 64 * s), (sd * 18 * s, wy + 122 * s)], [12 * s, 8 * s, 6 * s], paint(skin))
        c.drawPath(smooth_path([(sd * 18 * s - 8 * s, wy + 120 * s), (sd * 18 * s + 10 * s, wy + 120 * s), (sd * 18 * s + 26 * s, wy + 131 * s), (sd * 18 * s - 8 * s, wy + 134 * s)]), paint(0xFF5B3A22))
    sx = 74 * s
    c.drawLine(sx, wy - 128 * s, sx + 8 * s, wy + 132 * s, paint(0xFF5B3A22, stroke=6.5 * s))
    b = smooth_path([(-26 * s, wy + 84 * s), (-28 * s, wy), (-34 * s, wy - 46 * s), (-22 * s, wy - 78 * s), (6 * s, wy - 90 * s), (30 * s, wy - 76 * s), (30 * s, wy - 30 * s), (30 * s, wy + 84 * s), (0, wy + 92 * s)])
    c.drawPath(b, paint(white))
    c.save()
    c.clipPath(b, True)
    for i in range(6):
        c.drawPath(smooth_path([((-30 + i * 11) * s, wy - 90 * s), ((-22 + i * 11) * s, wy - 20 * s), ((-30 + i * 13) * s, wy + 92 * s)], False), paint(0xFF9C8568, .5, stroke=2.4 * s))
    c.drawPath(smooth_path([(-20 * s, wy - 84 * s), (4 * s, wy - 46 * s), (32 * s, wy - 14 * s)], False), paint(0xFFD9782B, .95, stroke=13 * s))
    c.restore()
    F.rim(c, b, GOLD, 3 * s, .8)
    limb(c, [(20 * s, wy - 66 * s), (44 * s, wy - 30 * s), (sx + 2 * s, wy - 56 * s)], [9 * s, 7 * s, 6 * s], paint(skin))
    hx, hy = 8 * s, wy - 110 * s
    c.drawCircle(hx - 14 * s, hy - 24 * s, 9 * s, paint(0xFFD8D2C6))
    c.drawPath(smooth_path([(hx - 24 * s, hy - 4 * s), (hx - 16 * s, hy - 22 * s), (hx + 4 * s, hy - 24 * s), (hx + 8 * s, hy - 12 * s), (hx - 8 * s, hy + 8 * s)]), paint(0xFFD8D2C6))
    f = smooth_path([(hx - 14 * s, hy - 12 * s), (hx + 2 * s, hy - 20 * s), (hx + 17 * s, hy - 13 * s), (hx + 19 * s, hy - 3 * s), (hx + 26 * s, hy + 6 * s), (hx + 19 * s, hy + 10 * s), (hx + 14 * s, hy + 22 * s), (hx - 8 * s, hy + 18 * s)])
    c.drawPath(f, paint(skin))
    c.drawPath(smooth_path([(hx + 20 * s, hy + 11 * s), (hx + 23 * s, hy + 30 * s), (hx + 14 * s, hy + 58 * s), (hx + 2 * s, hy + 34 * s), (hx - 8 * s, hy + 12 * s), (hx + 6 * s, hy + 12 * s)]), paint(0xFFEDE8DC))
    c.drawLine(hx + 9 * s, hy - 2 * s, hx + 16 * s, hy - 1 * s, paint(DARK, .9, stroke=2.4 * s))
    c.drawLine(hx + 8 * s, hy - 9 * s, hx + 18 * s, hy - 8 * s, paint(0xFFEDE8DC, stroke=3 * s))
    c.restore()


# ------------------------------------------------------------------ places ---
def river(c, t, dusk=0.0, sun=(540, 800), hz=1120, r=150):
    """The Ganga at first light. dusk drains the gold out of the sky."""
    vgrad(c, [(0, mix(0xFF2B2350, 0xFF0D0E1C, dusk)), (.45, mix(0xFFB4506A, 0xFF2B2440, dusk)), (.8, mix(0xFFFFA04D, 0xFF5A3A4A, dusk)), (1, mix(0xFFFFDE95, 0xFF8A5A50, dusk))], 0, hz + 6)
    glow(c, *sun, 700, mix(GOLD, 0xFF8A5A60, dusk), .75 - .4 * dusk)
    c.save()
    c.translate(*sun)
    for i in range(18):                                     # slow sun rays
        c.save()
        c.rotate(i * 20 + t * 3)
        q = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeLinear([(0, r), (0, 900)], [col(0xFFFFE2A0, .17 * (1 - dusk)), col(0xFFFFE2A0, 0)]))
        p = skia.Path()
        p.addPoly([(-14, r), (14, r), (74, 900), (-74, 900)], True)
        c.drawPath(p, q)
        c.restore()
    c.restore()
    c.drawCircle(*sun, r, paint(mix(0xFFFFF4D0, 0xFFC98B78, dusk)))
    for i, (k, h) in enumerate(((0xFF7E3E58, 74), (0xFF4A2442, 40))):
        pts = [(x, hz - h * (.55 + .45 * np.sin(x * .006 + i * 2.4))) for x in range(-60, W + 120, 60)]
        c.drawPath(smooth_path([(-90, hz + 30)] + pts + [(W + 120, hz + 30)]), paint(mix(k, 0xFF15121F, dusk * .8)))
    vgrad(c, [(0, mix(0xFFE08A55, 0xFF4B3442, dusk)), (.3, mix(0xFF6B3350, 0xFF1E1828, dusk)), (1, 0xFF0B0814)], hz, H)
    rr = np.random.default_rng(3)
    for _ in range(95):
        gy = rr.uniform(0, 1) ** 1.3
        x, y = sun[0] + rr.normal(0, 120 + 420 * gy), hz + 8 + gy * 620
        c.drawLine(x - 30 - 30 * gy, y, x + 30 + 40 * gy, y, paint(0xFFFFD998, (.5 - .35 * dusk) * abs(np.sin(t * 1.5 + x)) * (1 - .6 * gy), stroke=3 + 3 * gy, blur=1.5))


def bank(c, y=1215, dusk=0.0):
    c.drawPath(smooth_path([(-90, H + 90), (-90, y + 8), (200, y - 6), (540, y + 6), (880, y - 8), (W + 90, y + 6), (W + 90, H + 90)]), paint(mix(0xFF3A1B22, 0xFF120C14, dusk)))
    c.drawPath(smooth_path([(-90, y + 8), (200, y - 6), (540, y + 6), (880, y - 8), (W + 90, y + 6)], False), paint(mix(0xFFFFC27A, 0xFF7A5A60, dusk), .7, stroke=4, blur=1.5))


def in_river(c, t, arm_a=1.0, s=2.15):
    """Karna standing in the water with the sun behind his head."""
    wy = 1158
    river(c, t, sun=(540, wy - 118 * s), r=175)
    karna(c, 530, wy, s, t, arm_a, legs=False)
    y0 = 1262
    for o, k, a in ((0, 0xFF7A3B4E, .84), (46, 0xFF3C2036, .9), (110, 0xFF170E1C, .95)):
        pts = [(x, y0 + o + 7 * np.sin(x * .013 + t * 1.7 + o)) for x in range(-60, W + 120, 60)]
        c.drawPath(smooth_path([(-90, H + 90)] + pts + [(W + 120, H + 90)]), paint(k, a))
        c.drawPath(smooth_path(pts, False), paint(0xFFFFD08A, .55, stroke=4, blur=2))
    particles(c, t, 40, 8, GOLD, vx=6, vy=-22, a=.5)


# ------------------------------------------------------------------- beats ---
def hook(c, t, u, b):
    in_river(c, t)
    vignette(c, .5)
    title(c, "Born unbreakable.", 545, 97)
    title(c, "He gave it away.", 658, 97, 0xFFFFC94D)


def asked(c, t, u, b):
    """A poor Brahmin comes; the shadow on the sky shows who he is."""
    river(c, t, sun=(330, 760), hz=1120, r=120)
    q = smooth(ramp(t, b.cue(2) - .1, .7))
    if q:                                                   # Indra: crowned shape with the thunderbolt
        tint = skia.Paint(Alphaf=.8 * q, ColorFilter=skia.ColorFilters.Blend(0xFF35246B, skia.BlendMode.kSrcIn))
        c.saveLayer(None, tint)
        c.translate(770, 0)
        c.scale(-1, 1)
        z, wy = 2.9, 1010
        F.dhoti(c, 0, wy, z, GOLD, t, stride=.1)
        F.arm(c, [(28 * z, wy - 78 * z), (66 * z, wy - 112 * z), (70 * z, wy - 160 * z)], z, SKIN)
        F.arm(c, [(-30 * z, wy - 78 * z), (-58 * z, wy - 38 * z), (-30 * z, wy - 4 * z)], z, SKIN)
        F.torso(c, 0, wy, z * 1.06, SKIN)
        F.head(c, 4 * z, wy - 122 * z, z, SKIN)
        F.crown(c, 3 * z, wy - 143 * z, z)
        for sd in (-1, 1):                                  # vajra
            c.drawPath(smooth_path([(64 * z, wy - 165 * z), (70 * z + sd * 26 * z, wy - 165 * z - 15 * z), (70 * z + sd * 46 * z, wy - 165 * z), (70 * z + sd * 26 * z, wy - 165 * z + 15 * z)]), paint(GOLD))
        c.restore()
        glow(c, 567, 532, 190, 0xFFB9A8FF, .75 * q)
        for i in range(2):                                  # lightning
            e = (t * 1.3 + i * .5) % 1
            if e < .22:
                pts = [(620 + i * 330, 240), (590 + i * 330, 330), (640 + i * 320, 380), (600 + i * 330, 480)]
                p = skia.Path()
                p.addPoly(pts, False)
                c.drawPath(p, paint(0xFFD8D0FF, .9 * q * (1 - e / .22), stroke=6, blur=3))
    bank(c)
    karna(c, 320, 1085, 1.42, t, hands=((410, 1040), (262, 1092)))
    brahmin(c, lerp(980, 720, out(ramp(t, 0, 1.5))), 1090, 1.34, t)
    vignette(c, .5)
    a = 1 - ramp(t, b.cue(2) - .35, .3)
    title(c, "A poor man asked for it.", 340, 76, INK, out(ramp(t, .2, .35)) * a)
    title(c, "It was Indra.", 340, 100, 0xFFD6CCFF, q)


def give(c, t, u, b):
    """The armour leaves his body and the light leaves the sky."""
    k = b.cue(1) + .55
    q = smooth(ramp(t, k, 1.5))
    river(c, t + 5, dusk=q, sun=(330, 760), hz=1120, r=120)
    bank(c, dusk=q)
    f = np.exp(-max(0, t - k) * 5) if t > k else 0
    hx, hy = lerp(320, 470, q), lerp(1085, 1068, q)
    karna(c, 320, 1085, 1.42, t, 1 - ramp(t, k, .25), hands=((lerp(400, 440, q), lerp(1040, 1020, q)), (lerp(262, 400, q), lerp(1092, 1032, q))), bow=False)
    brahmin(c, 720, 1090, 1.34, t)
    if t > k:
        armour(c, lerp(hx, 585, smooth(ramp(t, k + 1.5, .8))), hy + 6 * np.sin(t * 2), 1.42 * lerp(1, .82, q), t, 1, 1.5)
    if f > .02:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFFFFF0C0, .75 * f))
    vignette(c, .45 + .2 * q)
    title(c, "He knew. He still gave it.", 340, 74, INK, out(ramp(t, .15, .35)))


def fall_(c, t, u, b):
    """Kurukshetra, the wheel stuck in the earth, no armour."""
    k = b.cue(1) + .1
    w = smooth(ramp(t, k, .9))
    F.field(c, t * .4, sun=(700, 790), calm=0, speed=0)
    c.save()                                                # chariot tipped over its sunken wheel
    c.translate(262, 1050)
    c.rotate(-9)
    z = 1.35
    c.drawLine(120 * z, 14 * z, 330 * z, 74 * z, paint(0xFF5A3018, stroke=15))
    c.drawLine(-112 * z, 0, -126 * z, -300 * z, paint(0xFF6A3B1D, stroke=10))
    fl = [(-126 * z, -298 * z), (-166 * z, -286 * z), (-186 * z, -236 * z), (-160 * z, -214 * z), (-122 * z, -226 * z)]
    c.drawPath(smooth_path(fl), paint(0xFFD9A02B))
    c.drawPath(smooth_path(fl), paint(GOLD, .8, stroke=4))
    car = smooth_path([(-150 * z, -96 * z), (-128 * z, -34 * z), (-20 * z, -30 * z), (96 * z, -30 * z), (150 * z, -78 * z), (168 * z, -70 * z), (138 * z, 22 * z), (40 * z, 40 * z), (-100 * z, 36 * z), (-152 * z, 2 * z)])
    c.drawPath(car, paint(0xFF6B2A1C))
    F.rim(c, car, GOLD, 8)
    for i in range(7):
        c.drawCircle((-100 + i * 33) * z, 4 * z, 10, paint(GOLD, .9))
    c.restore()
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1186))
    F.wheel(c, 262, 1136, 118, .4)
    c.restore()
    c.drawPath(smooth_path([(92, 1196), (150, 1168), (262, 1178), (370, 1166), (436, 1196), (262, 1222)]), paint(0xFF2A1310))
    c.saveLayerAlpha(None, int(255 * (1 - .9 * w)))
    karna(c, 650, 1052, 1.5, t, 0.0)
    c.restore()
    r = np.random.default_rng(9)
    for i in range(7):                                      # arrows out of the light
        e = ramp(t, .25 + i * .22, .55)
        if 0 < e < 1:
            x, y = lerp(1180, 200, e), 560 + r.uniform(-60, 320) + 150 * e
            c.drawLine(x, y, x + 120, y - 18, paint(0xFFFFE7B8, .9, stroke=5))
            c.drawLine(x + 110, y - 17, x + 260, y - 39, paint(GOLD, .35, stroke=4, blur=3))
    if w:                                                   # he returns to the light of his father
        glow(c, 650, 900, 560, 0xFFFFE9B0, .9 * np.sin(np.pi * clamp(w * .8 + .1)))
        rr = np.random.default_rng(4)
        for _ in range(90):
            e = clamp((t - k) * .55 - rr.uniform(0, .4))
            if e > 0:
                x0, y0 = 650 + rr.normal(0, 60), rr.uniform(720, 1180)
                c.drawCircle(lerp(x0, 700, e), lerp(y0, 790, e ** 1.3), rr.uniform(2, 6), paint(0xFFFFF0C0, .9 * (1 - e), blur=1.5))
    vignette(c, .55)
    text(c, "No armour.", 540, 340, 100, mix(INK, RED, w), a=out(ramp(t, .15, .3)), shadow=18)


# the chart: one glowing price line and a golden armour line under it
PTS = [(0, 196), (1, 203), (2, 198), (3, 200), (4, 207), (5, 199), (6, 193), (7, 196), (8, 187), (9, 184)]
DROP = [(9, 184), (9.7, 179), (10.4, 168), (11, 172), (11.8, 152), (12.5, 156), (13.4, 134), (14, 138), (15, 120)]
PX = lambda i: 90 + i * 60
PY = lambda p: 560 + (210 - p) * 6.6


def line(c, pts, colour):
    p = [(PX(i), PY(v)) for i, v in pts]
    if len(p) < 2:
        return p[-1]
    path = smooth_path(p, False)
    c.drawPath(path, paint(colour, .4, stroke=20, blur=12))
    c.drawPath(path, paint(colour, stroke=7))
    return p[-1]


def part(pts, q):
    (e, rest) = F.along(pts, q)
    return rest


def shieldline(c, t, a=1.0, broken=0.0):
    """The stop drawn as a strip of the same golden scales as the armour."""
    y, r = PY(STOP), np.random.default_rng(6)
    if broken < 1:
        glow(c, 540, y, 420, GOLD, .22 * a * (1 - broken))
    for i in range(24):
        x = 70 + i * 41
        dx, dy, ro = r.uniform(-60, 60) * broken, (r.uniform(40, 420)) * broken ** 1.6, r.uniform(-200, 200) * broken
        q = clamp(a * 30 - i) * (1 - broken) ** .7
        if q <= 0:
            continue
        c.save()
        c.translate(x + dx, y + dy)
        c.rotate(ro)
        c.drawPath(smooth_path([(-20, -12), (0, -16), (20, -12), (17, 10), (0, 22), (-17, 10)]), paint(mix(0xFFF0A92E, 0xFFFFE9A8, .5 + .5 * np.sin(t * 3 - i * .5)), q))
        c.drawPath(smooth_path([(-20, -12), (0, -16), (20, -12), (17, 10), (0, 22), (-17, 10)]), paint(0xFF7A3E0C, .8 * q, stroke=2.5))
        c.restore()


def setup(c, t, u, b):
    grid_bg(c, t, GOLD, .08)
    q = ramp(t, .1, b.dur - .7)
    e = line(c, part(PTS[:8], smooth(q)), GREEN)
    shieldline(c, t, ramp(t, .35, .9))
    glow(c, *e, 70, GREEN, .8)
    c.drawCircle(*e, 11, paint(0xFFEFFFF7))
    text(c, "Your stop-loss is your armour", 540, 330, 62, AMBER, a=out(ramp(t, .1, .35)), shadow=14)
    text(c, "Example: 50 shares bought at ₹200", 540, 410, 42, MUTED, "medium", out(ramp(t, .3, .35)))
    text(c, "Stop ₹180: most you plan to lose is ₹1,000", 540, PY(STOP) + 84, 42, GOLD, "medium", out(ramp(t, b.cue(1) - .2, .4)), shadow=10)
    vignette(c, .4)


def tempt(c, t, u, b):
    k = b.end(1) - .25                                      # the moment the stop is removed
    br = ramp(t, k, 1.1)
    grid_bg(c, t, mix(GOLD, RED, br), .08 + .1 * br)
    e = line(c, part(PTS, lerp(.78, 1, smooth(ramp(t, 0, k)))), mix(GREEN, RED, ramp(t, .3, 1)))
    shieldline(c, t, 1, br)
    glow(c, *e, 80, RED, .8)
    c.drawCircle(*e, 11, paint(0xFFFFEDEA))
    q = out(ramp(t, b.cue(1) - .1, .35))
    if q:
        r = skia.Rect.MakeXYWH(150, 905 + 40 * (1 - q), 780, 300)
        c.drawRoundRect(r, 34, 34, paint(0xFF18202E, .97 * q))
        c.drawRoundRect(r, 34, 34, paint(0xFF5D6C86, .8 * q, stroke=3))
        text(c, "Remove stop-loss?", 540, 995 + 40 * (1 - q), 60, INK, a=q)
        pr = ramp(t, k - .12, .12) * (1 - ramp(t, k + .05, .2))
        for i, (s, kk) in enumerate((("Keep", 0xFF39465C), ("Remove", RED))):
            rr = skia.Rect.MakeXYWH(190 + i * 360, 1050 + 40 * (1 - q), 340, 112)
            if i:
                rr.inset(10 * pr, 6 * pr)
            c.drawRoundRect(rr, 26, 26, paint(kk, q))
            text(c, s, rr.centerX(), 1124 + 40 * (1 - q), 50, INK, a=q)
        fx, fy = lerp(860, 745, smooth(ramp(t, k - .8, .6))), lerp(1330, 1150, smooth(ramp(t, k - .8, .6)))
        fa = ramp(t, k - .9, .2)
        c.drawCircle(fx, fy, 34 - 8 * pr, paint(0xFFFFFFFF, .35 * fa))
        c.drawCircle(fx, fy, 34 - 8 * pr, paint(0xFFFFFFFF, .95 * fa, stroke=5))
    text(c, "\"Just this once...\"", 540, 360, 84, INK, a=out(ramp(t, b.cue(1) - .1, .35)), shadow=14)
    vignette(c, .45)


def plunge(c, t, u, b):
    q = ramp(t, .1, b.end(0) - .6)
    grid_bg(c, t, RED, .1 + .22 * q)
    line(c, PTS, mix(RED, 0xFF3A2028, .35))
    pts = part(DROP, q ** 1.25)
    e = line(c, pts, RED)
    c.drawLine(70, PY(STOP), 1010, PY(STOP), skia.Paint(AntiAlias=True, Color=col(GOLD, .55), StrokeWidth=3, Style=skia.Paint.kStroke_Style,
                                                       PathEffect=skia.DashPathEffect.Make([10, 16], 0)))
    text(c, "Stop was here: -₹1,000", 90, PY(STOP) - 22, 38, GOLD, "medium", .95, "left", shadow=8)
    glow(c, *e, 90, RED, .9)
    c.drawCircle(*e, 12, paint(0xFFFFEDEA))
    loss = max(0, (ENTRY - pts[-1][1]) * QTY)
    text(c, f"Loss  ₹{loss:,.0f}", 540, 390, 124, RED, shadow=18)
    z = out(ramp(t, b.end(0) - .35, .3))
    if z:
        text(c, "4x", 250, 1190, 210, RED, a=z, shadow=22)
    vignette(c, .45)


def moral(c, t, u, b):
    """His reason was noble. Ours is not."""
    in_river(c, t + 12, ramp(t, b.cue(1) + .3, .9))
    vignette(c, .5)
    q = out(ramp(t, .1, .35)) * (1 - ramp(t, b.cue(1) - .1, .25))
    title(c, "He gave from generosity.", 400, 76, INK, q)
    q = out(ramp(t, b.cue(1) + .15, .35))
    title(c, "Keep your armour on.", 400, 88, 0xFFFFC94D, q)


def end(c, t, u, b):
    in_river(c, t + 16)
    vignette(c, .55)
    title(c, "Why do traders", 318, 84, INK, out(ramp(t, .05, .3)))
    title(c, "remove the stop?", 414, 84, INK, out(ramp(t, .05, .3)))
    x = 130
    for i, nm in enumerate(("Hope", "Ego", "Fear")):
        q, w = out(ramp(t, .35 + i * .22, .3)), (270, 250, 270)[i]
        r = skia.Rect.MakeXYWH(x, 462 + 26 * (1 - q), w, 92)
        c.drawRoundRect(r, 46, 46, paint(0xFF1A0E1C, .8 * q))
        c.drawRoundRect(r, 46, 46, paint(GOLD, q, stroke=4))
        text(c, nm, x + w / 2, r.top() + 63, 50, GOLD, a=q)
        x += w + 16
    text(c, "Comment one word", 540, 622, 44, INK, "medium", out(ramp(t, 1.1, .35)), shadow=12)
    text(c, "@builddifferent.trading", 540, 1372, 50, INK, "bold", out(ramp(t, .5, .4)), shadow=14)


BEATS = [
    {"say": "Karna was born with armour no weapon could break. And he gave it away.", "draw": hook, "lead": .12,
     "hits": lambda b: [0, b.cue(1) + .3], "sfx": lambda b: [(0, "boom"), (.1, "conch"), (b.cue(1) + .3, "drum")]},
    {"say": "A poor Brahmin came to ask for it. The Sun god had warned him. It was Indra, in disguise.", "draw": asked,
     "hits": lambda b: [b.cue(2)], "sfx": lambda b: [(.1, "whoosh"), (b.cue(2), "boom"), (b.cue(2), "clash")]},
    {"say": "But Karna never refused. He cut off his own armour, and gave it.", "draw": give, "pad": .8,
     "hits": lambda b: [b.cue(1) + .55], "sfx": lambda b: [(b.cue(1) + .55, "clash"), (b.cue(1) + .6, "boom"), (b.cue(1) + 1.6, "chime")]},
    {"say": "Later, he faced Arjuna without it. And he fell.", "draw": fall_, "pad": .8,
     "hits": lambda b: [b.cue(1) + .1], "sfx": lambda b: [(x, "whoosh") for x in (.3, .8, 1.3)] + [(x, "drum") for x in (.1, .65, 1.2, 1.75)] + [(b.cue(1) + .1, "conch")]},
    {"say": "Your stop-loss is your armour. It limits the damage.", "draw": setup, "sfx": [(.3, "chime")]},
    {"say": "Then the trade goes wrong. And you think, just this once, remove it.", "draw": tempt, "pad": .9,
     "hits": lambda b: [b.end(1) - .25], "sfx": lambda b: [(b.cue(1) - .1, "tick"), (b.end(1) - .3, "tick"), (b.end(1) - .25, "clash"), (b.end(1) - .2, "miss")]},
    {"say": "A one thousand rupee loss becomes four thousand.",
     "show": {"A one thousand rupee loss becomes four thousand.": "A ₹1,000 loss becomes ₹4,000."}, "draw": plunge, "pad": 1.0,
     "hits": lambda b: [b.end(0) - .35], "sfx": lambda b: [(.2 + i * .28, "thud") for i in range(8)] + [(b.end(0) - .35, "boom")]},
    {"say": "Karna gave his away out of generosity. Don't give yours away out of hope.", "draw": moral, "pad": .6,
     "sfx": lambda b: [(0, "conch"), (b.cue(1) + .3, "chime")]},
    {"say": "Why do traders remove the stop? Tell me in one word.", "draw": end, "min": 3.8, "fade": .3,
     "show": {"Why do traders remove the stop?": "", "Tell me in one word.": ""}, "sfx": [(.35, "tick"), (.57, "tick"), (.79, "tick"), (1.1, "chime")]},
]
