"""A sperm whale hunts on one breath: many cheap misses, never all its air on one chase. Lesson 07 (risk per trade)."""
import numpy as np
import skia

from bd.story import *  # noqa: F401,F403

META = {
    "id": "story-01-whale-breath",
    "lesson": "07-risk-per-trade",
    "title": "What a whale knows about losing streaks",
    "caption": "A whale can miss again and again, as long as no single miss costs it too much air.\n\n"
               "Your account works the same way. Take 10 losing trades in a row:\n\n"
               "• Risking 5% per trade: down about 40%, and you need about +67% to get back\n"
               "• Risking 1% per trade: down about 9.6%, and you need about +11%\n\n"
               "Same trades. Same streak. Only the size changed.\n\n"
               "You can't avoid the misses. You can decide what each one costs.\n\n"
               "(Illustrative math, no costs. Not market data or a promise of returns.)\n\n"
               "What do you risk per trade?",
    "hashtags": ["#riskmanagement", "#positionsizing", "#tradingpsychology", "#tradingeducation", "#stockmarketindia"],
}
LEFT5, LEFT1 = .95 ** 10, .99 ** 10                         # 59.9% and 90.4% of the account
R_ = np.random.default_rng(4)

# ----------------------------------------------------------------- whale ---
SX = [0, .012, .05, .15, .3, .45, .58, .66, .72, .82, .92, 1]
TOP = [.030, .068, .092, .104, .108, .106, .097, .094, .074, .047, .026, .017]
BOT = [.020, .038, .050, .058, .082, .106, .104, .092, .078, .048, .025, .017]
WRINKLES = [(R_.uniform(.33, .86), R_.uniform(-.8, .75), R_.uniform(.03, .1)) for _ in range(95)]
SCARS = [(R_.uniform(.03, .26), R_.uniform(-.7, .3), R_.uniform(.015, .05), R_.uniform(-.6, .6)) for _ in range(15)]


def whale(c, x, y, L, t, rot=0.0, mouth=0.0, light=0xFF8FB3CC, dark=0xFF0B1420, body=0xFF39506A, rim=.9, a=1.0, beat=1.0):
    """Side view facing right, (x, y) = middle of the body, L = length in px."""
    def spine(s):
        return .055 * max(0, s - .25) ** 1.6 * np.sin(t * 2.3 * beat - s * 3.2) * 2.6

    def P(s, h):
        return ((.45 - s) * L, (spine(s) + h) * L)

    c.save()
    c.translate(x, y)
    c.rotate(rot)
    g = skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear(
        [(0, -.12 * L), (0, .12 * L)], [col(mix(body, light, .45)), col(body), col(dark)], [0, .42, 1]))
    flat = lambda k, al=1.0: paint(k, al * a)
    # flukes: two lobes, foreshortened by the tail beat
    fx, fy = P(1, 0)
    k = np.sin(t * 2.3 * beat - 3.9) * .55
    for sgn, shade in ((-1, .25), (1, .6)):
        v = sgn * (.095 + .03 * k * sgn)
        pts = [(fx + .03 * L, fy), (fx - .035 * L, fy + v * .35 * L), (fx - .115 * L, fy + v * L),
               (fx - .085 * L, fy + v * .42 * L), (fx - .062 * L, fy + .004 * L)]
        c.drawPath(smooth_path(pts), flat(mix(body, dark, shade)))
    # lower jaw (behind the head), hinged near the eye
    c.save()
    jx, jy = P(.27, .066)
    c.translate(jx, jy)
    c.rotate(3 + 17 * mouth)
    c.drawPath(smooth_path([(-.02 * L, -.012 * L), (.10 * L, -.010 * L), (.205 * L, -.006 * L), (.212 * L, .004 * L),
                            (.10 * L, .016 * L), (-.03 * L, .026 * L)]), flat(mix(body, dark, .55)))
    if mouth > .1:
        for i in range(11):
            c.drawCircle((.05 + i * .0145) * L, -.010 * L, .0036 * L, flat(0xFFE9E3D2, mouth))
    c.restore()
    hi = [P(s, -h) for s, h in zip(SX, TOP)]
    lo = [P(s, h) for s, h in zip(SX, BOT)]
    path = smooth_path(hi + lo[::-1])
    c.drawPath(path, g)
    c.save()
    c.clipPath(path, True)
    for s, v, w in WRINKLES:                                # prune-like skin behind the head
        h = float(np.interp(s, SX, TOP if v < 0 else BOT)) * v
        p0, p1 = P(s, h), P(s + w, h * .93)
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + .004 * L)
        c.drawPath(smooth_path([p0, mid, p1], False), paint(dark, .34 * a, stroke=max(1, .0032 * L)))
    for s, v, w, r in SCARS:
        px, py = P(s, .09 * v)
        c.drawLine(px, py, px - w * L, py + r * w * L, paint(light, .22 * a, stroke=max(1, .0022 * L)))
    mx, my = P(.30, .047)                                   # mouth line
    c.drawPath(smooth_path([P(.03, .045), P(.15, .052), (mx, my)], False), paint(dark, .8 * a, stroke=.005 * L))
    c.drawPath(path, paint(light, rim * .28 * a, stroke=.035 * L, blur=.012 * L))
    c.restore()
    c.save()                                                # lit upper edge only
    c.clipRect(skia.Rect.MakeLTRB(-L, -L, L, -.035 * L))
    c.drawPath(path, paint(light, rim * a, stroke=max(1.5, .0045 * L)))
    c.restore()
    ex, ey = P(.265, .030)
    c.drawCircle(ex, ey, .0105 * L, flat(dark))
    c.drawCircle(ex, ey, .0062 * L, flat(AMBER))
    c.drawCircle(ex + .001 * L, ey, .0032 * L, flat(0xFF000000))
    fl = np.sin(t * 1.3) * 9                                # flipper
    qx, qy = P(.36, .068)
    c.translate(qx, qy)
    c.rotate(fl + 12)
    c.drawPath(smooth_path([(.03 * L, -.01 * L), (-.03 * L, .058 * L), (-.085 * L, .085 * L), (-.078 * L, .045 * L), (-.035 * L, -.004 * L)]),
               flat(mix(body, dark, .5)))
    c.restore()


def squid(c, x, y, s, t, ang=0.0, a=1.0):
    """Glowing squid swimming mantle-first towards +x."""
    k1, k2 = 0xFFE4576B, 0xFF7C2340
    glow(c, x, y, 260 * s, k1, .30 * a)
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(s, s)
    for i in range(8):
        oy = (i - 3.5) * 7
        pts = [(-40 - j * 24, oy * (1 + .12 * j) + np.sin(t * 7 - j * .8 + i) * 3.5 * j) for j in range(7)]
        c.drawPath(smooth_path(pts, False), paint(mix(k1, k2, .35), a, stroke=8 - abs(i - 3.5)))
    c.drawPath(smooth_path([(125, 0), (92, -52), (62, -16), (62, 16), (92, 52)]), paint(k2, a))
    pq = skia.Paint(AntiAlias=True, Alphaf=a, Shader=skia.GradientShader.MakeLinear([(0, -32), (0, 32)], [col(0xFFFF9AA0), col(k2)]))
    c.drawPath(smooth_path([(128, 0), (70, -26), (0, -30), (-46, -19), (-46, 19), (0, 30), (70, 26)]), pq)
    c.drawCircle(-24, 2, 13, paint(0xFFFFE7B0, a))
    c.drawCircle(-22, 2, 6, paint(0xFF1A0A10, a))
    c.restore()


def water(c, t, depth, rays=1.0):
    """depth 0 = just under the surface, 1 = the dark."""
    top = mix(mix(0xFF2E93A8, 0xFF0E3A5C, depth * 2), 0xFF050B16, depth * 2 - 1) if depth > .5 else mix(0xFF2E93A8, 0xFF0E3A5C, depth * 2)
    bot = mix(0xFF0B3350, 0xFF02050B, depth * 1.6)
    vgrad(c, [(0, top), (.55, mix(top, bot, .7)), (1, bot)])
    k = rays * clamp(1 - depth * 1.25)
    if k > 0:
        for i in range(7):
            x = 80 + i * 165 + 50 * np.sin(t * .35 + i * 1.7)
            w = 46 + 24 * np.sin(t * .5 + i)
            p = skia.Path()
            p.addPoly([(x, -40), (x + w, -40), (x + w * 3.2 - 330, 1500), (x - 330 - w, 1500)], True)
            q = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22),
                           Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1450)], [col(0xFFBFF3EE, .22 * k), col(0xFFBFF3EE, 0)]))
            c.drawPath(p, q)
    particles(c, t, 70, 5, 0xFFCFE6EE, vx=-18, vy=14, a=.42)


def sonar(c, x, y, q, rot=0):
    for i in range(4):
        r = 60 + 560 * q - i * 52
        if r > 50:
            c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), rot - 17, 34, False,
                      paint(0xFF9FE8F2, .6 * (1 - q) * (1 - i * .2), stroke=5, blur=2))


# ----------------------------------------------------------------- beats ---
def eye(c, t, u, b):
    """Close-up. The first frame is also the grid thumbnail, so the question is on it."""
    c.save()
    z = 1 + .07 * u
    c.translate(540, 800); c.scale(z, z); c.translate(-540, -800)
    vgrad(c, [(0, 0xFF101C2A), (.42, 0xFF2B4056), (.75, 0xFF0D1824), (1, 0xFF05090F)], -100, H + 100, -100, W + 100)
    glow(c, 420, 620, 800, 0xFF5E86A6, .30)
    r = np.random.default_rng(12)
    for i in range(46):                                     # skin folds sweeping around the eye
        s = -1 if i % 2 else 1
        d = 120 + 30 * (i // 2) + r.uniform(-7, 7)
        w = 380 + d * 1.15
        pts = [(540 + w * k, 860 + s * d * (1 - .62 * abs(k) ** 1.7) + r.uniform(-7, 7)) for k in np.linspace(-1, 1, 9)]
        al = .55 * clamp(1.15 - d / 830)
        c.drawPath(smooth_path(pts, False), paint(0xFF050A11, al, stroke=r.uniform(4, 11), blur=2))
        c.drawPath(smooth_path([(px, py + 9) for px, py in pts], False), paint(0xFF86A9C2, al * .3, stroke=3, blur=1.5))
    blink = 1 - .96 * np.exp(-((t - 2.9) / .085) ** 2)
    o = (.92 + .08 * np.sin(t * 1.2)) * blink
    lid = lambda e, g=0: smooth_path([(330 - g, 870), (430, 870 - 78 * e - g), (545, 870 - 104 * e - g), (665, 870 - 70 * e - g), (752 + g, 884),
                                      (655, 884 + 58 * e + g), (540, 884 + 76 * e + g), (425, 880 + 56 * e + g)])
    c.drawPath(lid(1.05, 26), paint(0xFF04070C, .85, blur=12))
    eye_p = lid(o)
    c.save()
    c.clipPath(eye_p, True)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF1B0E06))
    dx = 14 * np.sin(t * .8)
    ir = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((545 + dx, 876), 124, [col(0xFFFFE39A), col(AMBER), col(0xFF9A4F12), col(0xFF2A1206)],
                                                                         [.1, .45, .8, 1]))
    c.drawCircle(545 + dx, 876, 124, ir)
    for i in range(56):
        an = i * 6.283 / 56
        c.drawLine(545 + dx + 44 * np.cos(an), 876 + 34 * np.sin(an), 545 + dx + 116 * np.cos(an), 876 + 116 * np.sin(an), paint(0xFF6B3208, .35, stroke=2.5))
    c.drawOval(skia.Rect.MakeXYWH(545 + dx - 50, 876 - 33, 100, 66), paint(0xFF040203))
    c.drawCircle(588 + dx, 838, 15, paint(0xFFFFFFFF, .92, blur=2))
    c.drawCircle(503 + dx, 905, 7, paint(0xFFFFFFFF, .5, blur=2))
    c.drawPath(eye_p, paint(0xFF000000, .75, stroke=34, blur=14))
    c.restore()
    glow(c, 545, 876, 420, AMBER, .20 * blink)
    c.restore()
    particles(c, t, 40, 9, 0xFFCFE6EE, vx=-10, vy=12, a=.35)
    vignette(c, .7)
    a = 1 - ramp(t, b.end(0) + .15, .35)
    if a > 0:
        text(c, "10 losses in a row.", 540, 385, 92, INK, a=a, shadow=14)
        text(c, "-40%  or  -9.6%?", 540, 500, 92, AMBER, a=a, shadow=14)
    for i, (s, k) in enumerate((("-40%", RED), ("-9.6%", GREEN))):
        q = out(ramp(t, b.cue(i + 1) + .45, .3))
        if q > 0:
            text(c, s, 300 + 480 * i, 420 + 30 * (1 - q), 112, k, a=q, shadow=16)


def dive(c, t, u, b):
    q = smooth(ramp(t, .1, b.dur - .3))
    water(c, t, q * .96)
    sy = 250 - 1500 * smooth(ramp(t, 0, b.dur * .6))
    if sy > -400:                                           # the surface slides up out of frame
        vgrad(c, [(0, 0xFF3A2C4E), (.6, 0xFFD9774B), (1, 0xFFFFC978)], sy - 700, sy)
        pts = [(x, sy + 12 * np.sin(x * .012 + t * 2)) for x in range(-40, W + 80, 60)]
        c.drawPath(smooth_path(pts, False), paint(0xFFFFE6B8, .9, stroke=7, blur=3))
    r = np.random.default_rng(2)
    for _ in range(36):
        bx, by, s = r.uniform(120, 620), r.uniform(0, 1), r.uniform(3, 12)
        yy = 1250 - ((by + t * .35) % 1) * 1150
        c.drawCircle(bx + 14 * np.sin(t * 3 + by * 9), yy, s, paint(0xFFD8F4F7, .5 * (1 - q), stroke=2))
    whale(c, lerp(430, 560, q), lerp(700, 800, q), 860, t, rot=lerp(38, 62, q), body=mix(0xFF4A6D86, 0xFF1D2C3E, q),
          light=mix(0xFFC9EEF0, 0xFF6C93B0, q), rim=lerp(1, .8, q), beat=1.4)
    vignette(c, .35 + .3 * q)
    text(c, f"{int(round(q * 1000, -1)):,} m", 985, 330, 84, INK, align="right", shadow=10)
    text(c, "deep", 985, 380, 36, INK, "medium", a=.75, align="right", shadow=8)




def hunt(c, t, u, b):
    """Three misses. Each costs a small slice of air."""
    water(c, t + 9, .97, 0)
    glow(c, 540, 820, 800, 0xFF1F4E72, .32)
    cues = [b.cue(0) + .55, b.cue(1) + .3, b.cue(2) + .5]
    lunge = sum(np.exp(-((t - k) / .26) ** 2) for k in cues)
    n = sum(ramp(t, k + .1, .3) for k in cues)
    wx, wy = 330 + 95 * lunge, 860 + 16 * np.sin(t * 1.4) - 60 * np.exp(-((t - cues[1]) / .3) ** 2) + 50 * np.exp(-((t - cues[2]) / .3) ** 2)
    # the squid waits ahead, then jets away and another one drifts in
    ys = [840, 740, 930]
    for i, k in enumerate(cues):
        prev = cues[i - 1] + .35 if i else -1
        q = ramp(t, prev, max(.3, k - prev - .1))
        if t < prev or t > k + .9:
            continue
        e = max(0, t - k + .05)
        x = lerp(1250, 905, out(q)) + 1900 * e ** 1.6
        y = ys[i] + 10 * np.sin(t * 3) + (-1) ** i * 420 * e
        squid(c, x, y, .95, t, ang=(-1) ** i * 14 * min(1, e * 5))
        if 0 < e < .7:
            for j in range(9):
                c.drawCircle(905 - 26 * j * e, ys[i] + 22 * np.sin(j * 2.1), 9 + 40 * e, paint(0xFF2A1030, .5 * (1 - e / .7), blur=12))
    sonar(c, wx + 360, wy - 20, (t * .9) % 1)
    whale(c, wx, wy, 760, t, rot=-2 + 3 * np.sin(t), mouth=clamp(lunge), body=0xFF2B425A, light=0xFF9CC4DC, beat=1.5)
    vignette(c, .6)
    meter(c, 190, 330, 700, 62, 1 - .03 * n, label="Air", value=f"{100 - 3 * n:.0f}%")
    dots(c, 10, n, 540, 455)


def patient(c, t, u, b):
    """It keeps going: the misses fill up and there is still plenty of air."""
    water(c, t + 20, .9, 0)
    glow(c, 620, 800, 850, 0xFF2A6A8C, .34)
    n = 3 + 7 * smooth(ramp(t, .3, b.dur - 1.1))
    for i in range(3):                                      # seabed ridges, parallax
        k = .5 + i * .35
        pts = [(x, 1290 + i * 90 + 46 * np.sin((x + t * 90 * k) * .006 + i * 2)) for x in range(-60, W + 120, 60)]
        c.drawPath(smooth_path([(-80, H + 60)] + pts + [(W + 120, H + 60)]), paint(mix(0xFF0D2233, 0xFF02060B, i / 2)))
    whale(c, 520 + 24 * np.sin(t * .8), 850 + 22 * np.sin(t * 1.1), 900, t, rot=-3 + 2 * np.sin(t * .9), body=0xFF314A63, light=0xFFA7CDE2, beat=1.2)
    vignette(c, .55)
    meter(c, 190, 330, 700, 62, 1 - .03 * n, label="Air", value=f"{100 - 3 * n:.0f}%")
    dots(c, 10, n, 540, 455)


def trades(c, t, b, risk, start, each, tint):
    n = clamp((t - start) / each, 0, 10)
    done = int(n)
    left = (1 - risk) ** done * (1 - risk * out(clamp((n - done) * 2.5)) if done < 10 else 1)
    sh = 7 * np.exp(-((n - done) * 5)) if 0 < n < 10 and risk > .02 else 0
    grid_bg(c, t, tint, .06 + .22 * (1 - left) / .4)
    c.save()
    c.translate(sh * np.sin(t * 90), 0)
    meter(c, 190, 330, 700, 62, left, label="Account", value=f"{left * 100:.1f}%")
    dots(c, 10, n, 540, 455)
    y0, sc, v = 590, 1500, 1.0
    c.drawLine(70, y0, 1010, y0, skia.Paint(AntiAlias=True, Color=col(INK, .45), StrokeWidth=3, Style=skia.Paint.kStroke_Style,
                                           PathEffect=skia.DashPathEffect.Make([16, 14], 0)))
    for i in range(10):
        v2 = v * (1 - risk)
        candle(c, 130 + i * 80, y0 + (1 - v) * sc, y0 + (1 - v2) * sc, 46, clamp((n - i) * 2.5), wick=8)
        v = v2
    c.restore()
    return n


def chart5(c, t, u, b):
    n = trades(c, t, b, .05, b.cue(1) + .1, (b.end(2) - b.cue(1) - .5) / 10, RED)
    q = out(ramp(t, .1, .35))
    text(c, "Risk 5% per trade", 540, 236, 50, INK, "medium", q)
    q = out(ramp(n, 9.6, .4))
    if q:
        text(c, "-40%", 300, 1230, 150, RED, a=q, shadow=20)
    vignette(c, .4)


def chart1(c, t, u, b):
    n = trades(c, t, b, .01, b.cue(0) + .3, .24, GREEN)
    text(c, "Risk 1% per trade", 540, 236, 50, INK, "medium", out(ramp(t, .1, .35)))
    q = out(ramp(t, b.cue(1) + .5, .35))
    if q:
        text(c, "-9.6%", 540, 1120 - 30 * q, 170, GREEN, a=q, shadow=20)
        text(c, "same 10 losses", 540, 1170, 42, MUTED, "medium", q)
    vignette(c, .4)


def climb(c, t, u, b):
    """What it takes to get back: two walls."""
    grid_bg(c, t, AMBER, .07)
    text(c, "Gain needed to get back", 540, 330, 54, INK, "medium", out(ramp(t, .05, .3)))
    base = 1180
    for i, (nm, left, k) in enumerate((("Risked 5%", LEFT5, RED), ("Risked 1%", LEFT1, GREEN))):
        need = 1 / left - 1
        q = out(ramp(t, b.cue(i) + .35, .9))
        x, h = 310 + i * 460, 980 * need * q
        c.drawRect(skia.Rect.MakeLTRB(x - 120, base - h, x + 120, base), paint(k, .4, blur=26))
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 120, base - h, x + 120, base), 8, 8, paint(k))
        for j in range(1, int(h / 46) + 1):
            c.drawLine(x - 120, base - j * 46, x + 120, base - j * 46, paint(0xFF05080D, .4, stroke=3))
        if q > 0:
            text(c, f"+{need * q * 100:.0f}%", x, base - h - 34, 100, k, a=min(1, q * 3), shadow=14)
        text(c, nm, x, base + 62, 42, INK, "medium", .9)
    c.drawLine(110, base, 970, base, paint(INK, .6, stroke=4))
    vignette(c, .4)


def surface(c, t, u, b):
    """Back up with air to spare."""
    y = 905
    vgrad(c, [(0, 0xFF1B2340), (.38, 0xFF6A4468), (.72, 0xFFE2804F), (1, 0xFFFFCB7D)], 0, y + 40)
    glow(c, 740, y - 60, 560, 0xFFFFB45E, .6)
    c.drawCircle(740, y - 60 + 12 * u, 92, paint(0xFFFFEFC2))
    for i in range(9):
        cx = (i * 190 + t * 9 * (1 + i % 3)) % 1400 - 160
        c.drawOval(skia.Rect.MakeXYWH(cx, 430 + 47 * (i % 6), 330 - 20 * i, 15 + 3 * (i % 3)), paint(0xFFFFC9A0, .28, blur=12))
    rise = smooth(ramp(t, .1, 1.3))
    wx, wy = 430 + 22 * t, y + lerp(190, 42, rise) + 7 * np.sin(t * 1.5)
    bl = t - 1.25                                           # the blow leans forward, as a sperm whale's does
    if bl > 0:
        r = np.random.default_rng(3)
        for _ in range(170):
            v, an, dl, s = r.uniform(.5, 1), r.uniform(-1.27, -.82), r.uniform(0, .55), r.uniform(5, 22)
            e = bl - dl
            if 0 < e < 2.4:
                d = 430 * v * (1 - np.exp(-2.6 * e))
                c.drawCircle(wx + 340 + np.cos(an) * d + 26 * e, wy - 62 + np.sin(an) * d + 52 * e * e, s * (.6 + e), paint(0xFFFFEBD2, .30 * (1 - e / 2.4), blur=7))
    whale(c, wx, wy, 840, t, rot=-3 * rise, body=0xFF2A3346, light=0xFFFFC58C, dark=0xFF0A0F1A, beat=.8)
    top = lambda k, o: [(x, y + o + k * np.sin(x * .011 + t * 1.7 + o)) for x in range(-60, W + 120, 60)]
    for o, k, k1, al in ((10, 8, 0xFF7A4B5C, .78), (70, 11, 0xFF2C3450, .88), (160, 14, 0xFF141C32, .95)):
        c.drawPath(smooth_path([(-90, H + 90)] + top(k, o) + [(W + 120, H + 90)]), paint(k1, al))
        c.drawPath(smooth_path(top(k, o), False), paint(0xFFFFC98A, .5, stroke=4, blur=2))
    r = np.random.default_rng(6)
    for _ in range(60):                                     # sun glitter
        gy = r.uniform(0, 1)
        gx = 740 + r.normal(0, 60 + 130 * gy)
        c.drawLine(gx - 16, y + 24 + gy * 430, gx + 20 + 26 * gy, y + 24 + gy * 430, paint(0xFFFFD79A, .55 * abs(np.sin(t * 2 + gx)), stroke=4, blur=1.5))
    vignette(c, .4)
    q = out(ramp(t, .8, .5))
    meter(c, 190, 330, 700, 62, .70, label="Air left", value="70%", a=q)


def end(c, t, u, b):
    water(c, t + 40, .8, 0)
    glow(c, 540, 700, 800, 0xFF21567A, .35)
    whale(c, lerp(-250, 560, out(ramp(t, 0, 2.2))) + 14 * t, 1040 + 12 * np.sin(t * 1.3), 560, t, body=0xFF35506A, light=0xFFA7CDE2, beat=1.3)
    vignette(c, .55)
    q = out(ramp(t, .15, .4))
    c.drawRoundRect(skia.Rect.MakeXYWH(300, 428, 56, 9), 3, 3, paint(AMBER, q))
    text(c, "BUILD DIFFERENT", 376, 447, 44, INK, "medium", q, "left")
    text(c, "Follow for more", 540, 610 + 24 * (1 - q), 112, INK, a=q, shadow=14)
    text(c, "@builddifferent.trading", 540, 690, 44, AMBER, "medium", out(ramp(t, .4, .4)))
    text(c, "Illustrative math, not market data. Education only.", 540, 1290, 32, MUTED, "regular", out(ramp(t, .5, .4)))


def _hunt_sfx(b):
    ks = [b.cue(0) + .55, b.cue(1) + .3, b.cue(2) + .5]
    return [(.1, "sonar")] + [(k, "miss") for k in ks] + [(k, "whoosh") for k in ks]


def _chart5_sfx(b):
    s, e = b.cue(1) + .1, (b.end(2) - b.cue(1) - .5) / 10
    return [(0, "whoosh")] + [(s + i * e, "thud") for i in range(10)] + [(s + 10 * e, "boom")]


BEATS = [
    {"say": "Ten losses in a row. One trader loses forty percent. Another, under ten. A whale shows you why.",
     "show": {"One trader loses forty percent.": "One trader loses 40%.", "Another, under ten.": "Another, under 10%."},
     "draw": eye, "sfx": [(0, "boom"), (5.6, "whale")]},
    {"say": "A sperm whale hunts in the deep, in total darkness, on a single breath.", "draw": dive, "fade": .5,
     "sfx": [(0, "splash"), (.4, "bubbles"), (2.4, "whale")]},
    {"say": "Down there, it can miss. And miss. And miss again.", "gap": .5, "pad": .6, "draw": hunt, "sfx": _hunt_sfx},
    {"say": "But no single miss costs it much air. So it can keep hunting.", "draw": patient, "sfx": [(.6, "sonar"), (2.6, "whale")]},
    {"say": "Now look at your trades. Five percent on every trade. Ten losses, and forty percent of your account is gone.",
     "show": {"Five percent on every trade.": "5% on every trade.", "Ten losses, and forty percent of your account is gone.": "10 losses, and 40% of your account is gone."},
     "draw": chart5, "pad": .6, "sfx": _chart5_sfx},
    {"say": "Same ten losses, at one percent? You're down nine point six.",
     "show": {"Same ten losses, at one percent?": "Same 10 losses, at 1%?", "You're down nine point six.": "You're down 9.6%."},
     "draw": chart1, "pad": .7, "sfx": lambda b: [(b.cue(0) + .3 + i * .24, "tick") for i in range(10)] + [(b.cue(1) + .5, "chime")]},
    {"say": "The first trader needs sixty-seven percent to get back. The second needs about eleven.",
     "show": {"The first trader needs sixty-seven percent to get back.": "The first trader needs +67% to get back.", "The second needs about eleven.": "The second needs about +11%."},
     "draw": climb, "sfx": lambda b: [(b.cue(0) + .3, "whoosh"), (b.cue(1) + .3, "chime")]},
    {"say": "You can't avoid the misses. You can choose what each one costs.", "draw": surface, "fade": .5, "pad": .7,
     "sfx": [(.5, "splash"), (1.25, "splash"), (3.0, "whale")]},
    {"say": "Follow Build Different for more.", "show": {"Follow Build Different for more.": ""}, "draw": end, "min": 3.0, "sfx": [(.2, "chime")]},
]
