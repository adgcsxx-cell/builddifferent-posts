"""Story Reels: a narrated, illustrated 30-50 s film that explains one lesson through an animal (or nature) story.

Each episode is one Python file in content/stories/<id>.py with:

    META  = {"id", "lesson", "title", "caption", "hashtags"}
    BEATS = [{"say": "Sentence one. Sentence two.", "draw": fn, "pad": 0.5, "sfx": [(t, kind), ...]}, ...]

draw(c, t, u, b): skia canvas, seconds into the beat, progress 0-1, and the beat (b.dur, b.cue(i) = second at which
sentence i starts). This module supplies the shared toolkit (colours, text, meters, candles, blocks, glow,
particles), timing from the narration, captions, sound and encoding.
"""
import importlib.util
import multiprocessing
import os
import re
import subprocess
import tempfile

import numpy as np
import skia

from . import sound as A

W, H, FPS = 1080, 1920, 30
SAFE_TOP, SAFE_BOTTOM = 230, 1440           # Instagram's own buttons and caption cover the rest
CAP_Y = 1372                                # caption baseline
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMBER, INK, MUTED = 0xFFF2B441, 0xFFF4F1EA, 0xFF8E94A3
GREEN, RED, PANEL = 0xFF2BC48A, 0xFFEC6058, 0xFF141A24
_fonts = {}


# --------------------------------------------------------------- helpers ---
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ramp(t, start, dur):
    return clamp((t - start) / dur)


def smooth(q):
    q = clamp(q)
    return q * q * (3 - 2 * q)


def out(q):
    return 1 - (1 - clamp(q)) ** 3


def lerp(a, b, q):
    return a + (b - a) * q


def col(c, a=1.0):
    return skia.Color((c >> 16) & 255, (c >> 8) & 255, c & 255, int(255 * clamp(a)))


def mix(c1, c2, q):
    r = 0xFF000000
    for s in (16, 8, 0):
        r |= int(lerp((c1 >> s) & 255, (c2 >> s) & 255, clamp(q))) << s
    return r


def paint(c, a=1.0, stroke=0, blur=0, add=False):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    return p


def vgrad(c, stops, y0=0, y1=H, x0=0, x1=W):
    """Vertical gradient: stops = [(pos, colour), ...]."""
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [col(k) for _, k in stops],
                                                         [s for s, _ in stops]), Dither=True)
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), p)


def glow(c, x, y, r, colour, a=1.0):
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((x, y), r, [col(colour, a), col(colour, a * .35), col(colour, 0)],
                                                         [0, .35, 1]), BlendMode=skia.BlendMode.kPlus, Dither=True)
    c.drawCircle(x, y, r, p)


def font(weight, size):
    if weight not in _fonts:
        _fonts[weight] = skia.Typeface.MakeFromFile(os.path.join(HERE, "fonts", f"Poppins-{weight.title()}.ttf"))
    f = skia.Font(_fonts[weight], size)
    f.setSubpixel(True)
    return f


def text(c, s, x, y, size, colour=INK, weight="bold", a=1.0, align="center", shadow=0):
    f = font(weight, size)
    w = f.measureText(s)
    x -= {"center": w / 2, "right": w, "left": 0}[align]
    if shadow:
        c.drawString(s, x, y + 2, f, paint(0xFF000000, a * .8, blur=shadow))
    c.drawString(s, x, y, f, paint(colour, a))
    return w


def smooth_path(pts, closed=True):
    """Catmull-Rom curve through points."""
    n = len(pts)
    p = skia.Path()
    p.moveTo(*pts[0])
    for i in range(n if closed else n - 1):
        g = (lambda k: pts[k % n]) if closed else (lambda k: pts[max(0, min(n - 1, k))])
        a, b, d, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6,
                  d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, d[0], d[1])
    if closed:
        p.close()
    return p


def particles(c, t, n, seed, colour, vx=0, vy=0, size=(1, 4), a=.5, top=0, bottom=H, sway=12):
    """Drifting dust / marine snow / embers; loops seamlessly around the frame."""
    r = np.random.default_rng(seed)
    X, Y, S, P = r.uniform(0, W, n), r.uniform(0, 1, n), r.uniform(0, 1, n) ** 2, r.uniform(0, 6.28, n)
    h = bottom - top
    for x, y, s, p in zip(X, Y, S, P):
        k = .4 + s
        px = (x + vx * k * t + sway * np.sin(t * .7 + p)) % (W + 40) - 20
        py = top + (y * h + vy * k * t) % h
        c.drawCircle(px, py, lerp(*size, s), paint(colour, a * (.3 + .7 * s), blur=1 + 2 * s))


def grid_bg(c, t, tint=None, a=0.0):
    """The chart world: dark blueprint grid, optionally tinted (red for losses, amber or green for calm)."""
    vgrad(c, [(0, 0xFF0A0F18), (.5, 0xFF0B121D), (1, 0xFF070B12)])
    p = paint(0xFF5E7BA0, .09, stroke=1.5)
    off = (t * 6) % 90
    for x in range(0, W + 90, 90):
        c.drawLine(x, 0, x, H, p)
    for y in range(-90, H + 90, 90):
        c.drawLine(0, y + off, W, y + off, p)
    if tint:
        glow(c, W / 2, 760, 900, tint, a)


def meter(c, x, y, w, h, v, colour=AMBER, label=None, value=None, a=1.0, warn=.65):
    """Segmented bar: the same widget shows the animal's reserve (air, energy) and the trader's account."""
    k = mix(RED, colour, clamp((v - warn + .08) / .16)) if v < warn + .08 else colour
    glow(c, x + w * v / 2, y + h / 2, w * .6, k, .13 * a)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 9, 9)
    c.drawRRect(r, paint(0xFF05080D, .72 * a))
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 6, y + 6, w - 12, h - 12), 5, 5), True)
    c.drawRect(skia.Rect.MakeXYWH(x + 6, y + 6, (w - 12) * v, h - 12), paint(k, a))
    for i in range(1, 10):
        xx = x + 6 + (w - 12) * i / 10
        c.drawLine(xx, y, xx, y + h, paint(0xFF05080D, .55 * a, stroke=3))
    c.restore()
    c.drawRRect(r, paint(INK, .85 * a, stroke=3))
    if label:
        text(c, label, x, y - 20, 32, INK, "medium", a, "left", shadow=6)
    if value:
        text(c, value, x + w, y - 20, 38, k, "bold", a, "right", shadow=6)


def limb(c, pts, widths, p):
    """Tapered arm or leg through joints, drawn as one filled shape."""
    path = skia.Path()
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
        d = max(1e-6, np.hypot(x1 - x0, y1 - y0))
        nx, ny = (y1 - y0) / d, -(x1 - x0) / d
        seg = skia.Path()
        seg.addPoly([(x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1), (x1 - nx * w1, y1 - ny * w1),
                     (x0 - nx * w0, y0 - ny * w0)], True)
        c.drawPath(seg, p)
    for (x, y), w in zip(pts, widths):
        c.drawCircle(x, y, w, p)


def dots(c, n, done, cx, y, colour=RED, gap=52, r=13, a=1.0):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * gap
        q = clamp(done - i)
        c.drawCircle(x, y, r, paint(MUTED, .6 * a, stroke=2.5))
        if q > 0:
            glow(c, x, y, r * 3.2, colour, .35 * q * a)
            c.drawCircle(x, y, r * out(q), paint(colour, a))


def candle(c, x, y_open, y_close, w, q=1.0, a=1.0, wick=14):
    """One candle drawn from open towards close. Screen coordinates: lower y is a higher price."""
    if q <= 0:
        return
    yc = lerp(y_open, y_close, out(q))
    k = GREEN if y_close < y_open else RED
    top, bot = min(y_open, yc), max(y_open, yc)
    c.drawRect(skia.Rect.MakeLTRB(x - w / 2, top, x + w / 2, max(bot, top + 3)), paint(k, .5 * a, blur=14))
    c.drawLine(x, top - wick * q, x, bot + wick * q, paint(k, a, stroke=3))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - w / 2, top, x + w / 2, max(bot, top + 3)), 4, 4, paint(k, a))


def vignette(c, a=.55):
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H * .42), 1250, [col(0, 0), col(0, 0), col(0, a)], [0, .5, 1]),
                   Dither=True)
    c.drawRect(skia.Rect.MakeWH(W, H), p)


# ---------------------------------------------------------------- timing ---
class Beat:
    def __init__(self, spec, start, speed=None):
        from . import voice
        self.spec, self.start, self.clips = spec, start, []
        self.fade = spec.get("fade", .18)
        at = spec.get("lead", .25)
        for s in re.split(r"(?<=[.?!])\s+", spec.get("say", "").strip()):
            if s:
                y = voice.say(s, speed=speed or voice.SPEED)
                self.clips.append((at, s, y))
                at += len(y) / A.SR + spec.get("gap", .22)
        self.dur = max(at + spec.get("pad", .35), spec.get("min", 0))

    def cue(self, i):
        return self.clips[i][0]

    def end(self, i):
        return self.clips[i][0] + len(self.clips[i][2]) / A.SR


def captions(beats):
    """Short phrases (up to about 26 characters), timed by their share of the spoken sentence."""
    res = []
    for b in beats:
        for at, s, y in b.clips:
            s = b.spec.get("show", {}).get(s, s)
            if not s.strip():
                continue
            parts = []
            for clause in re.split(r"(?<=[,;:])\s+", s):        # break at commas, then split long clauses evenly
                if parts and len(parts[-1]) + len(clause) < 24:
                    parts[-1] += " " + clause
                    continue
                ws, k = clause.split(), -(-len(clause) // 27)
                cut = [""]
                for w in ws:
                    if len(cut) < k and len(cut[-1]) + len(w) / 2 > len(clause) / k:
                        cut.append("")
                    cut[-1] = (cut[-1] + " " + w).strip()
                parts += cut
            d, tot, t0 = len(y) / A.SR, sum(len(p) + 3 for p in parts), b.start + at
            for p in parts:
                t1 = t0 + d * (len(p) + 3) / tot
                res.append([t0, t1, p, b.keys])
                t0 = t1
            res[-1][1] += .15
    return res


def load(sid):
    path = os.path.join(HERE, "content", "stories", sid + ".py")
    spec = importlib.util.spec_from_file_location("story_" + re.sub(r"\W", "_", sid), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def plan(mod):
    beats, t = [], 0.0
    for s in mod.BEATS:
        b = Beat(s, t, mod.META.get("speed"))
        b.keys = {k.lower() for k in mod.META.get("keys", [])}
        hits = s.get("hits", [])
        b.hits = hits(b) if callable(hits) else hits
        b.dur = round(b.dur * FPS) / FPS
        beats.append(b)
        t += b.dur
    return beats, t


# ------------------------------------------------------------- rendering ---
def draw_frame(c, t, beats, caps, total):
    i = max(k for k, b in enumerate(beats) if b.start <= t + 1e-6)
    b = beats[i]
    lt = t - b.start
    c.clear(skia.ColorBLACK)
    c.save()
    e = [lt - h for h in b.hits if 0 <= lt - h < .5]        # hits: a short camera shake and punch-in on a moment
    if e:
        k = np.exp(-e[-1] * 9)
        c.translate(W / 2 + 16 * k * np.sin(e[-1] * 75), H / 2 + 12 * k * np.cos(e[-1] * 62))
        c.scale(1 + .045 * k, 1 + .045 * k)
        c.translate(-W / 2, -H / 2)
    b.spec["draw"](c, lt, lt / b.dur, b)
    c.restore()
    if i and lt < b.fade:                                   # cross-fade from the previous beat
        pb = beats[i - 1]
        c.saveLayerAlpha(None, int(255 * (1 - smooth(lt / b.fade))))
        pb.spec["draw"](c, pb.dur + lt, 1.0, pb)
        c.restore()
    for t0, t1, s, keys in caps:                            # big captions; key words and numbers in amber
        if t0 <= t < t1:
            size = 60
            while font("bold", size).measureText(s) > 900:
                size -= 2
            f = font("bold", size)
            words, sp = s.split(), f.measureText(" ")
            w = sum(f.measureText(x) for x in words) + sp * (len(words) - 1)
            q = out((t - t0) / .13)
            c.save()
            c.translate(W / 2, CAP_Y - 20)
            c.scale(.86 + .14 * q, .86 + .14 * q)
            x = -w / 2
            for wd in words:
                k = AMBER if wd.strip(".,?!").lower() in keys or any(ch.isdigit() for ch in wd) else INK
                c.drawString(wd, x, 20, f, paint(0xFF000000, .95 * q, stroke=13))
                c.drawString(wd, x, 24, f, paint(0xFF000000, .6 * q, blur=9))
                c.drawString(wd, x, 20, f, paint(k, q))
                x += f.measureText(wd) + sp
            c.restore()
    if total - t < .25:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(0xFF000000, .8 * (1 - (total - t) / .25)))


def stills(mod, times, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    beats, total = plan(mod)
    caps = captions(beats)
    res = []
    for t in (times or [b.start + b.dur * k for b in beats for k in (.3, .8)]):
        s = skia.Surface(W, H)
        draw_frame(s.getCanvas(), min(t, total - .3), beats, caps, total)
        p = os.path.join(out_dir, f"t{t:05.2f}.png")
        s.makeImageSnapshot().save(p, skia.kPNG)
        res.append(p)
    return res, [(round(b.start, 2), round(b.dur, 2)) for b in beats], total


# ----------------------------------------------------------------- sound ---
def _score(total, beats, seed=3):
    """Cinematic bed: low drone, slow minor chords and a soft heartbeat pulse."""
    bus, rng = A.Bus(total), np.random.default_rng(seed)
    n = bus.n
    t = np.arange(n) / A.SR
    drone = sum(np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * .11 * t + k)) / (k + 1)
                for k, f in enumerate((55, 82.4, 110, 164.8)))
    bus.add(drone * (.75 + .25 * np.sin(2 * np.pi * .07 * t)), 0, .05)
    bar = 4.0
    for i in range(int(total / bar) + 1):
        ch = A.CHORDS[i % 4]
        bus.add(A.pad_chord([A.hz(m) for m in ch["notes"][:4]], bar), i * bar, .26, -.2)
        bus.add(A.pad_chord([A.hz(m + 12) for m in ch["notes"][1:3]], bar), i * bar, .09, .3)
        for k, m in enumerate([ch["notes"][j] + 12 for j in (0, 2, 1, 3)]):
            bus.add(A.ep_note(A.hz(m), .8, .5), i * bar + k * 1.0, .05, -.4 + .27 * k)
        for b in (0, 2):
            bus.add(A.kick(.8, rng), i * bar + b, .16)
            bus.add(A.kick(.5, rng), i * bar + b + .26, .11)
    return bus.x


def _fx(kind, rng):
    SR = A.SR
    T = lambda d: np.arange(int(d * SR)) / SR
    if kind == "whale":                                     # two gliding calls
        t = T(2.6)
        f = 170 + 120 * np.sin(np.pi * t / 2.6) ** 2 + 6 * np.sin(2 * np.pi * 5 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + .35 * np.sin(2 * ph) + .15 * np.sin(3 * ph)) * np.sin(np.pi * t / 2.6) ** 1.5 * .2
    if kind == "sonar":
        t = T(1.6)
        y = np.zeros(len(t))
        for k in range(5):
            i = int(k * .13 * SR)
            y[i:] += np.sin(2 * np.pi * 1900 * t[: len(t) - i]) * np.exp(-t[: len(t) - i] * 60) * .28
        return y
    if kind == "miss":
        t = T(.45)
        return np.sin(2 * np.pi * np.cumsum(330 - 260 * t) / SR) * np.exp(-t * 7) * .3
    if kind == "thud":
        t = T(.3)
        return np.sin(2 * np.pi * np.cumsum(60 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 14) * .5
    if kind == "tick":
        t = T(.15)
        return np.sin(2 * np.pi * 620 * t) * np.exp(-t * 40) * .22
    if kind == "splash":
        t = T(1.8)
        return A._bp(rng.standard_normal(len(t)), 500, 6500) * (1 - np.exp(-t * 30)) * np.exp(-t * 2.6) * .4
    if kind == "bubbles":
        t, y = T(2.0), np.zeros(int(2.0 * SR))
        for _ in range(26):
            i, d = int(rng.uniform(0, 1.8) * SR), T(.07)
            s = np.sin(2 * np.pi * np.cumsum(rng.uniform(350, 900) * (1 + 6 * d)) / SR) * np.exp(-d * 55) * .12
            k = min(len(s), len(y) - i)
            y[i:i + k] += s[:k]
        return y
    if kind == "whoosh":
        return A.whoosh(rng, .6) * .22
    if kind == "boom":
        return A.impact(rng) * .7
    if kind == "chime":
        return A.bell(A.hz(76)) * .16
    if kind == "conch":                                     # shankh: a swelling horn note
        t = T(2.8)
        f = 233 * (1 - .10 * np.exp(-t * 5)) * (1 + .004 * np.sin(2 * np.pi * 5.5 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * ph) / k ** 1.15 for k in range(1, 8)) + .12 * A._bp(rng.standard_normal(len(t)), 400, 2200)
        return y * (1 - np.exp(-t * 5)) * np.clip((2.8 - t) / .9, 0, 1) * .13
    if kind == "drum":                                      # nagada: low war drum
        t = T(.9)
        y = np.sin(2 * np.pi * np.cumsum(58 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 5.5)
        return (y + .25 * A._lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 28)) * .55
    if kind == "hooves":
        y = np.zeros(int(3.2 * SR))
        for b in range(8):
            for o in (0, .11, .2):
                d, i = T(.09), int((b * .38 + o) * SR)
                y[i:i + len(d)] += A._bp(rng.standard_normal(len(d)), 140, 900) * np.exp(-d * 45) * .5
        return y
    if kind == "clash":
        t = T(1.1)
        return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1870, 7), (2730, 9), (4120, 12), (5360, 15))) * .06
    raise ValueError(f"unknown sound {kind}")


def soundtrack(beats, total, path):
    rng = np.random.default_rng(8)
    n = int(total * A.SR)
    vo, fx = np.zeros(n), A.Bus(total)
    for b in beats:
        for at, _, y in b.clips:
            i = int((b.start + at) * A.SR)
            vo[i:i + len(y)] += y[: n - i]
        sfx = b.spec.get("sfx", [])
        for at, kind in (sfx(b) if callable(sfx) else sfx):
            fx.add(_fx(kind, rng), b.start + at, 1.0, rng.uniform(-.25, .25))
    bed = _score(total, beats)[:, :n] + fx.x[:, :n]
    irl, irr = A.reverb_ir(1.6, 1.8)
    bed = bed + .35 * np.stack([A.signal.fftconvolve(bed[0], irl)[:n], A.signal.fftconvolve(bed[1], irr)[:n]])
    env = A.signal.sosfiltfilt(A.signal.butter(1, 2.5, "low", fs=A.SR, output="sos"), (np.abs(vo) > .02).astype(float))
    bed *= 1 - .5 * np.clip(env * 1.3, 0, 1)                # duck under the voice
    v = A._peak(A._hp(vo, 75), 3200, 2.5, .8)
    x = bed * .42 + np.stack([v, v]) * 1.05
    k = int(.5 * A.SR)
    x[:, -k:] *= np.linspace(1, 0, k)
    x *= .5 / np.max(np.abs(x))
    A._write(path, x)
    x *= 10 ** ((A.TARGET_LUFS - A.loudness(path)[0]) / 20)
    x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .2 * np.tanh((np.abs(x) - .5) / .2)), x)
    A._write(path, x)
    return A.loudness(path)


_job = {}


def _frame(i):
    s = skia.Surface(W, H)
    draw_frame(s.getCanvas(), i / FPS, _job["beats"], _job["caps"], _job["total"])
    return s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def make(mod, out_path):
    beats, total = plan(mod)
    caps = captions(beats)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        soundtrack(beats, total, wav)
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", wav, "-map", "0:v", "-map", "1:a",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "22", "-maxrate", "8M", "-bufsize", "16M", "-profile:v", "high", "-g", "60", "-colorspace", "bt709",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
             "-movflags", "+faststart", "-shortest", out_path], stdin=subprocess.PIPE)
        _job.update(beats=beats, caps=caps, total=total)
        with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
            for raw in pool.imap(_frame, range(int(round(total * FPS))), chunksize=4):
                ff.stdin.write(raw)
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("ffmpeg failed")
    return out_path, total
