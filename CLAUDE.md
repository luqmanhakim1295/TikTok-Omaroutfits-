# Omaroutfits TikTok editing rules

These are the owner's standing rules, collected from their feedback. They
apply to every edit unless the owner says otherwise for that video. "Macam
biasa" / "cam biasa" means: follow all of these.

## Non-negotiables

1. **Whole-body / full-trouser shots must be centred.** The body sits on
   the vertical centre line of the 9:16 frame for the whole cut. Never judge
   by eye: measure with `edit_video.subject_center()` (background-difference
   against an empty stretch at the start of the tripod clip) and crop with
   `edit_video.centered_box()`. If centring would need a crop so tight it
   cuts the shoulders, pick a different, better-centred window instead.
   Verify on the rendered output with a centre line drawn on frames **and**
   measure it: `python3 tools/qc.py centre out.mp4 [--rows 0.35 0.95 for
   trousers] <cut times>`; every wide cut must read |offset| <= 30 px. The
   owner caught an off-centre front cut again (2026-11-15, Jeans light blue:
   the crop was clamped at the frame edge on 1080p footage). On 1080x1920
   sources the crop can barely move sideways, so pick windows whose source
   centre (stepscan "centre" column) is within ~25 px of 540, or use a
   slightly smaller crop for that cut.
2. **Frame up to the mouth: no higher, and no lower.** (Soul style, from
   2026-12-30: wide cuts go up to the nose instead, never the eyes.) The top edge sits at
   mouth level: never show the nose or eyes, at any point of the cut
   (including the start of the zoom-out), but don't crop the top down to the
   neck or shoulders either. On whole-body shots this competes with rule 1:
   first look for a window where the body is already centred; if the
   footage has none (tripod set off-centre), crop only as much as needed so
   the top stays at mouth/neck level, allowing the body up to ~3 % off
   centre (~30 px of 1080). Never cut the collar/neckline or shoulders to
   get a perfect centre. Check the top strip of the rendered frames.
   **Owner rejected this again (2026-11-01, "mistake yg sama, aku tak boleh
   terima"):** shirt cuts that start at the shoulders hide the collar and
   shoulders, and centring on the legs left the shirt off centre. For every
   shirt wide cut use `tools/shirtframe.py` (pose landmarks: top = the
   mouth line at the frame where the head is lowest; x = shoulder midpoint,
   or the torso mask for back/side views with `--noface --top <mouth row
   of a front cut of the same clip>`), or `tools/build_focus.py` which does
   it for a whole cut list. If a side window can't be centred (clamped),
   use a smaller `--ch` for that cut (crop ends above the feet) or another
   window; never lower the top below the mouth. If he looks down in a
   window so the nose/eyes would show at the mouth line, pick another window.
1a. **STATIC camera, zoom only** (owner, 2026-12-31, Advo tee 5-8 s: "kamera
   tu kejap ke kiri, kejap ke kanan ... dia macam bergegar ... tak smooth ...
   statik je macam tu, just main zoom in zoom out je"). The crop x never moves
   inside a cut: `tools/soul_edit.py` takes one x per cut (the median of the
   body track) and only the eased zoom moves. Centre by picking windows where
   the body stays on the centre line without a pan (a step sideways or a turn
   that drifts the body needs another window), never by a crop that follows
   him. This replaces the camera-tracking order below; `"track": true` only
   if the owner asks for it again.
   *Old rule (replaced):* **Camera-tracking effect on every video** (owner's standing order,
   "masukkan effect camera tracking"). Every whole-body / full-trouser cut
   uses a crop whose x follows the subject like a camera operator
   (`tools/segtrack.py clip start len cw` → expression file, 8th field of
   the plan entry), never a fixed crop, plus an eased push-in
   (`push_bottom` for trousers, `push_top` for shirts). Detail close-ups
   are full frame with `push_soft`. Leave room above the belt / below the
   mouth for the 8 % push so the end of the cut still shows the waist. The subject
   stays on the centre line for the whole cut, not just at the start. For shirts, measure the placket (button line) x every
   0.25 s from chest crops with a grid, because background difference is
   pulled off by the arms. Then make the crop x follow it (piecewise-linear
   expression, see `tools_trackx.py`).
2a. **Full-body shots show the whole outfit.** For shirts and tops too, a
   full-body cut runs from the mouth down to the feet (shirt, trousers,
   shoes), centred on the torso/placket. If the footage itself stops above
   the feet, frame from the mouth to the bottom of the footage and tell the
   owner. Pick windows where the body is already centred, because the
   full-height crop leaves almost no room to shift sideways. Trouser
   videos still show waist to hem in full; there the area above the belt
   can be cropped freely to centre the legs. (This replaces the old "mouth
   to knee" framing for shirts.)
2b. **If background differencing is unreliable** (shiny floor reflections,
   camera or set moved, no empty stretch), measure with
   `edit_video.garment_center()` instead (colour mask for cool-toned
   garments). Always confirm with centre lines on the rendered output.
2c. **Beige/neutral garments on the beige floor and walls** (and any
   clip where auto exposure shifts while the person is in frame) break both
   background difference and colour masks. Measure with person
   segmentation instead: `tools/stepscan.py` (find windows) and
   `tools/segtrack.py` (crop x, fixed or tracked). Needs `libegl1`.
2g. **Every cut shows him doing something with the product** (TikTok Shop
   "non-interactive content" violation, 2026-11-11, appeal rejected: a video of
   trousers being worn with "no meaningful on-screen activity" lost reach).
   Pick windows with a clear action: turning, a hand or phone going into a
   pocket, stretching the waistband, pulling the fabric, rolling a sleeve,
   walking a step. Never a cut where he only stands still, and no static
   side-by-side openers (split_screen is dropped from the styles).
2d. **One movement per scene.** Each cut shows a single step or pose
   change (one weight shift, one hand into a pocket, one phone into a
   pocket): still, one move, still. Never a window where he shuffles or
   steps several times, which looks jittery. Pick windows with
   `tools/stepscan.py` (exactly one motion burst) and check the strip.
2e. **Phone-into-pocket scenes show the whole move** (owner's reminder):
   the cut starts with the phone clearly outside the pocket (in the hand,
   above or beside the pocket) and ends with it fully inside. Never start
   with the phone already at or half in the pocket, and never cut before
   it is in. Check the first and last frames of the cut.
   **The same for every action: show it succeed, never a fumble** (owner,
   2026-12-31, Zeke windbreaker: "kalau ada part tarik zip, ambil yg dia
   successful tarik sampai atas ... g ambik part sangkut nak tarik buat apa
   ... kena tengok dari pandangan mata manusia, common sense kena ada"). A
   zip cut shows the zip going up smoothly all the way to the top; a button
   gets done; a sleeve ends rolled. Never use the part where he fumbles, the
   zip snags or he tries again. Look at the window at 5 fps as a viewer
   would before picking it.
2f. **Every video shows front, left side, right side and back** (owner:
   "video wajib ada depan kiri kanan belakang shoot"). At least one wide
   cut (whole body / full trousers) of each of the four angles: front, his
   left profile, his right profile, back. Each one still follows every
   other rule (sharp, one movement, centred, mouth-level top, not too
   zoomed). Find them on the tripod clips' contact sheets (he usually
   turns around once or twice); a three-quarter turn counts as a side only
   if the profile and the side seam are clearly visible. If a folder has no
   clear shot of an angle (out of focus, never filmed), use what exists and
   tell the owner which angle is missing; never fill it with a blurred cut.
   Check the four angles on the check sheet before rendering the final.
3. **Only clear footage.** No blur or shake (use the sharpness analysis,
   then look at the frames; motion blur from a hand moving is acceptable,
   camera blur is not). Tripod clips can be out of focus for whole
   stretches (owner caught two soft wide cuts in the corduroy video), so
   check wide cuts too, not only close-ups: before picking a window run
   `tools/sharpprof.py` on it, and after rendering measure the median
   Laplacian of every cut. Any cut far below the others of the same video
   (e.g. 10 vs 400+) is blurred: look at a 100 % crop and replace or drop
   it before sending.
   **No shaky cuts, no blurred parts** (owner, 2027-01-01, after the 1/1
   batch: "Tak nak video jadi gegar gegar, jangan ambil part blur"). The
   hand-held close-ups wobbled (measured p90 3-8.7 px against 0.3-2 for the
   tripod; the slow motion makes a wobble worse). For every close-up:
   - pick the window with `python3 tools/shake.py --scan clip t0 t1 --win
     <len x speed>`: the steadiest windows first, flagged SHAKY (p90 > 2.5 px)
     or SOFT; never a SHAKY or SOFT window when the clip has an ok one with
     the same action;
   - soul_edit stabilises detail cuts by default (`tools/stabilise.py`, follows
     the whole picture, ~6 % zoom; "stab": false to turn it off). It fixes
     camera wobble, not a hand or arm jerking across the frame: such a window
     still needs replacing;
   - after the render run `python3 tools/shake.py --plan "<scenes>" --dir raw`
     and `shake.py` on the slow clips (`work/slow/c<k>.mp4`, must read ok), and
     look at the cut at 5 fps for a jerky move.
   **Blur is judged against the clip's SHARP end, for every cut, wide cuts
   too** (owner, 2027-01-02, belt strap: "banyak scene blur ko pilih, kenapa
   asyik berulang je kesilapan?"). The old SOFT test compared a window with
   the clip's median, so a soft window passed whenever half the clip was out
   of focus (the belt video had 7 soft cuts of 11 that all read "ok").
   `shake.py` now prints `sharp` = the window's Laplacian / the 90th
   percentile of the clip's keyframes, and SOFT below 0.7. Every cut of the
   plan must read ok in `shake.py --plan` (wide cuts included) BEFORE the
   render, and find sharp stretches first with `tools/sharpprof.py clip t0
   t1` (per-second; pick seconds near the clip's best). After the render,
   look at a 100 % crop (540x720 of the 1080x1920 frame) of the middle of
   every cut; any that looks soft is replaced, whatever the numbers say.
   A hand-held close-up can read SOFT only because the picture changed
   (plain fabric against a print); then the 100 % crop decides.
   **Collar and placket shots must be straight** (same message: "Kalau ada
   part collar tu ambil yang tak senget"): the placket runs vertical and the
   collar sits level (symmetric about the centre line), not tilted by a
   hand-held camera at an angle (Kurta Attiq c10's button close-ups showed
   the placket slanting). Check the check-sheet frame with a vertical guide;
   pick a level window, or level a tilt of at most 3 degrees with
   `"rotate": <deg>` in the soul_edit cut; never use a visibly tilted collar.
4. **15 seconds or less**, 1080x1920.
5. **No repeated scenes.** Every cut is a different shot or angle; don't
   put two similar shots back to back.
6. **Every cut must show the product clearly.** The garment fills most of
   the frame and it's obvious what the cut is showing. Never a cut where
   floor, wall or background dominates (e.g. a low crop that is mostly
   floor and shoes, or a top-down POV that is half floor). If a crop only
   shows an unreadable patch of fabric, drop it and pick another shot.
6a. **Never show belly, boxer/underwear waistband or bare skin.** Waist
   close-ups where the shirt is lifted (tucking, adjusting the waistband)
   often show the boxer band or belly: check every frame of every cut and
   drop those parts. Never use shirtless or changing footage.
   **Owner caught it again (2026-12-08, "Ko kena pilih scene yang tak nampak
   perut, pinggang atau boxer aku"):** Zeke khaki c5 ended on a cut where he
   lifts the shirt (belly), Cargo Elgini c8 had a waistband stretch showing the
   grey boxer band. Not a single frame of belly, waist skin or underwear band,
   in wide cuts too. Any window where his hands touch the shirt hem or the
   waistband (tucking, lifting, stretching the waist): make a waist-area strip
   at 5 fps of the whole window plus 0.3 s either side and look at it at 100 %
   before picking it; start the cut only after the shirt is fully down. For a
   stretch shot prefer pulling the fabric at the thigh/knee over the waistband.
   Check the waist strip of every cut again on the rendered output.
6c. **No beard or chin in close-ups** (owner, 2026-11-21: "jangan fokus part
   nampak janggut ... kalau part close up sahaja"). Detail cuts (collar,
   placket, logo, fabric) must not show the beard, chin or lips in any frame:
   set the detail crop's `top` below the beard or pick another window. Wide
   cuts keep the mouth-line top of rule 2 (beard visible there is fine).
6b. **Never too zoomed in** (owner, again: "terlalu zoom in, same
   mistake"). Wide trouser cuts keep almost the whole tripod frame: crop
   height at least ~90 % of the source (e.g. 3500+ of 3840), so the shot
   shows a bit of the shirt, the full waist, both legs and the shoes with
   floor around them. Never crop the top down to the hips or cut the
   waistband. Close-ups must still read as a garment part (pocket with the
   stripe and a hand, hem cord with the shoe, logo with seams around it);
   never a frame filled by a featureless patch of fabric, and never a
   close-up so tight that the whole cut is one blur of cloth. The 8 % push
   counts towards the zoom: pick wide windows that look right at the end of
   the push, not only the start. Check the check sheet for this before
   rendering the final.
7. **No zoomed-in crops that look broken ("pecah").** Never make a detail
   shot by cropping a small region (e.g. 1080x1920) out of a wide tripod
   shot: the result is soft and blocky. Detail shots must come from real
   close-up footage. Light crops of whole-body shots for centring are fine.
   Check: Laplacian variance of each rendered cut; a crop far below the
   native close-ups (e.g. ~15 vs 800+) is broken and must go. Fewer scenes
   (shorter video) is better than a broken one.

## Soul style: DEFAULT for every video (owner, 2026-12-30)

After the Kurta Ammar tests (`output/test/kurta-ammar_slowmo_v4.mp4`, from a
reference raya shop video) the owner said **"guna style ni untuk semua video
lepas ni"**, then "aku kena buat list lagu, dan ko kena pilih lagu yg
bersesuaian". This section wins over the older rules it names; everything
else in this file still holds (four angles, one movement, an action in every
cut, centred, sharp, no belly/boxer, no beard in close-ups, watermark, no
colour filter). All 5 videos, Jam included; `queue.json` `styles` is paused.

- **Build with `tools/soul_edit.py spec.json rawdir out.mp4 workdir`** (spec
  format in its docstring). It does the slow motion, framing, zoom, dips,
  headline and watermark; mix the song after it with `tools/music_mix.py`.
- **Scene length 1.5-2 s, never over 2 s** (owner, 2027-01-01: "1 scene tu
  jangan lama sangat, max 2 saat dah cukup. Walaupun ikut beat music tapi
  jangan slow dan jangan laju sangat"). Every cut is 1.5-2.0 s: the number
  of whole beats that lands in that range (about 3 beats at 90-110 bpm, 2
  beats at 60-80 bpm). Not slower (no 2.5-3.3 s cuts any more) and not
  faster (no 1-beat or sub-1.5 s cuts); keep the pace even through the
  video. About 9-12 cuts, under 25 s in all; the length still follows the
  song's clean stretch. soul_edit refuses a cut over 2.05 s.
- **Real slow motion**: each cut's source window plays at **0.6x** (the intro and the ending
  **0.5x**), motion-interpolated to 60 fps. Pick windows whose single
  movement fits in len x speed of source time (a 2 s cut shows 1.2 s of
  footage, a 1.6 s cut 0.96 s; the intro and ending at 0.5x show 1 s and
  0.8 s): pick short, complete moves. Check a moving hand at 100 % for interpolation smears.
- **Varied scenes, every clip in the folder** (owner, 2026-12-31: "kurta
  ammar tu ada je lagi shot scene yg ko tak guna, sebab cara ko pilih scene
  tu nampak bosan ... kena guna scene berbeza bg nampak video ada soul ...
  berapa kali dah aku ulang, kena ada soul"). Before picking, make a contact
  sheet of EVERY clip in the folder and list what each offers. Then build
  the video like a short story, mixing shot sizes cut to cut:
  - product alone (hanger / flat lay) -> a hand doing something with the
    garment (buttoning, zipping all the way, rolling a sleeve, smoothing the
    collar, hand on the chest) -> the full look -> mid shots (mouth to
    thigh: crossed arms, hand into a pocket, adjusting the watch or sleeve)
    -> the four wide angles -> a calm closing pose;
  - never two cuts of the same size or the same clip back to back, and at
    most 4 cuts (the four wide angles) from the main tripod clip; the rest
    from the other clips (mid shots, hand-held close-ups);
  - prefer moments with feeling: a slow turn, a hand passing over the
    fabric, a look down at the cuff, a small step; skip plain standing.
  Check the finished cut list against this before rendering, and say in the
  report which clips each video used.
- **Problem-to-solution flow for accessories** (owner, 2027-01-01, belt strap:
  "kena betul flow videonya, bermula dgn scene seluar longgar"): a product that
  fixes something tells it in order: the problem first (loose trousers pulled
  out at the waist), then the product alone, how it is used (the whole move,
  done right), the result (snug, tidy), then the angles and a calm ending.
  Never open on the product already in use. Per-folder story notes live in
  `queue.json` (`folders...story`).
  The problem shot must SHOW the problem at a glance (owner, 2027-01-02:
  "tak nampak part pinggang longgar tu"): a side or three-quarter view where
  his hand pulls the waistband away from the body and the gap is visible,
  framed as a mid shot (waist in the upper third); never a front view where
  the shirt hides the waist.
- **Cuts follow the song**: on beats (`tools/beatsync.py beats`) near the
  lyric line starts (`tools/lyric_times.py`, local, no credits). The video
  ends in a gap between lyric lines with a fade (never inside a word).
  Never fast cuts, punches or whip-zooms ("teruknya ... jangan laju2").
- **Zoom in / out, plenty of it** (owner, 2027-01-01: "Banyakkan main zoom in
  out supaya video nampak hidup"): an eased 10 % zoom on every wide cut and
  12 % on close-ups (was 5 %), alternating in and out, still smooth (eased,
  never a snap or whip-zoom); trousers anchored at the bottom (shoes stay),
  shirts centred (the top moves from the nose towards the mouth, never up to
  the eyes). Leave room for it when framing: the tight end of the zoom must
  still read as the outfit (rule 6b),
  ending on a slow push-in (soul_edit does it). The crop never pans left or
  right inside a cut (rule 1a, static camera).
- **Product-to-worn reveal**: where the folder has hanger or flat-lay
  footage, open on it and dip through black (about 0.05 s) into the worn
  shot; use one or two such dips per video (`"dip": true`), hard cuts elsewhere.
- **Other colours: one run of hanger shots, back to back, in the MIDDLE**
  (owner, 2027-01-02, Kurta Ammar olive: "part pegang hanger tukar tukar color
  baju tu kena berturut2", then "jangan la letak pada intro ... yg berturut2
  tu tengah video je", "masukkan sekali warna hitam"). Where the folder has
  the product in other colours held up on a hanger, put every colour (black
  too) in one row of held-hanger cuts in the middle of the video, alternating
  light and dark. Never at the intro and never spread between worn cuts. The
  intro stays the video's own colour on the hanger with the headline, then the
  worn shots; after the colour run, dip back into the worn angles. The worn
  part uses different scenes (no repeats).
- **Frame up to the NOSE** on wide cuts (owner: "bagi nampak sampai hidung"):
  the top edge just above the nose tip, never the eyes, down to the shoes.
  This replaces the mouth line of rule 2 for wide cuts (rule 6c still keeps
  the beard and chin out of close-ups). soul_edit uses the pose fit
  (`shirtframe.py --lip -0.45`); a fixed `"tops"` row wins; check the top
  strip of every wide cut for eyes.
- **Headline, no labels**: one big centred title on the intro,
  `"headline": "<Product name>|<Colour>"` (English, from the listing and what
  the footage shows). No feature labels (replaces "Feature labels on every
  video") and **no raya/bulan ornaments** (replaces "Moon or Raya element";
  owner: "buang text dan hiasan raya"). The caption can still carry raya.
- **Songs from the owner's list**: the owner keeps the songs (trending
  sounds) in the Drive library folder **`Lagu`**; `music/songs.json` holds
  what is known about each (title, mood, bpm, the lyric line times, clean
  start/end points, which videos used it). For every video pick the song that
  fits the product and mood (calm ballads for kurta, smart shirts and Jam;
  brighter ones for casual tees and joggers), not the same song twice in a
  batch and not the song of that product's last video, and say in the report
  which song and why. Use a stretch from a line start (often the start of the
  song). Never download sounds from TikTok yourself; only files the owner
  supplies. **Start from the intro (0 s) by default** (owner: "kebanyakan
  video just guna je daripada intro ... buat masa ni mostly lagu tu kau guna
  daripada awal, so senang nanti aku just upload je nanti di TikTok"): he
  adds the same sound in TikTok from its start, so the cuts must sit on the
  song from 0. Take a later stretch only when it is clearly the best part,
  and say so (and its start time) in the report. Skip songs marked
  `excluded` (explicit lyrics) and the parts marked `caution`.
  **Study every song properly** (owner, 2026-12-31: "Lagu kena study betul2
  ... jangan lagu raya g letak kt tshirt, tak kena tu"): run
  `tools/song_study.py` on new songs (genre, instruments and mood per 10 s,
  plus the lyrics) and read its result in `songs.json` `study` before
  picking; never judge a song by tempo and loudness alone. Songs marked
  `raya: true` (accordion / flute / violin folk, kenduri or raya feel, raya
  words) go only on raya content (kurta, baju melayu, samping), never on
  tees, jeans, slacks, joggers, jackets or Jam.
- **No voice-over and no ElevenLabs songs** (owner, 2026-12-30: "lepasni
  stop dulu voice over, fokus video lagu yg aku upload je"). Every video uses
  a song from the owner's list; if too few songs fit, reuse the least used
  fitting one (never twice in a batch) and ask the owner for more.
- **The repo is public: never commit the owner's song files or videos with
  one of them mixed in** (our own ElevenLabs songs are fine). Commit the silent render (`output/daily/<name>.mp4`) and the plan
  (song + start in `plan.json`); mix the song into a scratch copy for the
  TikTok draft and keep it only there. The owner should swap in the same
  sound from TikTok's library when posting (licensed, helps reach), starting
  at the same point.

## Default recipe

(Older defaults; the soul style above replaces the cut lengths, labels, raya
element and motions here.)

- 1080x1920 at **60 fps** (owner's request; `tools/render_plan.py --fps 60`).
- About 8 scenes, hard cuts, total 15 s or less: the four angle cuts
  (front, left, right, back; rule 2f) plus up to four detail cuts.
- Full-body or full trousers (waist to hem) shots: **2 s**. Detail shots:
  **1.5 s**.
- Alternate wide and detail shots.
- Camera-tracking effect on every cut (rule 1a): tracked crop on wide cuts
  and an eased 8 % push-in (`push_bottom` / `push_top` / `push_soft`). Not fast.
  (Replaces the old gentle zoom-out `pull_soft`.)
- **Feature labels on every video** (owner, 2026-11-12, "boleh try", after
  the TikTok Shop non-interactive violation): 2-3 short English labels of what
  the footage shows ("Side pockets", "Elastic waist", "Thick ribbed collar"),
  one per chosen cut, with `tools/feature_text.py` after the style effect and
  before the watermark. Keep them off the product's key detail: trousers in
  the shirt area at the top (y ~0.12), shirts in the trouser area (y ~0.70)
  or beside the detail on close-ups. Never invent fabric, sizes or prices.
  **Label look** (owner, 2026-12-29: "kena tukar text, bagi nampak aesthetic"):
  no more white-bold-on-dark pill. Default `--style editorial` (white Playfair
  Display italic, short hairline under it, soft shadow, eased slide-up and
  fade); `minimal` (spaced capitals between thin rules) and `glass` (frosted
  pill) are the alternatives. Fonts are in `tools/fonts` (SIL OFL). Check a
  frame of each label that it reads on light garments too.
  No other text outside text_behind. **No colour filter or grade on any video**
  (owner, 2026-11-13: "lepasni edit jangan letak filter"), cinematic included:
  cinematic keeps only its slow tilt and drift.
- **No audio**; the owner adds a trending sound in TikTok.
- **Moon or Raya element on every video** (owner, 2026-12-27: "Start harini
  semua content perlu ada elemen bulan atau raya, pilih salah satu atau
  gabungkan kedua2nya"). After the labels, before the watermark:
  `python3 tools/raya_fx.py lab.mp4 rf.mp4 --theme bulan|raya|both --garment
  baju|seluar|jam --cuts <cut starts> --spec spec.json --labels labels.json`.
  It draws (no outside artwork, no text, no colour grade) two small swags
  hung from the top corners with swaying ketupat / crescent moons / stars,
  leaving the middle of the frame clear, plus a glowing crescent moon in a
  free background corner on cuts that have room (bulan, both). Close-ups get
  the swags only where the top corners are background. Rotate the theme
  across a batch; Jam videos suit `bulan`. Never let an ornament cover the
  product's key detail (waistband, collar, print, pocket action, the watch):
  check a frame of every cut and turn it off per cut with `--garland` /
  `--moon` when it does. Then `tools/watermark.py ... --avoid rf.json`. Where
  it fits naturally, the VO script or caption can carry the theme too (e.g.
  getting a raya outfit early, a night out under the moon), never at the cost
  of the product facts, and never inventing raya promotions or prices.
- **Watermark on every video** (owner, 2026-11-04): a very small
  "omaroutfits" at 50 % opacity, outside the shirt/trousers, so it only shows
  if you look for it. Last step after the render (and after any style effect and the moon/raya element):
  `python3 tools/watermark.py in.mp4 out.mp4` (places it per cut on background
  or skin, never on the garment or its print, away from TikTok's buttons and
  caption). Check a zoomed frame of each cut that it isn't on the garment.
  The automatic spot can land on beige/neutral garments (read as skin) and can
  change between runs: when one is wrong, pin every cut with `--spots` (one
  `["h"|"v", x, y]` per cut) and check the zooms again. Pass `--cuts` (the cut times
  build_focus prints) for fast_beat and effect styles, where the automatic
  cut detection merges cuts. On a close-up that is all garment (no background or
  skin in frame) use `"none"` for that cut rather than marking the garment.
- **Pocket close-ups from the side** (owner, 2026-11-16, Zeke khaki: "ambil yg jelas angle dia, nampak poket dari tepi"): pick a clear side angle where the pocket opening and side seam read at a glance (ideally a hand going in), not a front-on or blurred pocket shot.
- Good scenes the owner likes: crossed arms (show the whole shirt), phone
  going into a pocket, hand in pocket, back view, fabric texture, logos /
  patches, wide-leg vs jogger via hem cord, rolled-up sleeves.

## Song review (lagu) (owner, 2026-12-30)

**STOPPED 2026-12-30 (owner: "stop dulu voice over, fokus video lagu yg aku
upload je"): no ElevenLabs songs; the songs come from the owner's list
(soul style above). Kept for reference only.**

**From the 2026-12-30 evening run: every daily video is a song review instead
of a spoken voice-over** (owner: "Lepasni buat guna lagu pulak, pelbagaikan
genre lagu", after the sample `output/test/lagu_review_yooka-black-long-sleeves_boutique.mp4`).
All 5 videos, Jam included. The voice-over rules below still hold for the
words (chatting not selling, slang, one real-review-not-AI line, facts only
from the listing and the footage, no prices, soft yellow-basket CTA, "Sam
Wukong belanja ke?" at most once per batch); only the delivery changes:
- **Vary the genre** across the batch and from day to day: take the next
  genres from `queue.json` `song.genres` (clothing) and `song.jam_genres`
  (Jam: calm, premium ones), moving `song.next` / `song.jam_next` on. Never
  the same genre twice in one batch. Describe the genre in the music prompt
  in plain words (instruments, tempo, mood); never name or imitate a real
  artist or song.
  **Malay 80s-90s vibe** (owner, 2026-12-30: "Aku nak ada feel lagu2 melayu
  80an 90an ... Senang cerita ada vibe lagu melayu"): every genre in the lists
  is a Malaysian 80s/90s era sound (slow rock ballad, rock kapak pop-rock, pop
  balada with accordion/violin, 80s synth-pop, irama Malaysia). Describe the
  era's instruments and production; the owner's example bands are only a
  reference for the era, never put their names in a prompt.
- Lyrics in Bahasa Melayu (English garment words as people say them), 4-6
  short lines so the whole song fits under 25 s: `[Verse]` the daily-life
  hook and what it is, `[Chorus]` 2-3 features, the real-review line and
  "tekan beg kuning". Spell names the way
  they must be sung (the sample sang "beg kuning" as "B kuning": write "beg
  yang kuning" or "beg warna kuning"); product facts only from the listing.
- ElevenLabs `creative_generate_in_flow`, `node_type` music, model
  `eleven_music_v2_5`, `generations_count` 1, `model_parameters`
  {`duration_seconds` about 30, `lyrics_type` "custom", `lyrics`}, the prompt
  asking for a male vocal singing clearly in Bahasa Melayu, NO intro (the
  vocal starts within the first second), a brisk tempo, and the song ending
  right after the last line (a 30 s request once came back with an 11 s
  intro: say "no intro" plainly). Use the song from its first sung word
  (`--start` just before it), so the video starts on the hook. Never repeat
  the call to retry. About 7.5 credits per second of song.
- Word times: Scribe (`creative_transcribe_audio`, `eleven_scribe_v1`) on the
  song, about 5.5 credits per second. Cut so each feature line sits over its
  own shot; get the beat grid with `python3 tools/beatsync.py beats song.mp3`
  and put the cuts on beats near the line starts.
- **Under 25 s** (owner, 2026-12-30: "bawah 25 saat je cukup"), Jam
  included. The video ends about 0.5 s after the last sung word with a short
  fade; never cut a word or a line. If the song's last line ends after ~24.3 s,
  drop the instrumental parts with the cut points between lines only where
  the music allows it cleanly; otherwise write fewer lines next time. Never
  pad with repeated or still shots. Every
  other rule (four angles, one movement, centred, sharp, no belly) still holds.
- Mix with `tools/music_mix.py video.mp4 song.mp3 out.mp4 --start <song start>
  --delay <lag>` (the song is the whole soundtrack: no voice-over, no music
  bed). Measure the real cut times with scene detection first and set
  `--delay` to the render lag (sample: 0.09 s) so the cuts land on the lines.
- Credits: about 400 a video (30 s song ~225 + Scribe ~165), about 2,000 a batch. Below 4,000
  make fewer videos and tell the owner.
- The report says the genre of each video and quotes its real-review line.

## Voice-over (ElevenLabs) (owner, 2026-11-16)

**STOPPED 2026-12-30** (owner: "lepasni stop dulu voice over"). Kept for reference only.

**Replaced in the daily run by the song review above from 2026-12-30.**
The rules here still apply to the words of the lyrics.

**From 2026-11-29: every daily video has a voice-over, 5 VO videos a day,
and only VO videos are sent** (owner: "cuba up video voice over shaja,
create 5 sehari"). Still to TikTok drafts, not direct posts (owner chose
drafts because the API can't add the yellow basket). Check `account_get_usage`
first; below 4,000 credits make fewer videos rather than silent ones, and tell
the owner. (History: VO week 2026-11-17..23, then 2-3 per batch while credits
were low.)

When a video gets a voice-over (owner's request), these replace "No audio" and
the 15 s limit for that video:
- Voice **"omaroutfits ZA"** (`k1bWny6mHPD78reGCfda`, cloned, Malaysian male),
  model **eleven_v4** with relaxed emotion tags (`[casually]`, `[warmly]`,
  `[chuckles]` where a laugh fits). Not `[excited]` all through: the owner found
  that "over sangat macam iklan"; relaxed, like talking to a friend, still with feeling.
  The first voice ("omaroutfits", eleven_multilingual_v2) was "sangat mendatar".
- **Chatting, not selling** (owner, 2026-11-16: "boleh masukkan perkataan
  korang/guys/abang-abang, gaya bahasa macam tengah berborak bukan menjual"):
  talk to the viewer like a friend, address them as "korang", "guys" or
  "abang-abang" (mix them across videos), share it like a personal tip or a
  story ("aku pakai ni pergi office..."), no hard-sell lines or ad slogans; the
  CTA at the end stays soft and friendly ("kalau berkenan, tekan je beg kuning tu").
- **Slang / reaction words** (owner, 2026-11-16: "cuba masukkan word: alamak,
  aduh, macam-macam hal la, padu mat"): use 1-3 per script where they fit the
  story, never all of them, and rotate so videos don't sound the same:
  - surprise / problem (good for the hook): alamak, aduh, adoi, aiyo, haih,
    macam-macam hal la, serabut betul, rimas
  - praise: padu mat, padu gila, power, cun, mantap, terbaik, smart habis,
    kemas gila, ngam, steady
  - chat fillers: weh, bro, kan, tau, lah / la, je, pun, bukan main
  - honest / relatable: serius, sumpah tak tipu, jujur cakap, tak sangka
  - calm CTA: kalau berkenan, jangan lupa, cepat sikit sebelum habis
  - "looks expensive" joke (owner, 2026-11-16): **"Sam Wukong belanja ke?"**,
    as what friends ask when they see it, for products that look premium
    (Jam, suit trousers, slacks, smart shirts), e.g. "Pakai pergi office, member
    tanya: weh, Sam Wukong belanja ke? [chuckles] Padahal harga ok je."
    At most once per batch so it stays funny; never on basic tees/joggers
    where it doesn't fit.
  Example hook: "Alamak, pagi-pagi dah macam-macam hal la, nak cari seluar
  office pun serabut..." then the fix ("ni ha, padu mat").
- Script: casual Malaysian speech with feeling, tied to daily life (rushing to
  the office, lepak with friends), English garment words the way people say
  them ("straight cut", "office"), **one continuous read with no pauses**, and a
  CTA at the end to the yellow basket ("tekan beg kuning"). No price numbers
  (flash-sale prices change; owner chose no number). Facts only from the
  listing and the footage.
- **"Real review, not AI" line in every script** (owner, 2026-12-27:
  "Selitkan tentang beli baju tengok review video real, jangan video ai").
  Slip one short, natural line into every VO, usually just before the CTA or
  right after the hook: when you buy clothes, watch a real review video like
  this one (he is really wearing it, real footage), not an AI video. Keep it
  chatty, not preachy, and vary the wording across the batch, e.g. "Jujur
  cakap, nak beli baju ni tengok la review real macam ni, aku pakai sendiri,
  bukan video AI.", "Tips sikit guys, sebelum beli tengok video orang pakai
  betul-betul, jangan percaya video AI je.", "Ni aku pakai sendiri tau, bukan
  AI, so korang nampak fitting dia macam mana." For Jam: the watch is held and
  worn on camera ("aku pegang sendiri, video real, bukan AI"). It adds
  about 3 s, so trim elsewhere to stay under 30 s.
- **Play the VO take whole, never cut pauses out of it** (owner, 2026-12-20:
  "kenapa voice putus2? ... dia macam sebut tak habis"). Mix it as one
  segment `[[0, vo_length, 0.1, 1.0]]` and cut the video to the raw word
  times (+0.1 s). Cutting the take into phrases at the aligner's word
  start/end times clipped the ends and starts of words in every join (the
  word times are not exact and the gaps are not real silence); videos from
  2026-11-17 to 2026-12-19 (106 drafts) have this fault.
- **Review style, up to about 30 s** (owner, 2026-11-16: "buat style review
  lama pun ok, dalam 30 saat ke, ikut mana yg sesuai"): when the footage has
  enough clean scenes, make it a short honest review: hook (relatable problem,
  slang) -> what it is -> 3-4 features one by one, each over its own shot
  (fit/cut, pockets, waist, fabric, collar...) -> how it feels to wear in a
  daily situation (office, sitting long, lepak) -> optional "Sam Wukong
  belanja ke?" for premium-looking products -> soft CTA. Length follows the
  script: about 20-30 s when there is enough to say and show, shorter when
  the footage is thin (never pad with repeated or still shots; every cut
  still follows rules 2d/2g/3/5). Never over 30 s.
  Credits: for scripts longer than ~20 s generate **1 take** first and a
  second only if it fails the checks (gap > 0.35 s or a wrong word), so the
  40,000 monthly credits last the VO week.
- Product facts: the owner is an affiliate; get the listing as a screenshot or
  pasted text (TikTok links hit a bot check, never work around it).
- Generate the VO first, then cut the video to follow it: each cut shows what
  the line says at that moment (word times from Scribe); length follows the VO.
- Mix with `tools/vo_mix.py` (music bed ducked under the voice, -14 LUFS, video
  stream copied). Generate music as instrumental; don't transcribe music to
  check for vocals (it cost 825 credits).

## Jam (watches)

New category from 2026-11-14 (folder `Jam` in the library). The owner:
"cuba ambil dari scene yang lebih kurang atau dari 1 video yg penting nampak
premium dari segi motion dia". So a watch video uses **few scenes (2-4) or one
continuous clip** with the smoothest, most premium motion (slow turn of the
wrist, light sweeping across the dial, slow push-in), not quick cuts. Pick the
steadiest, sharpest stretch; no shaky hand-held moments, no fast pans. Full
frame 1080x1920 60 fps, gentle `push_soft`/`drift` only, no colour filter.
Since 2026-12-16 one Jam video is the 5th video of every daily batch and,
like every video, gets a voice-over: calm and premium (still relaxed and
friendly, slang light), about 12-20 s so the few slow scenes carry it; length
follows the VO. Jam does not take a style from `styles` (it keeps this calm
look) and does not move `styles.next`. Until the owner sends the Jam listing,
the script uses only what the footage shows (no brand, specs or materials)
and the report asks for the yellow-basket screenshot. Use clip stretches not
used by earlier Jam videos (see their `history` scenes); when every good
stretch is used, start a new cycle with different windows. The clothing rules for framing (mouth line, four angles,
trouser crops) don't apply; the watch must be sharp, centred and fill the frame.
Labels only for what is visible (e.g. "Steel bracelet", "Date window"), never
invented specs or brands. Watermark off the watch. Name outputs
`output/daily/jam_c<cycle>_<n>.mp4` (state: `queue.json` `jam`).

## Workflow

1. Download the Drive folder (`gdown`), check for files already on disk.
2. Keyframe contact sheets every 2 s to catalogue shots.
3. Sharpness/face analysis (`analyse()` via a background job).
4. Pick windows; for whole-body cuts measure the subject centre (rule 1).
5. Render a check sheet (start/middle/end of each cut) and inspect it.
6. Render, then inspect the output: centre lines on whole-body cuts and
   the top strip on face cuts. Only then send the video.

## Daily production

**RAYA ONLY from 2027-01-02** (owner: "Start harini buat yg berkaitan raya
shaja mcm kurta seluar kasut dan tali pinggang dan sampin"): every video is a
raya item (kurta, slacks that go with a kurta, kasut, tali pinggang, sampin),
in turn from `queue.json` `raya.list`; Jam and all non-raya items are paused.
Details in `schedule/DAILY.md` "RAYA ONLY". This wins over the Baju/Seluar/Jam
rotation below until the owner says otherwise.


The owner's standing order is 5 videos a day from the raw-material library:
**4 clothing videos alternating Baju and Seluar plus 1 Jam video in every
batch** (owner, 2026-12-16: "Masukkan 1 jam setiap batch"; the Jam video is
the 5th, see "Jam" below), every product in turn (focus mode on Yooka
open collar + Boru Japan ran 2026-10-31..11-04 and has ended: owner, "rotate
semula mcm biasa semua item"). **Vary the editing style** (owner,
2026-11-05, "pelbagaikan editing style"): every video takes the next style
in `queue.json` `styles` (flash_punch, torn_glitch, cinematic, fast_beat,
boutique, detail_first, text_behind, classic; boutique follows
`.claude/skills/boutique-edit`), built with
`tools/build_focus.py` (`"garment": "seluar"` for trousers). Styles are listed
in `schedule/DAILY.md`; text only in text_behind (big English word), colour
no colour grade/filter in any style (owner 2026-11-13). All non-negotiables still apply in every style. For
shirt wide cuts keep using `tools/shirtframe.py` (mouth-level top, body
centre, rule 2). **Discontinued products** (seller no longer
sells them; never make or send videos of them): Polyester black (since
2026-10-31). They are listed under `discontinued` in `queue.json`. Each video goes to the owner's TikTok drafts
through Zernio (`tools/zernio_draft.py`); he adds the sound and posts. See `schedule/DAILY.md` for the steps and `schedule/queue.json`
for the state.
**"Next" / "go"** from the owner means: start the next batch of 5 right away
(resend failed drafts first), no questions; he schedules the posts himself.
Captions: under 10 words, **no hashtags**, no call to action ("DM untuk
order" etc.): sales go through the TikTok yellow basket.
