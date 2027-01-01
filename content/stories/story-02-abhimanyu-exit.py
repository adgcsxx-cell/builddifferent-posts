"""Abhimanyu and the Chakravyuh: he knew the way in, not the way out. Lesson 26 (decide the exit first).

Told with respect, as in the Drona Parva: figures are our own backlit silhouettes, with no likeness of any screen version.
"""
import numpy as np
import skia

from bd.story import *  # noqa: F401,F403

META = {
    "id": "story-02-abhimanyu-exit",
    "lesson": "26-stop-placement",
    "title": "Abhimanyu and the exit plan",
    "caption": "Abhimanyu knew how to break into the Chakravyuh. He had never learned the way out.\n\n"
               "Many trades go the same way: a careful entry, and no exit.\n\n"
               "Example with assumed numbers: 100 shares bought at ₹100.\n\n"
               "• Exit decided in advance at ₹95: loss of ₹500\n"
               "• No exit, price falls to ₹85: loss of ₹1,500, three times as much\n\n"
               "Before you enter, write down the price that proves your idea wrong. That is your exit.\n\n"
               "(Example numbers, not market data. A price gap can make a real loss bigger than planned.)\n\n"
               "Who should teach the next lesson: Karna, Arjuna or Bhishma? Tell me in the comments.",
    "speed": 1.03,
    "keys": ["Abhimanyu", "Chakravyuh", "out", "exit", "closed", "never", "Krishna", "plan", "Arjuna"],
    "hashtags": ["#mahabharata", "#riskmanagement", "#stoploss", "#tradingpsychology", "#tradingeducation"],
}
QTY, ENTRY, EXIT, LOW = 100, 100, 95, 85
GOLD, FIRE, SKY1 = 0xFFFFC867, 0xFFFF8A3C, 0xFF2A1730
CX, CY, TILT = 540, 838, .74


# ------------------------------------------------------------- Chakravyuh ---
RINGS = [(95, 9), (160, 15), (225, 21), (290, 27), (355, 33), (420, 39), (485, 45)]


def gap(i, t):
    """Angle of the opening in ring i at time t (rings turn in alternating directions)."""
    return 1.1 + i * 1.9 + (1 if i % 2 else -1) * t * (.34 - .03 * i)


def vyuh(c, t, closed=0.0, danger=0.0, z=1.0, hero=None, trail=(), exit_path=0.0, CY=CY):
    vgrad(c, [(0, 0xFF140B14), (.45, 0xFF2B1713), (1, 0xFF090507)])
    glow(c, CX, CY, 900, mix(0xFF9A5A22, 0xFFA3231C, danger), .36)
    c.save()
    c.translate(CX, CY)
    c.scale(z, z * TILT)
    for i, (r, n) in enumerate(RINGS):
        c.drawCircle(0, 0, r, paint(mix(0xFFB98345, RED, danger), .13, stroke=30))
    for i, (r, n) in reversed(list(enumerate(RINGS))):
        g = gap(i, t)
        half = (.62 - .045 * i) * (1 - closed)              # half-width of the opening
        for k in range(n):
            a = g + half + (2 * np.pi - 2 * half) * (k + .5) / n
            x, y = r * np.cos(a), r * np.sin(a)
            bob = 2.5 * np.sin(t * 5 + k * 1.7 + i)
            c.save()
            c.translate(x, y + bob)
            c.scale(1, 1 / TILT)
            lit = .55 + .45 * np.cos(a - .8)
            k1 = mix(mix(0xFF6B4222, GOLD, lit * .75), RED, danger * .62)
            c.drawOval(skia.Rect.MakeXYWH(-15, 4, 30, 15), paint(0xFF000000, .5, blur=4))
            sx = np.cos(a) * 9                              # spear leans outwards
            c.drawLine(sx * .4, 4, sx * 1.5, -40, paint(mix(0xFFD9B98A, 0xFFFFA48F, danger), .75, stroke=2.4))
            c.drawCircle(0, -14, 6.5, paint(mix(0xFF3A2114, k1, .35)))
            c.drawCircle(0, 0, 12.5, paint(k1))
            c.drawCircle(0, 0, 12.5, paint(0xFF20110A, .8, stroke=2.5))
            c.drawCircle(0, 0, 4, paint(mix(0xFFFFE9B8, 0xFFFFD0C0, danger)))
            c.restore()
    if exit_path > 0:
        pts = way(t)[::-1]
        m = max(2, int(len(pts) * exit_path))
        c.drawPath(smooth_path(pts[:m], False), paint(GREEN, .5, stroke=26, blur=14))
        c.drawPath(smooth_path(pts[:m], False), paint(0xFFB9FFE2, .95, stroke=6))
    if len(trail) > 1:
        c.drawPath(smooth_path(list(trail), False), paint(GOLD, .45, stroke=20, blur=10))
        c.drawPath(smooth_path(list(trail), False), paint(0xFFFFF0C4, .8, stroke=5))
    c.restore()
    if hero:
        hx, hy = CX + hero[0] * z, CY + hero[1] * z * TILT
        glow(c, hx, hy, 120, GOLD, .9)
        c.drawCircle(hx, hy, 15, paint(0xFFFFF6DC))
        c.drawCircle(hx, hy, 24, paint(GOLD, .9, stroke=4))
    particles(c, t, 46, 3, GOLD, vx=14, vy=-26, a=.4)


def way(t):
    """Points from outside to the centre, through every opening as it stands at time t."""
    pts = [(620 * np.cos(gap(6, t)), 620 * np.sin(gap(6, t)))]
    for i in range(6, -1, -1):
        r, a = RINGS[i][0], gap(i, t)
        pts.append((r * np.cos(a), r * np.sin(a)))
        if i:
            b = gap(i - 1, t)
            d = (b - a + np.pi) % (2 * np.pi) - np.pi
            m = (r + RINGS[i - 1][0]) / 2
            pts += [(m * np.cos(a + d * q), m * np.sin(a + d * q)) for q in (.15, .38, .62, .85)]
    return pts + [(0, 0)]


def along(pts, q):
    """Point at fraction q of a polyline, and the part already travelled."""
    d = [0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + np.hypot(b[0] - a[0], b[1] - a[1]))
    s = clamp(q) * d[-1]
    i = min(len(pts) - 2, int(np.searchsorted(d, s, "right")) - 1)
    k = (s - d[i]) / max(1e-6, d[i + 1] - d[i])
    p = (lerp(pts[i][0], pts[i + 1][0], k), lerp(pts[i][1], pts[i + 1][1], k))
    return p, pts[: i + 1] + [p]


# ---------------------------------------------------------------- figures ---
DARK = 0xFF1A0E12


def rim(c, path, colour=GOLD, w=4, a=.95, dx=-3, dy=3):
    """Light from behind: a bright edge on the side that faces the sun."""
    c.save()
    c.clipPath(path, True)
    c.translate(dx, dy)
    c.drawPath(path, paint(colour, a * .26, stroke=w * 2.6, blur=w * 1.2))
    c.drawPath(path, paint(colour, a, stroke=w))
    c.restore()


def crown(c, x, y, s, k=GOLD):
    """Tall crown with a jewel, seen from the side; (x, y) = top of the head."""
    p = smooth_path([(x - 21 * s, y + 7 * s), (x - 19 * s, y - 12 * s), (x - 9 * s, y - 31 * s), (x - 1 * s, y - 50 * s), (x + 6 * s, y - 30 * s),
                     (x + 17 * s, y - 13 * s), (x + 21 * s, y + 4 * s)])
    c.drawPath(p, paint(mix(k, DARK, .22)))
    rim(c, p, 0xFFFFF0C4, 2.2 * s, .8)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 23 * s, y + 1 * s, 46 * s, 9 * s), 4, 4, paint(k))
    c.drawCircle(x + 14 * s, y - 4 * s, 4.2 * s, paint(0xFFE4453A))


def head(c, x, y, s, skin, hair=0xFF120A0C):
    """Profile facing right; (x, y) = centre of the head."""
    c.drawPath(smooth_path([(x - 20 * s, y - 14 * s), (x - 27 * s, y + 8 * s), (x - 29 * s, y + 34 * s), (x - 14 * s, y + 30 * s), (x - 4 * s, y)]), paint(hair))
    p = smooth_path([(x - 18 * s, y - 16 * s), (x, y - 24 * s), (x + 17 * s, y - 15 * s), (x + 19 * s, y - 4 * s), (x + 26 * s, y + 5 * s), (x + 20 * s, y + 9 * s),
                     (x + 20 * s, y + 17 * s), (x + 12 * s, y + 26 * s), (x - 3 * s, y + 21 * s), (x - 15 * s, y + 10 * s)])
    c.drawPath(p, paint(skin))
    rim(c, p, GOLD, 3 * s, .9)
    c.drawLine(x + 9 * s, y - 2 * s, x + 16 * s, y - 2 * s, paint(DARK, .9, stroke=2.6 * s))
    c.drawLine(x + 8 * s, y - 9 * s, x + 17 * s, y - 8 * s, paint(DARK, .8, stroke=2.2 * s))
    c.drawCircle(x - 6 * s, y + 8 * s, 4 * s, paint(GOLD))


def torso(c, x, y, s, skin, lean=0.0):
    """(x, y) = waist. Bare chest with gold necklace, sash and belt."""
    o = lean * 46 * s
    p = smooth_path([(x - 21 * s, y), (x - 25 * s + o * .5, y - 42 * s), (x - 35 * s + o, y - 80 * s), (x - 10 * s + o, y - 93 * s), (x + 12 * s + o, y - 93 * s),
                     (x + 31 * s + o, y - 78 * s), (x + 27 * s + o * .5, y - 42 * s), (x + 20 * s, y)])
    c.drawPath(p, paint(skin))
    rim(c, p, GOLD, 4 * s)
    c.drawPath(smooth_path([(x - 16 * s + o, y - 88 * s), (x + 1 * s + o, y - 66 * s), (x + 18 * s + o, y - 88 * s)], False), paint(GOLD, .95, stroke=6 * s))
    return o


def dhoti(c, x, y, s, k, t, stride=0.0, h=118):
    p = smooth_path([(x - 23 * s, y - 6 * s), (x + 22 * s, y - 6 * s), (x + (34 + 26 * stride) * s, y + h * .55 * s), (x + (30 + 34 * stride) * s, y + h * s),
                     (x + 8 * s, y + h * .93 * s), (x + 1 * s, y + h * .5 * s), (x - 10 * s, y + h * .95 * s), (x - (34 + 30 * stride) * s, y + h * s),
                     (x - (34 + 18 * stride) * s, y + h * .5 * s)])
    c.drawPath(p, paint(mix(k, DARK, .25)))
    c.save()
    c.clipPath(p, True)
    for i in range(-4, 5):
        c.drawLine(x + i * 5 * s, y, x + i * 13 * s * (1 + stride * .5), y + h * s, paint(DARK, .33, stroke=3 * s))
    c.restore()
    rim(c, p, GOLD, 4 * s, .85)
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 25 * s, y - 11 * s, 50 * s, 13 * s), 5, 5, paint(GOLD))
    w = 7 * np.sin(t * 5)                                   # loose end of the sash in the wind
    c.drawPath(smooth_path([(x - 18 * s, y - 5 * s), (x - 60 * s, (y + 6 * s) + w), (x - 116 * s, y - 8 * s - w), (x - 112 * s, y + 9 * s - w), (x - 56 * s, y + 25 * s + w), (x - 15 * s, y + 9 * s)]),
               paint(mix(k, 0xFFFFFFFF, .08), .95))


def arm(c, pts, s, skin):
    limb(c, pts, [11 * s, 8.5 * s, 6.5 * s], paint(mix(skin, 0xFFFFC98A, .10)))
    limb(c, [(a - 2.5 * s, b - 3 * s) for a, b in pts], [3 * s, 2.5 * s, 2 * s], paint(GOLD, .7))
    (x0, y0), (x1, y1) = pts[0], pts[1]
    c.drawCircle(lerp(x0, x1, .45), lerp(y0, y1, .45), 11 * s, paint(GOLD, .95, stroke=4.5 * s))


def archer(c, x, y, s, t, skin, cloth, pull=1.0, aim=-10):
    """Standing bowman facing right with the bow drawn; (x, y) = feet."""
    wy = y - 112 * s
    dhoti(c, x, wy, s, cloth, t, stride=.55)
    shx, shy = x + 2 * s, wy - 78 * s
    a = np.radians(aim)
    ux, uy = np.cos(a), np.sin(a)
    bow = (shx + ux * 96 * s, shy + uy * 96 * s)
    hand = (shx + ux * (70 - 58 * pull) * s, shy + uy * (70 - 58 * pull) * s + 1 * s)
    c.save()                                                # quiver on the back
    c.translate(x - 30 * s, wy - 62 * s)
    c.rotate(-24)
    c.drawRoundRect(skia.Rect.MakeXYWH(-10 * s, -34 * s, 20 * s, 84 * s), 7, 7, paint(0xFF5B2F1C))
    for i in range(4):
        c.drawLine((-7 + 5 * i) * s, -34 * s, (-9 + 6 * i) * s, -62 * s, paint(0xFFFFE2A8, .9, stroke=2.6 * s))
    c.restore()
    arm(c, [(shx + 14 * s, shy), (shx + ux * 55 * s, shy + uy * 55 * s + 6 * s), bow], s, skin)
    torso(c, x, wy, s, skin)
    px, py = -uy, ux                                        # bow limbs at right angles to the aim
    B = lambda f, o: (bow[0] + px * f * s + ux * o * s, bow[1] + py * f * s + uy * o * s)
    tips = B(-112, -34), B(112, -34)
    c.drawPath(smooth_path([tips[0], B(-98, -16), B(-52, 6), B(0, 0), B(52, 6), B(98, -16), tips[1]], False), paint(0xFF6A3716, stroke=11 * s))
    c.drawPath(smooth_path([tips[0], B(-98, -16), B(-52, 6), B(0, 0), B(52, 6), B(98, -16), tips[1]], False), paint(GOLD, .95, stroke=5 * s))
    for q in tips:
        c.drawLine(*q, *hand, paint(0xFFFFF0CF, .9, stroke=2 * s))
    tip = (bow[0] + ux * 26 * s, bow[1] + uy * 26 * s)
    c.drawLine(*hand, *tip, paint(0xFFFFF0CF, stroke=3.4 * s))
    glow(c, *tip, 46 * s, GOLD, .8)
    arm(c, [(shx - 20 * s, shy + 2 * s), (shx - 62 * s, shy + 4 * s), hand], s, skin)
    head(c, x + 7 * s, wy - 118 * s, s, skin)
    crown(c, x + 6 * s, wy - 139 * s, s)


def charioteer(c, x, y, s, t, skin, cloth, feather=False):
    """Seated driver holding the reins; (x, y) = seat. With a peacock feather he is Krishna."""
    p = smooth_path([(x - 26 * s, y - 8 * s), (x + 20 * s, y - 14 * s), (x + 66 * s, y - 6 * s), (x + 74 * s, y + 20 * s), (x + 60 * s, y + 62 * s), (x + 42 * s, y + 60 * s), (x + 44 * s, y + 24 * s), (x - 24 * s, y + 22 * s)])
    c.drawPath(p, paint(mix(cloth, DARK, .2)))
    rim(c, p, GOLD, 4 * s, .85)
    o = torso(c, x, y, s, skin, .16)
    w = 6 * np.sin(t * 4.4)
    c.drawPath(smooth_path([(x - 24 * s + o, y - 78 * s), (x - 70 * s, y - 62 * s + w), (x - 118 * s, y - 74 * s - w), (x - 110 * s, y - 52 * s - w), (x - 62 * s, y - 40 * s + w), (x - 14 * s + o, y - 58 * s)]), paint(cloth, .95))
    hx, hy = x + 88 * s, y - 42 * s + 3 * np.sin(t * 6)
    arm(c, [(x + 16 * s + o, y - 76 * s), (x + 48 * s, y - 42 * s), (hx, hy)], s, skin)
    head(c, x + 9 * s + o, y - 118 * s, s, skin)
    crown(c, x + 8 * s + o, y - 139 * s, s * .92)
    if feather:
        fx, fy = x + 2 * s + o, y - 166 * s
        c.save()
        c.translate(fx, fy)
        c.rotate(-26 + 4 * np.sin(t * 3))
        c.scale(.62, .62)
        c.drawLine(0, 20 * s, 0, -40 * s, paint(0xFFCFE08A, stroke=3 * s))
        for r, k in (((25, 38), 0xFF2F9E5B), ((17, 26), 0xFF3CC6B0), ((10, 16), 0xFF2449C9), ((5, 8), 0xFF12103A)):
            c.drawOval(skia.Rect.MakeXYWH(-r[0] * s, (-46 - r[1]) * s, 2 * r[0] * s, 2 * r[1] * s), paint(k))
        c.restore()
    return hx, hy


def horse(c, x, y, s, t, ph, coat):
    """Galloping horse facing right; (x, y) = middle of the back. Returns the bit, for the reins."""
    b = 9 * np.sin(t * 16.5 + ph) * s
    y = y + b
    far, near = mix(coat, DARK, .55), coat

    def leg(hx, hy, p, k, front):
        g = np.sin(t * 16.5 + ph + p)
        f = np.cos(t * 16.5 + ph + p)
        a = (.75 if front else .62) * g + (.18 if front else -.1)
        kx, ky = hx + 62 * s * np.sin(a), hy + 62 * s * np.cos(a)
        bend = a - (.35 + .85 * max(0, f)) * (1 if not front else .9) * (1 if front else .8)
        fx, fy = kx + 66 * s * np.sin(bend), ky + 66 * s * np.cos(bend)
        limb(c, [(hx, hy), (kx, ky), (fx, fy)], [22 * s, 10 * s, 6 * s], paint(k))
        c.drawCircle(fx, fy + 2 * s, 8.5 * s, paint(0xFF1A0E0A))

    leg(x + 84 * s, y + 52 * s, 2.5, far, True)
    leg(x - 92 * s, y + 46 * s, .4, far, False)
    w = np.sin(t * 9 + ph) * 12 * s
    c.drawPath(smooth_path([(x - 122 * s, y + 2 * s), (x - 172 * s, y - 20 * s + w), (x - 236 * s, y + 8 * s - w), (x - 205 * s, y + 24 * s), (x - 160 * s, y + 20 * s), (x - 118 * s, y + 26 * s)]),
               paint(mix(coat, DARK, .5)))
    n = 6 * np.sin(t * 16.5 + ph + 1) * s                   # the head nods with the stride
    bod = smooth_path([(x - 126 * s, y + 14 * s), (x - 104 * s, y - 20 * s), (x - 50 * s, y - 20 * s), (x + 14 * s, y - 13 * s), (x + 62 * s, y - 28 * s), (x + 112 * s, y - 84 * s + n), (x + 140 * s, y - 126 * s + n),
                       (x + 150 * s, y - 147 * s + n), (x + 160 * s, y - 128 * s + n), (x + 186 * s, y - 104 * s + n), (x + 216 * s, y - 73 * s + n), (x + 210 * s, y - 56 * s + n), (x + 190 * s, y - 59 * s + n), (x + 160 * s, y - 78 * s + n),
                       (x + 143 * s, y - 56 * s + n), (x + 124 * s, y + 4 * s), (x + 98 * s, y + 56 * s), (x + 34 * s, y + 62 * s), (x - 40 * s, y + 50 * s), (x - 98 * s, y + 64 * s), (x - 126 * s, y + 44 * s)])
    leg(x + 92 * s, y + 46 * s, 1.5, near, True)
    leg(x - 84 * s, y + 42 * s, -.5, near, False)
    c.drawPath(bod, paint(near))
    c.save()
    c.clipPath(bod, True)
    c.drawRect(skia.Rect.MakeLTRB(x - 200 * s, y + 20 * s, x + 260 * s, y + 90 * s), paint(DARK, .5, blur=18 * s))
    c.restore()
    rim(c, bod, GOLD, 5 * s, .95, 0, 3)
    crest, tips = [], []                                    # mane: one ragged strip along the crest
    for i in range(9):
        q = i / 8
        mx, my = lerp(x + 58 * s, x + 141 * s, q), lerp(y - 27 * s, y - 130 * s + n, q)
        crest.append((mx + 9 * s, my + 7 * s))
        k = (30 if i % 2 else 15) * s * (.75 + .25 * np.sin(q * 3.1))
        tips.append((mx - k, my - k * .28 + w * .25 * np.sin(q * 5)))
    c.drawPath(smooth_path(crest + tips[::-1]), paint(mix(coat, DARK, .6)))
    c.drawCircle(x + 166 * s, y - 109 * s + n, 4 * s, paint(0xFF0A0506))
    for a, b2 in (((x + 178 * s, y - 112 * s + n), (x + 168 * s, y - 73 * s + n)), ((x + 148 * s, y - 128 * s + n), (x + 192 * s, y - 62 * s + n))):
        c.drawLine(*a, *b2, paint(GOLD, .95, stroke=4 * s))
    c.drawPath(smooth_path([(x + 66 * s, y - 30 * s), (x + 84 * s, y + 10 * s), (x + 116 * s, y + 22 * s)], False), paint(0xFFC23B2E, stroke=10 * s))
    return x + 196 * s, y - 62 * s + n


def wheel(c, x, y, r, rot, broken=False):
    c.drawCircle(x, y, r, paint(0xFF3A1E12, stroke=r * .2))
    c.drawCircle(x, y, r * 1.08, paint(GOLD, .95, stroke=r * .07))
    c.drawCircle(x, y, r * .88, paint(mix(GOLD, DARK, .35), stroke=r * .05))
    for i in range(12):
        if broken and i in (4, 9):
            continue
        a = rot + i * np.pi / 6
        c.drawLine(x, y, x + r * .9 * np.cos(a), y + r * .9 * np.sin(a), paint(mix(GOLD, DARK, .3), stroke=r * .075))
    c.drawCircle(x, y, r * .2, paint(GOLD))
    c.drawCircle(x, y, r * .09, paint(DARK))


def chariot(c, x, y, s, t, who, driver, feather, flag, aim=-10):
    """Two horses, driver, archer. (x, y) = ground under the wheel."""
    jolt = 3 * np.sin(t * 11) * s
    b1 = horse(c, x + 372 * s, y - 222 * s, s, t, .9, 0xFFC9B29A)
    yb = y - 118 * s + jolt
    c.drawLine(x + 40 * s, yb + 24 * s, x + 420 * s, y - 196 * s, paint(0xFF5A3018, stroke=13 * s))
    px = x - 118 * s                                        # flagpole
    c.drawLine(px, yb, px - 12 * s, yb - 470 * s, paint(0xFF6A3B1D, stroke=9 * s))
    f = [(px - 12 * s, yb - 466 * s), (px - 78 * s, yb - 452 * s + 10 * np.sin(t * 7)), (px - 196 * s, yb - 424 * s + 16 * np.sin(t * 7 - 1.4)), (px - 84 * s, yb - 392 * s + 10 * np.sin(t * 7 - .8)), (px - 10 * s, yb - 380 * s)]
    c.drawPath(smooth_path(f), paint(flag))
    c.drawPath(smooth_path(f), paint(GOLD, .8, stroke=3 * s))
    hx, hy = charioteer(c, x + (122 if feather else 96) * s, yb - (34 if feather else 26) * s, s * (1.1 if feather else 1.0), t, *driver, feather=feather)
    archer(c, x - 26 * s, yb - 2 * s, s * 1.06, t, *who, aim=aim)
    car = smooth_path([(x - 150 * s, yb - 96 * s), (x - 128 * s, yb - 34 * s), (x - 20 * s, yb - 30 * s), (x + 96 * s, yb - 30 * s), (x + 150 * s, yb - 78 * s), (x + 168 * s, yb - 70 * s), (x + 138 * s, yb + 22 * s), (x + 40 * s, yb + 40 * s), (x - 100 * s, yb + 36 * s), (x - 152 * s, yb + 2 * s)])
    c.drawPath(car, paint(0xFF6B2A1C))
    rim(c, car, GOLD, 6 * s)
    for i in range(7):
        c.drawCircle(x + (-100 + i * 33) * s, yb + 4 * s, 8 * s, paint(GOLD, .9))
    wheel(c, x - 8 * s, y - 84 * s, 84 * s, t * 7)
    b2 = horse(c, x + 428 * s, y - 196 * s, s * 1.04, t, 0, 0xFFEFE2D2)
    for bx, by in (b1, b2):
        c.drawPath(smooth_path([(hx, hy), ((hx + bx) / 2, (hy + by) / 2 + 22 * s), (bx, by)], False), paint(0xFFE9C98E, .9, stroke=3 * s))


# ------------------------------------------------------------------ places ---
def field(c, t, sun=(760, 760), calm=0.0, speed=420):
    """Kurukshetra at first light: two armies as far banners and spears, dust, running ground."""
    hz = 980
    vgrad(c, [(0, mix(SKY1, 0xFF274A72, calm)), (.5, mix(0xFF98402F, 0xFFB5795F, calm)), (.85, mix(FIRE, 0xFFFFB766, calm)), (1, 0xFFFFD58A)], 0, hz + 20)
    glow(c, *sun, 640, mix(FIRE, GOLD, calm), .65)
    c.drawCircle(*sun, 128, paint(0xFFFFF1CC))
    for i in range(8):
        cx = (i * 210 + t * 14) % 1500 - 220
        c.drawOval(skia.Rect.MakeXYWH(cx, 300 + 57 * (i % 5), 380 - 24 * i, 16 + 4 * (i % 3)), paint(0xFFFFC08A, .22, blur=12))
    r = np.random.default_rng(7)
    for lay, (k, sp, h) in enumerate(((0xFF7A3A2C, .06, 54), (0xFF45201D, .14, 84))):
        off = t * speed * sp
        for i in range(44):
            x = (i * 34 + r.uniform(-9, 9) - off) % 1500 - 200
            hh, tall = h * r.uniform(.8, 1.1), r.uniform(0, 1)
            y = hz + 8 - lay * 2
            c.drawOval(skia.Rect.MakeXYWH(x - 13, y - hh, 26, hh * 1.6), paint(k))
            c.drawCircle(x, y - hh - 6, 9 + lay * 2, paint(k))
            c.drawLine(x + 10, y, x + 14, y - hh - 58 - 20 * tall, paint(k, stroke=3))
            if tall > .82:
                yy = y - hh - 150
                c.drawLine(x, y, x, yy, paint(k, stroke=4))
                w = 7 * np.sin(t * 5 + i)
                c.drawPath(smooth_path([(x, yy), (x - 34, yy + 8 + w), (x - 72, yy + 22 - w), (x - 30, yy + 34 + w), (x, yy + 40)]), paint(mix(k, 0xFFD0532E, .5)))
    vgrad(c, [(0, 0xFF5B2C1F), (.35, 0xFF2C1512), (1, 0xFF0C0607)], hz, H)
    for i in range(34):
        gy = r.uniform(0, 1) ** 1.4
        y = hz + 20 + gy * 640
        x = (r.uniform(0, 1700) - t * speed * (.4 + 1.9 * gy)) % 1700 - 300
        c.drawLine(x, y, x + 50 + 190 * gy, y, paint(0xFFD98B55, .20, stroke=2 + 6 * gy))


def dust(c, t, x, y, s=1.0):
    r = np.random.default_rng(5)
    for i in range(46):
        life = (t * .9 + r.uniform(0, 1)) % 1
        px = x + r.uniform(-120, 620) * s - life * 420 * s
        c.drawCircle(px, y - life * 120 * s * r.uniform(.4, 1), (16 + 70 * life) * s, paint(0xFFF0B27A, .17 * (1 - life), blur=18 * s))


# ------------------------------------------------------------------- beats ---
def hook(c, t, u, b):
    q = smooth(ramp(t, b.cue(1) - .1, 1.3))
    vyuh(c, t + 3, closed=lerp(.25, 1, q), danger=q, z=.86 + .04 * u, hero=(0, 0), CY=985)
    vignette(c, .6)
    text(c, "He knew the way in.", 540, 535, 96, INK, shadow=16)
    text(c, "Not the way out.", 540, 645, 96, mix(AMBER, RED, q * .8), shadow=16)


def intro(c, t, u, b):
    field(c, t)
    x = lerp(190, 272, smooth(ramp(t, 0, b.dur)))
    c.drawOval(skia.Rect.MakeXYWH(x - 190, 1140, 960, 52), paint(0xFF000000, .5, blur=16))
    chariot(c, x, 1165, 1.15, t, (0xFF8A5234, 0xFFC8472B), (0xFF6B4230, 0xFF9C8A6A), False, 0xFFE08A2A, aim=-12 + 2 * np.sin(t * 2))
    dust(c, t, x, 1172, 1.1)
    vignette(c, .5)
    q = out(ramp(t, .35, .4))
    text(c, "ABHIMANYU", 540, 340, 104, INK, a=q, shadow=16)
    text(c, "son of Arjuna", 540, 402, 46, GOLD, "medium", out(ramp(t, .6, .4)), shadow=10)


def maze(c, t, u, b):
    """From above: one point of light finds every opening."""
    vyuh(c, t * .5 + 1, z=lerp(.98, 1.04, u))
    vignette(c, .55)
    text(c, "The Chakravyuh", 540, 330, 84, INK, a=out(ramp(t, .1, .4)), shadow=14)


def breakin(c, t, u, b):
    t0 = t * .35 + 4
    go = ramp(t, .1, b.cue(1) - .1)
    shut = smooth(ramp(t, b.cue(1) + .25, .9))
    p, tr = along(way(t0), smooth(go))
    vyuh(c, t0, closed=shut, danger=shut, z=1.04 + .12 * shut, hero=p, trail=[] if shut > .6 else tr)
    vignette(c, .6)
    n = sum(1 for r, _ in RINGS if np.hypot(*p) < r - 4)
    text(c, f"Ring {max(1, n)} of 7" if shut < .4 else "No way out", 540, 330, 84, mix(GOLD, RED, shut), shadow=14)


def stand(c, t, u, b):
    """The chariot wheel raised as a shield, spears closing in."""
    z = 1 + .13 * smooth(u)
    c.translate(540, 820); c.scale(z, z); c.translate(-540, -820)
    hz = 1120
    vgrad(c, [(0, 0xFF1B0C14), (.55, 0xFF6E2320), (1, 0xFFE0602F)], 0, hz)
    glow(c, 540, 700, 760, 0xFFFF7A35, .62)
    r = np.random.default_rng(2)
    for side in (-1, 1):
        for lay in range(2):
            for i in range(9):
                adv = 46 * smooth(u) * (1 + lay * .4)
                x = 540 + side * (640 - i * 44 - adv + lay * 60)
                k = (0xFF5A2320, 0xFF230F12)[lay]
                hh = (230, 300)[lay] * r.uniform(.9, 1.08)
                y = hz + 30 + lay * 60
                if abs(x - 540) < 235 + lay * 50:
                    continue
                c.drawPath(smooth_path([(x - 42, y + 60), (x - 36, y - hh * .62), (x, y - hh * .76), (x + 36, y - hh * .62), (x + 42, y + 60)]), paint(k))
                c.drawCircle(x, y - hh * .9, 25, paint(k))
                c.drawPath(smooth_path([(x - 27, y - hh * .9), (x, y - hh * 1.1), (x + 27, y - hh * .9)]), paint(k))
                j = 5 * np.sin(t * 6 + i)
                tx, ty = x - side * 176, y - hh * 1.08 + j
                c.drawLine(x + side * 46, y - hh * .38, tx, ty, paint(mix(k, 0xFFB98A62, .45), stroke=7))
                c.drawPath(smooth_path([(tx - side * 36, ty - 21), (tx + side * 4, ty - 11), (tx + side * 5, ty + 9)]), paint(0xFFFFC79A, .9))
    vgrad(c, [(0, 0xFF3A1714), (1, 0xFF0A0506)], hz + 20, H)
    s, x, y = 1.9, 540, hz + 76 + 4 * np.sin(t * 2)
    wy = y - 112 * s
    skin = 0xFF8A5234
    for sd in (-1, 1):                                      # planted legs and sandalled feet
        fx, fy = x + sd * 64 * s, wy + 120 * s
        limb(c, [(x + sd * 14 * s, wy + 8 * s), (x + sd * 47 * s, wy + 62 * s), (fx, fy)], [17 * s, 13 * s, 8 * s], paint(skin))
        limb(c, [(x + sd * 12 * s, wy + 8 * s), (x + sd * 44 * s, wy + 61 * s), (fx - 3 * s, fy)], [5 * s, 3 * s, 2 * s], paint(GOLD, .45))
        c.drawPath(smooth_path([(fx - 11 * s, fy - 3 * s), (fx + 10 * s, fy - 3 * s), (fx + 32 * s, fy + 9 * s), (fx + 28 * s, fy + 14 * s), (fx - 12 * s, fy + 13 * s)]), paint(skin))
        c.drawCircle(fx, fy - 6 * s, 9.5 * s, paint(GOLD, .95, stroke=4 * s))
    dhoti(c, x, wy, s, 0xFFC8472B, t, stride=.62, h=78)
    wx, wyy = x + 8, wy - 250 * s + 5 * np.sin(t * 2.3)
    glow(c, wx, wyy, 300, GOLD, .42)
    wheel(c, wx, wyy, 74 * s, t * .5, True)
    for sd in (-1, 1):
        arm(c, [(x + sd * 30 * s, wy - 84 * s), (x + sd * 66 * s, wy - 126 * s), (wx + sd * 50 * s, wyy + 46 * s)], s, skin)
    torso(c, x, wy + 2 * s, s * 1.14, skin)
    head(c, x + 2 * s, wy - 124 * s, s, skin)
    crown(c, x + 1 * s, wy - 145 * s, s * .9)
    particles(c, t, 60, 8, FIRE, vx=20, vy=-90, a=.7)
    vignette(c, .6)


PRICES = [97, 98, 97.4, 99, 100, 98.6, 97.2, 95, 93.4, 91.6, 90, 88.4, 86.6, 85]
Y = lambda p: 560 + (101.5 - p) * 36
X = lambda i: 120 + i * 62


def trade(c, t, b, n, stop):
    grid_bg(c, t, RED if not stop else GREEN, .05 + .012 * max(0, n - 7) if not stop else .06)
    for i in range(1, len(PRICES)):
        if i <= n + 1:
            candle(c, X(i), Y(PRICES[i - 1]), Y(PRICES[i]), 36, clamp(n - i + 1), wick=10)
    c.drawLine(90, Y(ENTRY), 990, Y(ENTRY), skia.Paint(AntiAlias=True, Color=col(INK, .5), StrokeWidth=3, Style=skia.Paint.kStroke_Style,
                                                       PathEffect=skia.DashPathEffect.Make([16, 14], 0)))


def entry(c, t, u, b):
    n = 4 * smooth(ramp(t, .2, b.cue(1) + .5))
    trade(c, t, b, n, False)
    q = out(ramp(t, b.cue(1) + .2, .35))
    if q:
        glow(c, X(4), Y(100), 130 * q, GREEN, .7)
        c.drawCircle(X(4), Y(100), 17 * q, paint(0xFFEFFFF7))
        text(c, "Entry ₹100", X(4), Y(100) - 52, 58, GREEN, a=q, shadow=12)
    q = out(ramp(t, b.cue(2) + .25, .35))
    if q:
        text(c, "Exit?", 740, 985, 150, RED, a=q * (.8 + .2 * np.sin(t * 7)), shadow=18)
    text(c, "The plan", 540, 330, 64, INK, "medium", out(ramp(t, .05, .3)))
    vignette(c, .4)


def fall(c, t, u, b):
    k0, k1 = b.cue(1) + .2, b.end(1) + .6
    n = 4 + 9 * ramp(t, k0, k1 - k0)
    trade(c, t, b, n, False)
    i = int(n)
    price = lerp(PRICES[min(i, 13)], PRICES[min(i + 1, 13)], n - i)
    loss = max(0, (ENTRY - price) * QTY)
    text(c, "Entry ₹100", 96, Y(100) - 20, 38, INK, "medium", .9, "left")
    q = out(ramp(t, k0, .3))
    text(c, f"Loss  ₹{loss:,.0f}", 540, 400, 108, mix(AMBER, RED, loss / 900), a=q, shadow=16)
    text(c, "Example: 100 shares, no exit plan", 540, 290, 44, MUTED, "medium", out(ramp(t, .05, .3)))
    q = out(ramp(n, 7.1, .8))                               # the exit that was never set
    if q:
        c.drawLine(90, Y(EXIT), lerp(90, 990, q), Y(EXIT), paint(GREEN, .75, stroke=4))
        text(c, "Exit ₹95: -₹500", 984, Y(EXIT) - 16, 36, GREEN, "medium", q, "right", shadow=8)
    q = out(ramp(t, b.cue(2) + 1.1, .35))
    if q:
        text(c, "3x the loss", 320, 1240, 92, RED, a=q, shadow=16)
    vignette(c, .45)


def guide(c, t, u, b):
    """Arjuna, with Krishna holding the reins."""
    field(c, t + 4, sun=(640, 700), calm=1.0, speed=300)
    x = lerp(205, 272, smooth(u))
    c.drawOval(skia.Rect.MakeXYWH(x - 190, 1140, 960, 52), paint(0xFF000000, .5, blur=16))
    glow(c, x + 100, 840, 300, GOLD, .28)
    chariot(c, x, 1165, 1.15, t, (0xFF7A4A34, 0xFF2E8C8A), (0xFF35558F, 0xFFF0B429), True, 0xFFC23B2E, aim=-33 + 2 * np.sin(t * 1.6))
    dust(c, t, x, 1172, 1.1)
    vignette(c, .45)
    q = out(ramp(t, .3, .4)) * (1 - ramp(t, b.cue(1) - .1, .3))
    text(c, "Arjuna had Krishna.", 540, 340, 84, INK, a=q, shadow=16)
    q = out(ramp(t, b.cue(1) + .15, .4))
    text(c, "You need a plan.", 540, 340, 92, GOLD, a=q, shadow=16)


def exitplan(c, t, u, b):
    """The same maze, with the way out drawn first."""
    t0 = 2.2 + t * .04
    vyuh(c, t0, z=1.03, hero=(0, 0), exit_path=smooth(ramp(t, .15, 1.5)))
    vignette(c, .55)
    text(c, "Know your exit", 540, 300, 92, GREEN, a=out(ramp(t, .1, .35)), shadow=16)
    text(c, "before you enter.", 540, 404, 92, INK, a=out(ramp(t, b.end(0) * .5, .35)), shadow=16)


def end(c, t, u, b):
    """A question people can answer in one word, over the last ride into the sun."""
    field(c, t + 9, sun=(560, 760), calm=.35, speed=380)
    x = lerp(150, 330, u)
    c.drawOval(skia.Rect.MakeXYWH(x - 190, 1140, 960, 52), paint(0xFF000000, .5, blur=16))
    chariot(c, x, 1165, 1.15, t, (0xFF7A4A34, 0xFF2E8C8A), (0xFF35558F, 0xFFF0B429), True, 0xFFC23B2E, aim=-33)
    dust(c, t, x, 1172, 1.1)
    vignette(c, .5)
    text(c, "Who teaches next?", 540, 318, 100, INK, a=out(ramp(t, .05, .3)), shadow=18)
    x = 92
    for i, nm in enumerate(("Karna", "Arjuna", "Bhishma")):
        q = out(ramp(t, .35 + i * .22, .3))
        w = (270, 280, 322)[i]
        r = skia.Rect.MakeXYWH(x, 368 + 26 * (1 - q), w, 92)
        c.drawRoundRect(r, 46, 46, paint(0xFF120A10, .72 * q))
        c.drawRoundRect(r, 46, 46, paint(GOLD, q, stroke=4))
        text(c, nm, x + w / 2, r.top() + 63, 50, GOLD, a=q)
        x += w + 12
    q = out(ramp(t, 1.15, .35))
    text(c, "Comment below", 540, 528, 44, INK, "medium", q, shadow=12)
    text(c, "@builddifferent.trading", 540, 1262, 50, INK, "bold", out(ramp(t, .5, .4)), shadow=14)


def _drums(a, z, step=.55):
    return [(x, "drum") for x in np.arange(a, z, step)]


BEATS = [
    {"say": "He knew how to get in. He never learned how to get out.", "draw": hook, "lead": .12, "hits": lambda b: [0, b.cue(1) + .9],
     "sfx": lambda b: [(0, "boom"), (b.cue(1) + .8, "thud")] + _drums(.6, b.dur, 1.1)},
    {"say": "This is Abhimanyu, son of Arjuna. Day thirteen of the Mahabharata war.",
     "show": {"Day thirteen of the Mahabharata war.": "Day 13 of the Mahabharata war."},
     "draw": intro, "fade": .4, "sfx": lambda b: [(0, "conch"), (.3, "hooves"), (3.0, "hooves")] + _drums(.2, b.dur)},
    {"say": "In front of him, the Chakravyuh. A spinning maze of soldiers.",
     "draw": maze, "sfx": lambda b: [(0, "whoosh")] + _drums(.3, b.dur, 1.1)},
    {"say": "He broke through, ring after ring. Then the rings closed behind him.", "draw": breakin, "hits": lambda b: [b.cue(1) + .9],
     "sfx": lambda b: [(k, "clash") for k in np.linspace(.5, b.cue(1) - .2, 6)] + [(b.cue(1) + .9, "boom")] + _drums(.1, b.dur, .4)},
    {"say": "He fought bravely. But he never came out.", "draw": stand, "hits": lambda b: [.3, b.cue(1)], "pad": .5,
     "sfx": lambda b: [(.3, "clash"), (1.3, "clash"), (b.cue(1), "conch")]},
    {"say": "Traders do this every day. They plan the entry. They forget the exit.", "draw": entry,
     "sfx": lambda b: [(0, "whoosh"), (b.cue(1) + .2, "chime"), (b.cue(2) + .25, "miss")]},
    {"say": "You buy at a hundred, with no exit. It falls to eighty-five. A five hundred rupee loss becomes fifteen hundred.",
     "show": {"You buy at a hundred, with no exit.": "You buy at ₹100, with no exit.", "It falls to eighty-five.": "It falls to ₹85.",
              "A five hundred rupee loss becomes fifteen hundred.": "A ₹500 loss becomes ₹1,500."},
     "draw": fall, "hits": lambda b: [b.cue(2) + 1.1],
     "sfx": lambda b: [(b.cue(1) + .2 + k * (b.end(1) + .4 - b.cue(1)) / 9, "thud") for k in range(9)] + [(b.cue(2) + 1.1, "boom")]},
    {"say": "Arjuna had Krishna guiding his chariot. You need a plan guiding yours.", "draw": guide, "fade": .5,
     "sfx": [(0, "conch"), (.4, "hooves"), (3.4, "hooves")]},
    {"say": "Know your exit, before you enter.", "draw": exitplan, "pad": .6, "sfx": [(.2, "whoosh"), (1.6, "chime")]},
    {"say": "Which warrior should teach the next lesson?", "show": {"Which warrior should teach the next lesson?": ""}, "draw": end, "min": 3.6, "fade": .3, "sfx": lambda b: [(0, "conch"), (.3, "hooves"), (1.15, "chime")]},
]
