# Daily posting runbook (@builddifferent.trading)

Posting mix (agreed with Ad on 2 Jan 2027: about 110 posts had brought 4 followers and almost no likes):
- **Animated story Reels only: Monday, Wednesday and Friday around 12:55 PM IST** (see "Story Reels" below). Mostly
  Mahabharata, about one in four an animal or nature story. On trial for 10 stories, then compare results with Ad.
- **Text Reels, memes and carousels are stopped.** Their steps below are kept only in case Ad restarts them. With no
  story ready, publish nothing that day.

Everything a fresh session needs is in this repository.

## Daily steps

1. `pip install --break-system-packages -q pillow numpy fonttools` if missing. Fonts: Poppins in
   `/usr/share/fonts/truetype/google-fonts` (or `fonts/` in this repo).
2. `python3 build.py status`. If fewer than 7 posts remain, write new ones first (see `content/SCHEMA.md`),
   append them to `content/library.json`, and run `python3 build.py check` until it reports 0 problems.
3. `python3 build.py next --date <today in IST>`. It prints the post id, folder, files, public URLs and caption.
4. **Look at every slide** (open the JPGs). Check that nothing overlaps or is cut off, the numbers are right and
   the text follows the content rules. Fix the spec and re-run if anything is off. Never publish a slide you
   haven't looked at.
5. `git add posts content && git commit -m "Post <id>" && git push` (if the push is rejected because the Reels job
   pushed first, `git pull --rebase` and push again).
6. Wait until every URL from step 3 returns HTTP 200 (raw.githubusercontent.com can lag a minute).
7. Publish with Zapier: app `InstagramBusinessCLIAPI`, action `publish_media_v2`
   (tool `instagram_for_business_publish_photo_s`) with
   `instagramPageId` = value in `content/config.json`, `media` = the URL list in slide order,
   `caption` = the printed caption. Publish once; if the call errors, do not retry blindly: check the profile first.
8. Share to Telegram (carousel days only): Zapier app `TelegramCLIAPI`, action `send_photo`
   (tool `telegram_send_photo`) with `chat_id` = `telegram_channel` from `content/config.json`, `photo` = the slide 1
   URL, `caption` = the lesson title, one or two lines from the caption, the Instagram post link and the disclaimer
   line. Once only; a Telegram failure never blocks marking the Instagram post.
9. `python3 build.py mark <id> --date <date> --dir <folder> --result "<post URL or result>"`, commit and push.
10. Report: one line with the lesson title and the post link.

## Reels (Monday, Wednesday, Friday around 12:55 PM IST)

A Reel is a 12-18 second video with one idea: a full-screen hook with the lesson's chart drawing itself in,
one or two short text beats, and a follow ending, over original generated sound. It is built from the lesson's
`reel` script (see "Reel scripts" in `content/SCHEMA.md`). Reels come in pairs where possible: part 1 ends with
"Follow for part 2", and the job always publishes that part 2 as the very next Reel.

1. Same setup as the daily steps, plus `pip install --break-system-packages -q scipy` and ffmpeg with libx264 and
   aac (`ffmpeg -hide_banner -encoders | grep -E "libx264|aac"`; `apt-get install -y ffmpeg` if missing).
2. `python3 build.py status` shows `next_reel` and whether it has a script. If it has none, write one in
   `content/library.json` following the schema (hook from the cover title, the lesson's chart, one or two beats
   using the lesson's own numbers; make it part 1 of a pair with a natural follow-up lesson when one fits, and give
   that lesson a part 2 script too). Run `python3 build.py check` until it reports 0 problems.
   Keep at least 8 unused scripts ahead (`unused_reel_scripts`); write more when it drops below that.
   Reels can use lessons that are not yet carousels (`reel_candidate` falls back to the library). When
   `lessons_without_reel` drops below 10, write new full lessons (carousel spec plus reel script) following
   `content/SCHEMA.md` and append them to `content/library.json`.
3. `python3 build.py reel --date <today in IST>`. It refuses if `content/reels.json` already has a Reel for today
   (never post two). It writes `reels/<date>-<id>.mp4` and prints the id, file, public URL, length, spec problems
   and caption. Exit code 4 means the video failed the Instagram spec check: stop and report.
4. Look at it: `python3 build.py reel-preview <id>` writes stills (cover/thumbnail, chart drawing in, each scene);
   open every one. Nothing may be cut off, overlap, or sit in the bottom quarter (Instagram's caption covers it).
5. `git add reels content && git commit -m "Reel <id>" && git push`, then wait until the URL returns HTTP 200.
6. Publish with Zapier: app `InstagramBusinessCLIAPI`, action `publish_video`
   (tool `instagram_for_business_publish_video`) with `instagramPageId` from `content/config.json`,
   `video` = the URL, `caption` = the printed caption.
   - "Video is still processing": Instagram needed longer than Zapier waits, and nothing went live
     (an unpublished upload expires by itself). Wait 3 minutes and call once more with the same values; after
     2 such retries, stop and report. So far the first retry has always worked.
   - Instagram rejects the file: retry once with `https://cdn.jsdelivr.net/gh/<owner>/<repo>@<commit sha>/<file>`.
7. `python3 build.py mark-reel <id> --date <date> --file <file> --result "<link or result>"`, commit and push.
8. Report: one line with the lesson title, part 1 or 2, and the Reel link.

### Story Reels (the only format since January 2027)

Ad asked on 1 Jan 2027 for one narrated, illustrated story Reel a day in place of the short text Reels, and reviews
each one. A story is 30-55 s: an animal or nature scene explains one lesson, cutting between the scene and charts.
`next_reel` picks the first story in `content/stories/` that has no Reel yet and no `"hold": True` line in its META
(after any promised part 2). With no story ready, `status` would name a short
Reel; do not publish it (text Reels are stopped), make a story instead.

**The review window.** Each run publishes the story that Ad was sent the day before, then makes the next one and sends
him that video. It goes out at the next run unless he says otherwise. If he asks for a change, fix the story file and
send the new video. If he says stop or not yet, add `"hold": True,` on its own line in META, commit and push.

Setup: `pip install --break-system-packages -q pillow numpy fonttools scipy skia-python onnxruntime phonemizer-fork espeakng-loader`.
The voice (`bd/voice.py`, Kokoro-82M, Apache-2.0) downloads itself from npm once per machine and costs nothing.

- `python3 build.py reel-preview <story id> [seconds ...]` writes stills (two per beat, or the times you give).
- `python3 build.py reel --date <date>` renders it. This takes 5-8 minutes, so run it in the background and poll.
- `mark-reel` works as for any Reel. Files are 8-12 MB each; commit only the final render.

**LinkedIn** (Ad's standing yes, 2 Jan 2027): once a Reel is live on Instagram, share it once on his profile "Build
Different Trading" (Zapier LinkedInCLIAPI, action `share`, connection 0288c746-cb33-81bb-a050-795471f02d7b).
- Get the Reel's link: GET https://graph.facebook.com/v21.0/<media id>?fields=permalink with the Instagram GET tool.
- `comment`: 60-120 words in short lines: the story in two lines, the trading parallel, the example numbers, the
  question from the Reel's ending, "Watch the 45-second story: <link>", "Example numbers, for education only. Not
  investment advice." (no brackets, LinkedIn can cut the text at them), then 3 hashtags. `visibility__code` "anyone"; `content__title` the story title;
  `content__description` one line; `content__submitted_url` the Reel link; `content__submitted_image_url` the
  `cover_url` printed by `build.py reel` (commit the .jpg with the video).
- Share once. Retry only if the error clearly says nothing was posted. A LinkedIn failure never blocks Instagram.

Writing a new story (`content/stories/story-NN-<slug>.py`; copy the structure of `story-01-whale-breath.py`):
1. Choose a lesson whose point has a true parallel in nature, and a different animal, setting and palette from the
   last ten stories. The nature facts must be true; look them up if unsure. Rotate pillars.
2. Everything is our own drawing and wording. Never copy another page's characters, script, scenes or music. Ad's
   reference (a tiger story by another page) set the format only, so do not make a tiger story.
3. Write 7-9 beats, 60-135 words: a hook with the key number and big on-screen text in the very first frame (it is
   the grid thumbnail), the animal, its problem, the trader's version on a chart, the better version, the one-line
   lesson, then the ending (below). Plain spoken English, short sentences, numbers as words in `say` and as digits
   in `show`. All numbers come from the lesson or are computed in the file. All content rules in SCHEMA.md apply.
4. Draw with the toolkit in `bd/story.py` (gradients, glow, particles, smooth paths, meters, dots, candles, captions).
   Animals are built from smooth outlines with shading, a lit edge and constant small movement. Add sounds to `_fx`.
   Pace and finish (Ad's feedback, 1 Jan 2027: it must look fully professional and made to spread): aim for 35-48 s,
   `"speed": 1.03` in META, no beat over 8 s, no two beats that say the same thing. Put 5-9 `keys` in META (caption
   words shown in amber) and `hits` on the big moments (camera shake). End on a strong scene with a question people can
   answer in one word, the handle, and no small print: the disclaimer stays in the caption, and a chart with made-up
   numbers says "Example" in its heading. Copy the `end` beat of story-02. Only promise a next episode that will be made.
   Cover (first frame): the profile grid crops it to y 240-1680 and puts a play icon in the top right corner, so keep
   the title between y 460 and y 980 (LinkedIn uses y 430-995 of the first frame) and check both crops.
5. Look at stills from every beat, and at the moments where things move. Fix anything cut off, overlapping, crude or
   anatomically wrong. Text stays between y 230 and y 1440. Then render, and check a contact sheet of the video.

#### Mahabharata series

Ad asked for this on 1 Jan 2027, alongside the nature stories. Stories 02 (Abhimanyu) and 03 (Karna) have reusable
figures (archer, charioteer, chariot, horse, Chakravyuh, armoured warrior, ascetic, river at dawn). Tell each episode with respect: stay true to the epic, never
make a sacred figure a joke, a trader or someone who endorses trading, and draw our own figures, not the look of any TV
show, film or comic. Say a name's sound in `PRON` in `bd/voice.py`. Ideas, not yet made or approved one by one:
- Arjuna sees only the bird's eye: follow one setup, ignore the noise
- (made: story 03) Karna gives away his armour: removing a stop once the trade is on
- Yudhishthira's dice game: raising the stake to win back losses
- Krishna's advice to act without clinging to the result: process over outcome
- Bhishma's vow: a rule kept after the facts have changed
- Ekalavya: practice and a journal

### Meme Reels

`next_reel` can be a meme id (`meme-...`, from `content/memes.json`) after a finished pair or single Reel. It
runs through the same steps: `reel` builds it and prints its caption, `reel-preview <meme id>` writes stills,
and `mark-reel` records it. Only memes with `"approved": true` are ever picked. Never approve a meme yourself;
Ad approves each one after seeing it. `status` lists memes still waiting for approval.

## If something breaks

- Zapier auth error or stale connection: stop and tell the owner to reconnect Instagram in Zapier.
- Instagram rejects the media: check the URLs open as images, then retry once.
- Queue empty and no time to write: skip the day and report it. Never post filler or anything outside the rules.
