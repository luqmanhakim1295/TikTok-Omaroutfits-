# Daily production run (5 videos a day)

## RAYA ONLY (owner, 2027-01-02: "Start harini buat yg berkaitan raya shaja mcm kurta seluar kasut dan tali pinggang dan sampin")

This wins over the Baju/Seluar/Jam rotation below until the owner says
otherwise. Every video in a batch is a raya item, taken in turn from
`queue.json` `raya.list` (pointer `raya.next`):
- **Kurta**: each colour of Kurta Ammar is its own product (`Kurta ammar/Light
  blue`, `Kurta ammar/Olive green`, and any new colour folder the owner adds),
  plus Kurta atiq teal blue.
- **Seluar** that go with a kurta or baju melayu: the slacks (Zeke black
  slack, Zeke white slack, Ironless premium slack black). Style them for raya
  where the footage allows (with a kurta or a smart top); never jeans, cargo,
  joggers, corduroy or sweat pants.
- **Tali pinggang strap** (problem-to-solution flow).
- **Kasut** and **sampin**: as soon as the owner uploads their folders, add
  them to `raya.list` (check the library for new folders at every run).
- Jam and every non-raya item (tees, polos, shirts, jackets, jeans, cargo,
  joggers) are **paused**: make none, and send no pending draft of one
  (jam_c3_5 is held).
- 5 videos a batch; with fewer raya products than 5, a product may appear
  twice in a batch only with a different story and no shared windows, never
  back to back. Every product's new video uses windows no earlier video of it
  used (see `history` scenes); if a folder has no fresh sharp windows left,
  skip it and tell the owner.
- Songs: raya songs (`raya: true`) now fit every video; still never the same
  song twice in a batch or the song of that product's last video.
- Captions may carry raya (e.g. "Kurta olive untuk raya, selesa seharian").


The owner's standing order: make TikTok videos from the raw-material library
one product at a time, alternating **Baju** and **Seluar**, each video from a
different product folder, **5 videos per day: 4 clothing + 1 Jam** (owner,
2026-12-16: "Masukkan 1 jam setiap batch"). The first 4 follow the Baju/Seluar
rotation below; the 5th is a Jam (watch) video from `folders.Jam`, made per
CLAUDE.md "Jam" (calm, 2-4 slow scenes or one clip, VO, no style from
`styles`), named `jam_c<jam.cycle>_<jam.next_n>.mp4`; then `jam.next_n += 1`. Each video goes to the
owner's TikTok drafts (Creator Inbox) through Zernio; he opens the draft in
the TikTok app, adds the trending sound and caption, and posts. Videos are
also sent in the chat. No Metricool. When a
category runs out, start it again from its first folder (next cycle) with
different scenes. All rules in `CLAUDE.md` apply to every video.

Library: https://drive.google.com/drive/folders/1bj6BKxjf1ypsHf_-tn7F9VR-YIJ78VJm
(`claude.mp4` in the library root is not raw material; ignore it.)

## State

`schedule/queue.json`:
- `folders.Baju` / `folders.Seluar`: product folders in order, each with its
  Drive file names and ids.
- `next_type`: category of the next video ("Baju" or "Seluar").
- `pointer.<type>`: index of the next folder in that category.
- `cycle.<type>`: current pass through that category (1 = first pass).
- `jam`: `cycle` and `next_n` of the next Jam video (one per batch).
- `history`: one entry per finished video (date, type, folder, cycle, output
  path, scene windows used, suggested caption, Zernio post id).

## Setup (fresh container)

`pip install -r requirements.txt gdown matplotlib` and
`apt-get install -y libegl1 libgles2` (mediapipe segmentation for
`tools/stepscan.py` / `tools/segtrack.py`; the model downloads itself).

## Before the new videos

TikTok accepts at most **5 API drafts per rolling 24 h** for this account
(confirmed 2026-10-26..28: the 6th always fails with
`Spam_risk_too_many_pending_share`), and after a failure Zernio blocks the
account for 10+ minutes. So send at most 5 drafts per run, oldest first:
resend any `history` entry whose `delivery` starts with `draft_failed`
(same URL and caption), then the new videos, and stop sending at the first
failure; mark the rest `draft_failed` for the next run. Still make the 5
new videos every run. TikTok refuses new inbox drafts with
`Spam_risk_too_many_pending_share` while too many drafts sit unposted in
the owner's inbox: then record `draft_failed`, carry on, and tell the owner
to post or delete the old drafts.

## Focus mode (owner, 2026-10-31; ENDED 2026-11-04, back to normal rotation)

Kept for reference only: the owner asked to rotate all products again
("rotate semula mcm biasa semua item"). The styles and `tools/build_focus.py`
can be reused if the owner asks for a style again.

"Lepas ni cuba buat video yooka open collar dgn boru japan sahaja, ulang2 je
tapi video lain editing style." While `queue.json` has a `focus` block, ignore
`next_type`/`pointer`: every video comes from `focus.folders`, alternating
(`focus.next`), still 5 a day. Each video uses the next editing style for
that product (`focus.next_style[folder]`, wrapping round `focus.styles`), so
no two videos of the same product share a style until the list is used up.
Footage repeats are fine; reuse windows but vary order, hook and style. All
CLAUDE.md non-negotiables still apply (sharp, centred, four angles, top at
mouth level or lower, no belly/boxer, 60 fps, 15 s or less, no audio).

Styles:
- Build every focus video with `tools/build_focus.py spec.json` (mouth-level top, body centre; CLAUDE.md rule 2). Specs: `schedule/plans/focus/v2/*.spec.json`.
- `classic`: wide/detail alternation, tracked crop and push-in (default recipe).
- `text_behind`: big English word behind him (`tools/fx_style.py`, texts only),
  e.g. "OPEN COLLAR", "MOUNT FUJI". Owner asked for English text, no closing CTA.
- `cinematic`: owner's reference (slow rainy-street tilt): long calm cuts with
  the `drift` motion, an opening tilt-up (crop y expression in the plan, e.g.
  trousers up to the print). No colour grade any more (owner 2026-11-13:
  "jangan letak filter"); the old `moody_street` grade is not used.
- `torn_glitch`: no text; hard cuts dressed with torn-paper wipes and glitch
  hits (`tools/fx_style.py` tears/glitches).
- `fast_beat`: 12-16 short cuts of 0.6-0.8 s, same four angles plus details.
- `flash_punch`: white flash and a quick zoom punch at each cut
  (`tools/style_fx.py`).
- `split_screen`: opens with front and back side by side (two 540-wide
  tracked panels), then normal cuts.
- `detail_first`: opens on three close-ups, then reveals the four angles.
- `boutique` (owner, 2026-12-29, from a reference shop video): clean bright
  look, a hook of 4-5 cuts of 0.5 s, a serif title card "Name|Colour" and
  "- Feature" lines (`feature_text.py --style boutique`), hard cuts with one
  dip to black, a calm wide ending hold. Follow `.claude/skills/boutique-edit`.
Name outputs `output/daily/baju_<slug>_f<n>_<style>.mp4` (n = running number
per product in focus mode) and record `style` in the history entry.

## Editing styles (owner, 2026-11-05: "pelbagaikan editing style")

Each new video uses the next style in `queue.json` `styles.list`
(`styles.next`, then +1, wrapping). Write a cut-list spec (four angles plus
details, CLAUDE.md rules) and build it with
`python3 tools/build_focus.py spec.json rawdir out.mp4 workdir`; add
`"garment": "seluar"` for trousers (waist-to-shoe crops tracked on the legs,
`tops`/`ch` per clip, default 240/3600) and the shirt mouth-line `tops` for
baju. Then `tools/watermark.py`. The styles are described under "Focus mode"
below (flash_punch, torn_glitch, cinematic, fast_beat, split_screen,
boutique, detail_first, text_behind, classic). Record `style` in the history entry.

## New folders first (owner, 2026-11-14)

"Untuk 3 hari ni upload video dari folder yang baru dulu, kemudian rotate
semua." While `queue.json` has `new_first` with slots not marked `done`, each
daily run takes its 5 videos from those slots (in order, the slots for that
day), marks them `done` with the output path, and leaves `next_type`/`pointer`
alone. Send those new videos to drafts **before** the older `draft_failed` backlog (history entries with `send_first`). After the last slot, delete `new_first` and rotate as usual; the new
folders are already in `folders` (Jam is its own category, see CLAUDE.md "Jam").

## Voice-over week (owner, 2026-11-16: "try seminggu dulu VO, lepastu kita random")

**From 2026-11-29 (owner: "cuba up video voice over shaja, create 5 sehari"):
all 5 videos of every run get a VO, and only VO videos go to TikTok drafts
(still drafts, not direct posts: the API can't add the yellow basket).**
Silent videos made before that date and still pending are not sent
(`delivery: "skipped_no_vo"`). Check `account_get_usage` first (~450 credits
per video); below 4,000 credits make fewer videos, never silent ones, and tell
the owner. Earlier (2026-11-18..28): VO on 2-3 of 5 while credits were low.
Original plan: from the 2026-11-17 run to the 2026-11-23 run (7 daily runs) **every** video
gets a voice-over in the owner's cloned voice, following CLAUDE.md
"Voice-over (ElevenLabs)". From the 2026-11-24 run on, pick at random about
half of each batch for a VO (the rest stay silent as before) and say in the
report which ones have one. State: `queue.json` `voiceover`.

Per video (Jam included, calm and premium):
1. Facts: listing info the owner sent (`queue.json` `voiceover.listings`) plus
   what the footage shows. Without a listing, use only what the footage shows
   and the folder name, and ask the owner in the report for screenshots of the
   next products' yellow-basket pages.
2. Write the script first, chatting not selling (address the viewer as
   korang / guys / abang-abang, like a friend sharing a tip; casual Malaysian speech, relaxed with feeling,
   daily-life situation, no pauses, CTA "tekan beg kuning", no price numbers,
   one short line that this is a real review he wears himself, not an AI
   video, so buy after watching real reviews; owner 2026-12-27, CLAUDE.md),
   generate it on ElevenLabs (voice "omaroutfits ZA", eleven_v4, 2 takes),
   pick the take with no gap > 0.35 s and a Scribe transcript that matches.
3. Plan the cuts on the Scribe word times so each line plays over the shot it
   describes (four angles still required); length follows the VO: review
   style about 20-30 s when the footage has enough clean scenes, shorter
   otherwise, never over 30 s (CLAUDE.md "Review style"). Build with `tools/build_focus.py`, labels, `tools/raya_fx.py` (moon/raya element), watermark, then
   `tools/vo_mix.py` (one segment, music bed from an instrumental
   `eleven_music_v2_5` track; reuse a bed across a batch to save credits).
   The bed (`d31/music.mp3`, queue.json `voiceover.music_bed`) is only 150 s long:
   `music_start` + video length must stay under 150 s, so vary it between
   about 4 and 120 (it kept growing by 6 per video until it passed 150, and
   the 2026-12-08 batch came out with no music; remixed 2026-12-09).
4. Captions in the report and the draft stay as before (under 10 words, no
   hashtags); remind the owner the video already has audio, so any TikTok
   sound must stay very quiet.
Long VO videos: `text_behind` (tools/fx_style.py) runs out of memory on 20+ s
renders; apply it to the opening part only (split at a cut, run fx_style on
the first part, concat). Brand names in the script come from the listing or
the current Drive folder name (the owner renamed "Yooka white slack" to "Zeke
white slack" on 2026-11-18); check the folder name before writing the script.
Credits: about 650 per short video, ~600-700 per 30 s review with 1 take (40,000 a month, reset 16 Dec); stop VO and say
so in the report if fewer than 4,000 are left.

## Steps for each of the 4 clothing videos (the Jam video: CLAUDE.md "Jam")

1. `type = next_type`, `folder = folders[type][pointer[type]]`.
2. Download the folder's files into a new, empty scratchpad directory:
   `gdown -q "https://drive.google.com/uc?id=<id>" -O <dir>/<name>` (retry up
   to 3 times; if Drive's quota blocks a file, carry on with the rest and say
   so in the report).
3. Edit following `CLAUDE.md` (workflow, non-negotiables, default recipe):
   - Contact sheets: `tools/sheet.sh`. Sharpness: `tools/sharpprof.py`,
     `tools/sharpwin.py`.
   - Pick windows with one movement only (CLAUDE.md rule 2d):
     `tools/stepscan.py clip t0 t1` lists windows with a single step/pose
     change and the crop centre to use.
   - Measure centres before cropping: `tools/stepscan.py` /
     `tools/segtrack.py` (person segmentation; use for beige or neutral
     garments and whenever background difference is unreliable),
     `tools/darkx.py` (dark garments vs.
     light background), `tools/colorx.py` (coloured prints), placket/collar
     strips every 0.25 s for shirts. Check every pick on a grid with a red
     centre line.
   - Four angles in every video (CLAUDE.md rule 2f): one sharp wide cut each
     of front, left side, right side and back. Mark the angles on the tripod
     contact sheet first and build the plan around them; report any angle
     the footage doesn't have.
   - On cycle 2 and later, read this folder's earlier `history` entries and
     pick different windows and a different hook.
   - Camera-tracking effect (CLAUDE.md rule 1a): every wide cut gets a
     tracked crop (`tools/segtrack.py clip start len cw > xN.txt`, then
     `"xN.txt"` as the 8th field of its plan entry) with `push_bottom`
     (trousers) or `push_top` (shirts); close-ups full frame with `push_soft`.
   - Render 1080x1920 **60 fps**, no text, no colour filter, no audio (audio comes only from the voice-over step when that video gets one):
     `python3 tools/render_plan.py plan.json <rawdir> <out.mp4> --fps 60`.
   - Verify the render: `tools/qc.py centre` (every wide cut within 30 px), check sheet with centre lines, top strip (no nose or
     eyes), Laplacian per cut, and no belly/boxer frames. Fix anything before
     going on.
   - Feature labels (CLAUDE.md): 2-3 short English labels with
     `python3 tools/feature_text.py in.mp4 out.mp4 labels.json` (default
     style `editorial`, owner 2026-12-29: aesthetic labels); save
     labels.json with the plan.
   - Moon / Raya element (owner, 2026-12-27, every video): after the labels,
     `python3 tools/raya_fx.py lab.mp4 rf.mp4 --theme bulan|raya|both
     --garment baju|seluar|jam --cuts <cut starts> --spec spec.json
     --labels labels.json > rf.out` (keep the JSON line as rf.json and in the
     plan folder). Rotate the theme across the batch (bulan, raya, both).
     Check a frame of every cut: ornaments only in the top corners and on
     background, never on the product's detail (waistband, collar, print,
     watch). Record `raya` (theme) in the history entry.
   - Watermark last: `python3 tools/watermark.py rf.mp4 final.mp4 --avoid rf.json`
     (small "omaroutfits", 50 % opacity, off the garment and off the
     ornaments; CLAUDE.md).
4. Save as `output/daily/<type>_<folder-slug>_c<cycle>.mp4`, add a README
   line, commit, push. Delete the raw files to free disk.
5. Send to TikTok drafts (a video with one of the owner's songs: pass the
   local mixed file, `zernio_draft.py` uploads it to Zernio; never commit it): confirm the raw GitHub URL
   (`https://raw.githubusercontent.com/luqmanhakim1295/TikTok-Omaroutfits-/<branch>/<path>`,
   the repo is public) answers 200/206, then
   `python3 tools/zernio_draft.py <url> "<caption>"` and check it ends
   `published` (= delivered to the inbox). The Zernio key comes from the
   environment's network secret for zernio.com. On an error, retry once; if
   it still fails, say so in the report and send the file in the chat only.
   Caption (passed to zernio_draft.py and given in the report): **under 10
   words, no hashtags at all**, casual Malay/English about the product (e.g.
   "Polo hijau ni simple tapi nampak kemas"). TikTok ignores captions on
   inbox drafts (API limit), so the owner pastes it from the report. **No call
   to action** ("DM untuk order", "link in bio"...): sales go through the
   TikTok yellow basket. Never invent fabric, sizes or prices.
6. Update `queue.json`: append to `history`; `pointer[type] += 1` (when it
   reaches the end: back to 0 and `cycle[type] += 1`); flip `next_type`.
   Commit and push.

If a folder's footage cannot make a clean video (all blurred, off-centre or
showing belly/boxer), skip it: note it in `history` with `skipped: <reason>`,
advance the pointer, and take the next folder of the same type.

## Report

After the five videos, send all five files to the owner (SendUserFile) and
reply in Malay with a short table: video, folder, length, suggested caption
(in a code block, easy to copy) and whether the TikTok draft arrived. Remind him of his upload settings: High quality upload on, Allow
comment on, everything else (Duet, Stitch, branded/commercial content
label, AI label) off. Mention anything skipped.

## Soul style with the owner's songs (owner, 2026-12-30: "guna style ni untuk semua video lepas ni")

Every video (4 clothing + 1 Jam) is made in the soul style of CLAUDE.md:
1. Songs: download the Drive library folder `Lagu` (gdown, like the footage)
   to `~/omar_music/`; add any new file to `music/songs.json` (title from the
   file name, `tools/beatsync.py beats` for the bpm, `python3 -I
   tools/lyric_times.py` for the lyric lines, a mood line from listening to
   the energy curve and lyrics). Pick a song per video (fit, not twice in a
   batch, not the product's last song), from 0 s unless another stretch is
   clearly better. No voice-over, no ElevenLabs songs (owner 2026-12-30).
   Too few fitting songs: reuse the least used one and ask for more.
2. Choose the stretch (from a lyric line start, under 25 s, ending in a gap
   between lines) and its beat grid; set the cut lengths on those beats:
   every cut 1.5-2.0 s (`tools/cutgrid.py song.mp3 <end>`), never over 2 s
   (owner 2027-01-01), about 9-12 cuts. soul_edit zooms 10 % (wide) / 12 %
   (close-ups) in and out (owner 2027-01-01: "banyakkan main zoom in out").
3. Pick the windows (hanger/flat-lay intro if the folder has one, the four
   angles, 2-3 close-ups with an action), then `tools/soul_edit.py`. Close-ups:
   the steadiest, sharp window from `tools/shake.py --scan` (no SHAKY/SOFT);
   every cut, wide ones too, must read ok in `tools/shake.py --plan` before
   the render (SOFT = under 0.7 of the clip's sharp end; find sharp seconds
   with `tools/sharpprof.py`);
   collar/placket shots straight, not tilted (CLAUDE.md rule 3).
4. QC: the printed centre lines (|offset| <= 30), top strip (nose, no eyes),
   no belly/boxer, a 100 % crop of the middle of EVERY cut (none soft), a
   100 % crop of a moving hand, watermark zooms,
   `tools/shake.py` on every `work/slow/c<k>.mp4` (all ok), collar level.
5. `tools/music_mix.py out.mp4 song.mp3 final.mp4 --start <stretch start>
   --delay 0.04 --fade-out 0.9`. For the owner's songs commit only the silent
   `out.mp4` and send `final.mp4` (scratch, or ~/omar_drafts) as the draft:
   `tools/zernio_draft.py ~/omar_drafts/<name>.mp4 "<caption>"` uploads it.
6. History entry: `style: "soul"`, `song` (title/file + start), and the
   reason for the pick; update the song's `used` list in `music/songs.json`.

## Song reviews (STOPPED 2026-12-30, reference only) (owner, 2026-12-30: "Lepasni buat guna lagu pulak, pelbagaikan genre lagu")

From the 2026-12-30 evening run every video (4 clothing + 1 Jam) is a song
review under 25 s (owner, 2026-12-30: "bawah 25 saat je cukup"), made as in
CLAUDE.md "Song review (lagu)": lyrics -> one music take
(next genre from `queue.json` `song`) -> Scribe word times -> cut plan on the
lines and beats -> build -> QC -> labels -> raya_fx -> watermark ->
`tools/music_mix.py --delay`. Record `genre`, `song` (generation id) and
`lyrics` in the history entry and `vo.json`; move `song.next` / `jam_next` on.
`tools/beatsync.py beats` gives the song's beat grid; `music_mix.py` is now a
daily tool.

## Test tools, not in the daily run (owner, 2026-12-29: "aku test je")

(beatsync.py and music_mix.py ARE daily tools since 2026-12-30.)
`tools/beatsync.py` (puts cut boundaries on the music bed's beat, sets
`music_start`) and `tools/music_mix.py` (music only, no VO) were made as a test.
Don't use them in the daily run until the owner says so. A copy of the music
bed is in `assets/music/bed_chillpop_100bpm.mp3` (100 bpm, beat 0.6 s).
