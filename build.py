#!/usr/bin/env python3
"""Build Different daily post tool.

  python3 build.py next [--date YYYY-MM-DD]   Render the next unposted post into posts/<date>-<id>/
  python3 build.py render <id> [--out DIR]    Render one post (preview)
  python3 build.py sheet <id> [...]           Contact sheet of all slides for quick review
  python3 build.py urls <dir>                 Public image URLs for a rendered post folder
  python3 build.py mark <id> --date D --dir DIR [--result TEXT]   Record a published post
  python3 build.py status                     How many posts are left in the queue
  python3 build.py check                      Validate every post in the library
  python3 build.py reel [--id ID] [--date D]  Make today's Reel (reels/<date>-<id>.mp4) from a lesson's reel script:
                                              part 2 of the last Reel's pair if one is due, else the oldest
                                              carousel posted before today that has no Reel yet
  python3 build.py reel-preview <id>           Still frames of a lesson's (or meme's) Reel for review (preview/reel-<id>/)
  python3 build.py mark-reel <id> --date D --file F [--result TEXT]   Record a published Reel
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bd import render  # noqa: E402

LIB = os.path.join(HERE, "content", "library.json")
POSTED = os.path.join(HERE, "content", "posted.json")
REELS = os.path.join(HERE, "content", "reels.json")
CONFIG = os.path.join(HERE, "content", "config.json")
MEMES = os.path.join(HERE, "content", "memes.json")


def memes_by_id(approved_only=False):
    return {m["id"]: m for m in load(MEMES, []) if m.get("approved") or not approved_only}

TYPES = set(render.SLIDES)
CHART_KINDS = set(render.CHARTS)


def story_ids(ready_only=False):
    """Story Reels (content/stories/<id>.py) in order. A story with "hold": True in META is never picked."""
    import glob
    ids = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HERE, "content", "stories", "story-*.py")))
    if not ready_only:
        return ids
    have = {r["id"] for r in load(REELS, [])}
    return [i for i in ids if i not in have and not re.search(r'^\s*"hold":\s*True', open(
        os.path.join(HERE, "content", "stories", i + ".py"), encoding="utf-8").read(), re.M)]


def validate_story(mod, sid, lib):
    """Problems with a story's text (empty list = fine). Its pictures still have to be looked at."""
    m, errs = mod.META, []
    if m.get("id") != sid:
        errs.append("META id must match the file name")
    if m.get("lesson") not in lib:
        errs.append("META lesson must be a lesson id (its numbers back the story)")
    if not m.get("title") or not m.get("caption") or not 1 <= len(m.get("hashtags", [])) <= 5:
        errs.append("needs a title, a caption and 1-5 hashtags")
    words = sum(len(b.get("say", "").split()) for b in mod.BEATS)
    if not 60 <= words <= 135:
        errs.append(f"narration is {words} words; aim for 60-135 (about 30-55 s)")
    return errs


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def ist_today():
    return (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date().isoformat()


_cmap = None


def supported(ch):
    global _cmap
    if _cmap is None:
        try:
            from fontTools.ttLib import TTFont
            path = next(os.path.join(d, "Poppins-Regular.ttf") for d in render.FONT_DIRS
                        if os.path.exists(os.path.join(d, "Poppins-Regular.ttf")))
            _cmap = set(TTFont(path).getBestCmap())
        except Exception:  # fontTools missing: skip the glyph check
            _cmap = set()
    return not _cmap or ord(ch) in _cmap or ch in "\n"


def slide_texts(sl):
    out = []
    for k in ("kicker", "title", "sub", "body", "callout", "formula", "label", "value", "center", "note", "cue"):
        if isinstance(sl.get(k), str):
            out.append(sl[k])
    out += [x for x in sl.get("items", []) if isinstance(x, str)]
    out += [x for x in sl.get("steps", []) if isinstance(x, str)]
    for card in sl.get("cards", []):
        out += [card.get("name", ""), card.get("result", ""), card.get("result_label", ""), card.get("pill", "")]
        for row in card.get("rows", []):
            out += [str(v) for v in row]
    for row in sl.get("cells", []):
        for c in row:
            out += [c.get("title", ""), c.get("sub", "")]
    ch = sl.get("chart") or {}
    out += [str(x) for x in ch.get("categories", [])]
    out += [ch.get("title", ""), ch.get("x_label", "")]
    out += [p.get("label", "") for p in ch.get("points", [])]
    out += [v.get("label", "") for v in ch.get("vlines", [])]
    out += [lv.get("label", "") for lv in ch.get("levels", [])]
    out += [s.get("name", "") for s in ch.get("series", [])]
    return out


def validate(post):
    errs = []
    for key in ("id", "label", "slides", "caption", "hashtags"):
        if key not in post:
            errs.append(f"missing '{key}'")
    if errs:
        return errs
    if "_" in post["id"]:
        errs.append("id must not contain underscores")
    if not 3 <= len(post["slides"]) <= 10:
        errs.append("a carousel needs 3-10 slides")
    if post["slides"][0]["type"] != "cover":
        errs.append("first slide must be a cover")
    if len(post["hashtags"]) > 5:
        errs.append("Instagram allows at most 5 hashtags")
    for i, sl in enumerate(post["slides"], 1):
        if sl.get("type") not in TYPES:
            errs.append(f"slide {i}: unknown type {sl.get('type')}")
        if sl.get("type") == "chart" and sl.get("chart", {}).get("kind") not in CHART_KINDS:
            errs.append(f"slide {i}: unknown chart kind")
        for t in slide_texts(sl):
            bad = sorted({c for c in t if not supported(c)})
            if bad:
                errs.append(f"slide {i}: characters not in the font: {' '.join(bad)} (in: {t[:40]}...)")
    try:
        render.caption_text(post)
    except ValueError as e:
        errs.append(str(e))
    return errs


def cmd_check(_):
    lib = load(LIB, {"posts": []})
    ids = set()
    bad = 0
    by_id = {p["id"]: p for p in lib["posts"]}
    for post in lib["posts"]:
        errs = validate(post) + validate_reel(post, by_id)
        if post["id"] in ids:
            errs.append("duplicate id")
        ids.add(post["id"])
        for e in errs:
            print(f"{post['id']}: {e}")
        bad += bool(errs)
    for m in load(MEMES, []):
        errs = validate_meme(m, by_id)
        if m["id"] in ids:
            errs.append("duplicate id")
        ids.add(m["id"])
        for e in errs:
            print(f"{m['id']}: {e}")
        bad += bool(errs)
    print(f"{len(lib['posts'])} posts and {len(load(MEMES, []))} memes checked, {bad} with problems")
    return 1 if bad else 0


def next_post():
    lib = load(LIB, {"posts": []})
    done = {p["id"] for p in load(POSTED, [])}
    for post in lib["posts"]:
        if post["id"] not in done:
            return post
    return None


def cmd_next(a):
    post = next_post()
    if post is None:
        print(json.dumps({"error": "queue empty: add posts to content/library.json"}))
        return 2
    errs = validate(post)
    if errs:
        print(json.dumps({"error": "invalid post", "id": post["id"], "problems": errs}, ensure_ascii=False))
        return 3
    date = a.date or ist_today()
    out = os.path.join(HERE, "posts", f"{date}-{post['id']}")
    files = render.render_post(post, out)
    cap = render.caption_text(post)
    with open(os.path.join(out, "caption.txt"), "w", encoding="utf-8") as f:
        f.write(cap + "\n")
    rel = [os.path.relpath(p, HERE) for p in files]
    print(json.dumps({"id": post["id"], "dir": os.path.relpath(out, HERE), "files": rel, "urls": urls_for(rel),
                      "caption": cap}, ensure_ascii=False, indent=1))
    return 0


def urls_for(rel_files):
    cfg = load(CONFIG, {})
    owner, repo, branch = cfg.get("github_owner"), cfg.get("repo"), cfg.get("branch", "main")
    if not owner or not repo:
        return []
    return [f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{p}" for p in rel_files]


def cmd_urls(a):
    d = os.path.join(HERE, a.dir) if not os.path.isabs(a.dir) else a.dir
    files = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
    print("\n".join(urls_for([os.path.relpath(os.path.join(d, f), HERE) for f in files])))
    return 0


def cmd_render(a):
    lib = load(LIB, {"posts": []})
    post = next((p for p in lib["posts"] if p["id"] == a.id), None)
    if post is None:
        print("no such post")
        return 1
    errs = validate(post)
    for e in errs:
        print("WARNING:", e)
    out = a.out or os.path.join(HERE, "preview", post["id"])
    for pth in render.render_post(post, out):
        print(pth)
    return 0


def cmd_sheet(a):
    lib = load(LIB, {"posts": []})
    for pid in a.ids:
        post = next(p for p in lib["posts"] if p["id"] == pid)
        out = os.path.join(HERE, "preview", pid)
        files = render.render_post(post, out)
        thumbs = [Image.open(f).resize((360, 450)) for f in files]
        sheet = Image.new("RGB", (len(thumbs) * 370 + 10, 470), (40, 40, 40))
        for i, t in enumerate(thumbs):
            sheet.paste(t, (10 + i * 370, 10))
        path = os.path.join(HERE, "preview", f"sheet-{pid}.jpg")
        sheet.save(path, quality=88)
        print(path)
    return 0


def cmd_mark(a):
    posted = load(POSTED, [])
    d = os.path.join(HERE, a.dir) if not os.path.isabs(a.dir) else a.dir
    files = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
    posted.append({"id": a.id, "date": a.date, "dir": os.path.relpath(d, HERE),
                   "slides": len(files), "result": a.result or "published"})
    save(POSTED, posted)
    print(f"recorded {a.id} for {a.date}")
    return 0


def reel_candidate(today, reels, posted, lib, want_id=None):
    """Which lesson gets today's Reel.
    1. `want_id` if given.
    2. Part 2 of a pair: if the last Reel's script names a `next` lesson that has no Reel yet.
       Then the first story Reel that is ready (content/stories/), if there is one.
    3. An approved, unused meme (content/memes.json), when the last Reel was not a meme.
    4. Otherwise the oldest carousel posted before today that has no Reel yet.
    5. Otherwise the earliest unposted library lesson with a reel script."""
    have = {r["id"] for r in reels}
    memes = memes_by_id()
    if want_id:
        return want_id if want_id in lib or want_id in memes or want_id in story_ids() else None
    if reels:
        nxt = lib.get(reels[-1]["id"], {}).get("reel", {}).get("next")
        if nxt and nxt not in have and nxt in lib:
            return nxt
    stories = story_ids(ready_only=True)                    # the daily format since January 2027
    if stories:
        return stories[0]
    if reels:
        # a meme after every finished pair or single Reel (never after a meme, never inside a pair)
        if reels[-1]["id"] not in memes:
            for mid in memes_by_id(approved_only=True):
                if mid not in have and memes[mid].get("lesson") in lib:
                    return mid
    def early_part2(lid):
        # never air a part 2 before its part 1 (that breaks part 1's "Part 2 is next" promise)
        prev = lib.get(lid, {}).get("reel", {}).get("prev")
        return lib.get(lid, {}).get("reel", {}).get("part") == 2 and prev in lib and prev not in have
    for p in posted:
        if p.get("dir") not in (None, "", "manual") and p["date"] < today and p["id"] not in have \
                and not early_part2(p["id"]):
            return p["id"]
    # 5. Reels now run more often than carousels: fall back to the earliest library lesson
    #    (not yet a carousel) that has a reel script and no Reel yet.
    done = {p["id"] for p in posted}
    for lid, post in lib.items():
        if lid not in have and lid not in done and post.get("reel") and not early_part2(lid):
            return lid
    return None


def reel_caption(post, lib):
    r = post.get("reel", {})
    extra = ""
    if r.get("part") == 1 and r.get("next_title"):
        extra = f"Part 1 of 2. Part 2 is next: {r['next_title'].rstrip('.')}. Follow so you don't miss it."
    elif r.get("part") == 2 and r.get("prev") in lib and lib[r["prev"]].get("reel"):
        extra = "Part 2 of 2. Missed part 1? It's on the profile: " + lib[r["prev"]]["reel"]["hook"].replace("**", "")
    return render.caption_text(dict(post, caption=post["caption"].strip() + ("\n\n" + extra if extra else "")))


def validate_reel(post, lib):
    """Problems with a lesson's reel script (empty list = fine)."""
    r = post.get("reel")
    if not r:
        return []
    errs = []
    if not isinstance(r.get("hook"), str) or len(r["hook"].replace("**", "").split()) > 16:
        errs.append("reel: hook missing or longer than 16 words")
    cs = r.get("chart_slide")
    if cs and not (1 <= cs <= len(post["slides"]) and post["slides"][cs - 1]["type"] == "chart"):
        errs.append("reel: chart_slide must point at a chart slide")
    if r.get("chart"):
        if r["chart"].get("kind") not in CHART_KINDS:
            errs.append("reel: unknown chart kind")
        if not r.get("chart_note"):
            errs.append("reel: an inline chart needs a chart_note saying what it is (math, simulation, ...)")
    scenes = r.get("scenes", [])
    if not 1 <= len(scenes) <= 2:
        errs.append("reel: needs 1 or 2 scenes after the hook")
    texts = [r.get("hook", ""), r.get("kicker", ""), r.get("next_title", ""), r.get("chart_note", "")]
    if r.get("chart"):
        texts += slide_texts({"chart": r["chart"]})
    for sc in scenes:
        texts += [sc.get("kicker", "")] + sc.get("lines", [])
        big = sc.get("big", [])
        texts += big if isinstance(big, list) else [big]
        if "lines" in sc and not 2 <= len(sc["lines"]) <= 4:
            errs.append("reel: a lines scene needs 2-4 lines")
        if any(len(t.replace("**", "")) > 34 for t in sc.get("lines", [])):
            errs.append("reel: keep each line to 34 characters or fewer")
    if r.get("part") == 1 and not (r.get("next") in lib and r.get("next_title")):
        errs.append("reel: part 1 needs `next` (a lesson id) and `next_title`")
    if r.get("next") in lib and not lib[r["next"]].get("reel"):
        errs.append(f"reel: part 2 ({r['next']}) has no reel script yet")
    for t in texts:
        bad = sorted({c for c in t if not supported(c)})
        if bad:
            errs.append(f"reel: characters not in the font: {' '.join(bad)}")
    if not errs:
        from bd import short
        _, total = short.plan(post)
        if not 11 <= total <= 18.5:
            errs.append(f"reel: {total:.1f} s long; aim for 12-18 s (shorten or add text)")
    return errs


def validate_meme(m, lib):
    """Problems with a meme script (empty list = fine)."""
    errs = []
    if m.get("format") != "meme":
        errs.append('meme: needs "format": "meme"')
    if m.get("lesson") not in lib:
        errs.append("meme: `lesson` must be a lesson id (its numbers back the joke)")
    panels = m.get("panels", [])
    if len(panels) != 2 or not all(isinstance(pn.get("caption"), str) for pn in panels):
        errs.append("meme: needs exactly 2 panels, each with a caption")
    elif any(len(pn["caption"].replace("**", "").split()) > 12 for pn in panels):
        errs.append("meme: keep each panel caption to 12 words or fewer")
    b = m.get("board", {})
    rows = b.get("rows", [])
    if not (b.get("title") and 3 <= len(rows) <= 5 and 0 <= b.get("me", 0) < len(rows)):
        errs.append("meme: board needs a title, 3-5 rows and a valid `me` index")
    if any(len(r) > 22 for r in rows):
        errs.append("meme: keep board rows to 22 characters or fewer")
    punch = m.get("punch", [])
    if not 1 <= len(punch) <= 2:
        errs.append("meme: needs 1 or 2 punch lines (the lesson's point)")
    if not m.get("caption") or len(m.get("hashtags", [])) > 5:
        errs.append("meme: needs a caption and at most 5 hashtags")
    texts = [m.get("kicker", ""), b.get("title", "")] + rows + punch
    texts += [pn.get("caption", "") + pn.get("tag", "") for pn in panels]
    for t in texts:
        bad = sorted({c for c in t if not supported(c)})
        if bad:
            errs.append(f"meme: characters not in the font: {' '.join(bad)}")
    if not errs:
        from bd import short
        _, total = short.plan(lib[m["lesson"]], script=m)
        if not 10 <= total <= 18.5:
            errs.append(f"meme: {total:.1f} s long; aim for 10-18 s")
    return errs


def meme_caption(m):
    return render.caption_text({"id": m["id"], "caption": m["caption"], "hashtags": m.get("hashtags", [])})


def cmd_reel(a):
    from bd import reel, short
    today = a.date or ist_today()
    reels = load(REELS, [])
    if not a.force and any(r["date"] == today for r in reels):
        print(json.dumps({"error": f"a Reel is already recorded for {today}; not making another"}))
        return 5
    lib = {p["id"]: p for p in load(LIB, {"posts": []})["posts"]}
    pid = reel_candidate(today, reels, load(POSTED, []), lib, a.id)
    if pid is None:
        print(json.dumps({"error": "no lesson is waiting for a Reel" if not a.id else f"unknown lesson {a.id}"}))
        return 2
    if pid in story_ids():
        from bd import story
        mod = story.load(pid)
        errs = validate_story(mod, pid, lib)
        if errs:
            print(json.dumps({"error": "story problems", "id": pid, "problems": errs}, ensure_ascii=False))
            return 3
        path, secs = story.make(mod, os.path.join(HERE, "reels", f"{today}-{pid}.mp4"))
        cover = path[:-4] + ".jpg"                          # first frame, title area, wide crop for the LinkedIn link card
        import subprocess
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "crop=1080:565:0:430,scale=1200:628:flags=lanczos", "-frames:v", "1", "-q:v", "2", cover], check=True)
        problems = reel.check_specs(path)
        rel = os.path.relpath(path, HERE)
        print(json.dumps({"id": pid, "part": None, "kind": "story", "cover_url": urls_for([os.path.relpath(cover, HERE)])[0], "title": mod.META["title"], "file": rel,
                          "url": urls_for([rel])[0], "seconds": round(secs, 1),
                          "mb": round(os.path.getsize(path) / 1e6, 2), "problems": problems,
                          "caption": meme_caption(mod.META)}, ensure_ascii=False, indent=1))
        return 4 if problems else 0
    memes = memes_by_id()
    if pid in memes:
        m = memes[pid]
        errs = validate_meme(m, lib)
        if errs:
            print(json.dumps({"error": "meme script problems", "id": pid, "problems": errs}, ensure_ascii=False))
            return 3
        out = os.path.join(HERE, "reels", f"{today}-{pid}.mp4")
        path, secs = short.make_short(lib[m["lesson"]], out, script=m)
        problems = reel.check_specs(path)
        rel = os.path.relpath(path, HERE)
        print(json.dumps({"id": pid, "part": None, "kind": "meme", "file": rel, "url": urls_for([rel])[0],
                          "seconds": round(secs, 1), "mb": round(os.path.getsize(path) / 1e6, 2),
                          "problems": problems, "caption": meme_caption(m)}, ensure_ascii=False, indent=1))
        return 4 if problems else 0
    post = lib[pid]
    if not post.get("reel"):
        print(json.dumps({"error": f"{pid} has no reel script: write one (content/SCHEMA.md, 'Reel scripts'), "
                                   "run python3 build.py check, then run this again", "id": pid}))
        return 6
    errs = validate_reel(post, lib)
    if errs:
        print(json.dumps({"error": "reel script problems", "id": pid, "problems": errs}, ensure_ascii=False))
        return 3
    out = os.path.join(HERE, "reels", f"{today}-{pid}.mp4")
    path, secs = short.make_short(post, out)
    problems = reel.check_specs(path)
    rel = os.path.relpath(path, HERE)
    print(json.dumps({"id": pid, "part": post["reel"].get("part"), "file": rel, "url": urls_for([rel])[0],
                      "seconds": round(secs, 1), "mb": round(os.path.getsize(path) / 1e6, 2),
                      "problems": problems, "caption": reel_caption(post, lib)}, ensure_ascii=False, indent=1))
    return 4 if problems else 0


def cmd_reel_preview(a):
    from bd import short
    if a.id in story_ids():
        from bd import story
        files, beats, total = story.stills(story.load(a.id), [float(x) for x in (a.times or [])], os.path.join(HERE, "preview", f"reel-{a.id}"))
        print("\n".join(files))
        print(f"beats (start, length): {beats}; total {total:.1f} s")
        return 0
    lib = {p["id"]: p for p in load(LIB, {"posts": []})["posts"]}
    memes = memes_by_id()
    if a.id in memes:
        script = memes[a.id]
        post = lib.get(script.get("lesson"))
    else:
        post = lib.get(a.id)
        script = post.get("reel") if post else None
    if not post or not script:
        print("no reel script for", a.id)
        return 1
    scenes = short.build_scenes(post, script)
    starts, total = short.timeline(scenes)
    if a.id in memes:
        from bd import meme
        times = [0.0, meme.SWITCH - 0.3, meme.SWITCH + 0.5, starts[0] + scenes[0].duration - 0.5]
    else:
        times = [0.0, 0.7, starts[0] + scenes[0].duration - 0.5]
    times += [st + sc.duration - 0.6 for st, sc in zip(starts[1:], scenes[1:])]
    out_dir = os.path.join(HERE, "preview", f"reel-{a.id}")
    if os.path.isdir(out_dir):
        for f in os.listdir(out_dir):
            os.remove(os.path.join(out_dir, f))
    for pth in short.preview(post, times, out_dir, script=script):
        print(pth)
    return 0


def cmd_mark_reel(a):
    reels = load(REELS, [])
    reels.append({"id": a.id, "date": a.date, "file": a.file, "result": a.result or "published"})
    save(REELS, reels)
    print(f"recorded Reel {a.id} for {a.date}")
    return 0


def cmd_status(_):
    lib = load(LIB, {"posts": []})
    posted = load(POSTED, [])
    done = {p["id"] for p in posted}
    left = [p["id"] for p in lib["posts"] if p["id"] not in done]
    reels = load(REELS, [])
    lib_by_id = {p["id"]: p for p in lib["posts"]}
    nxt = reel_candidate(ist_today(), reels, posted, lib_by_id)
    scripted = [p["id"] for p in lib["posts"] if p.get("reel") and p["id"] not in {r["id"] for r in reels}]
    print(json.dumps({"posted": len(done), "remaining": len(left), "next": left[:3],
                      "reels_posted": len(reels), "next_reel": nxt,
                      "next_reel_has_script": bool(nxt and (nxt in memes_by_id() or nxt in story_ids() or lib_by_id[nxt].get("reel"))),
                      "stories_ready": story_ids(ready_only=True),
                      "unused_reel_scripts": len(scripted),
                      "lessons_without_reel": sum(1 for p in lib["posts"] if p["id"] not in {r["id"] for r in reels}),
                      "unused_memes_approved": sum(1 for k in memes_by_id(True) if k not in {r["id"] for r in reels}),
                      "memes_waiting_for_approval": [k for k, m in memes_by_id().items() if not m.get("approved")]},
                     indent=1))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("next")
    s.add_argument("--date")
    s = sub.add_parser("render")
    s.add_argument("id")
    s.add_argument("--out")
    s = sub.add_parser("sheet")
    s.add_argument("ids", nargs="+")
    s = sub.add_parser("urls")
    s.add_argument("dir")
    s = sub.add_parser("mark")
    s.add_argument("id")
    s.add_argument("--date", required=True)
    s.add_argument("--dir", required=True)
    s.add_argument("--result")
    sub.add_parser("status")
    sub.add_parser("check")
    s = sub.add_parser("reel")
    s.add_argument("--id")
    s.add_argument("--date")
    s.add_argument("--force", action="store_true", help="make one even if a Reel is recorded for today")
    s = sub.add_parser("reel-preview")
    s.add_argument("id")
    s.add_argument("times", nargs="*", help="stories only: seconds to capture (default: two per beat)")
    s = sub.add_parser("mark-reel")
    s.add_argument("id")
    s.add_argument("--date", required=True)
    s.add_argument("--file", required=True)
    s.add_argument("--result")
    a = ap.parse_args()
    return {"next": cmd_next, "render": cmd_render, "sheet": cmd_sheet, "urls": cmd_urls, "mark": cmd_mark,
            "status": cmd_status, "check": cmd_check, "reel": cmd_reel, "reel-preview": cmd_reel_preview,
            "mark-reel": cmd_mark_reel}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
