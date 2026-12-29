---
name: boutique-edit
description: Edit an Omaroutfits clothing video in the "boutique" style studied from a reference shop video (owner, 2026-12-29). The style uses a clean bright look, a quick hook of short cuts, a serif title card with the product name and colour, "- Feature" serif lines, hard cuts with one dip to black, and a calm closing pose. Use it when the owner asks for "gaya boutique", "gaya macam video Faris" or "style kemeja burgundy tu", or when queue.json styles.next lands on "boutique".
---

# Boutique edit (gaya boutique)

The owner sent a reference TikTok on 2026-12-29: a 13 s burgundy long-sleeve
shirt video from a menswear account (@faris.hilmi, 7.7k views, 19 saves). The
owner asked: "Cuba ko study style editing dia lepastu jadikan skills". This
skill is that study turned into our recipe. **CLAUDE.md always wins.** The
non-negotiables still apply:
- 4 angles, one movement per cut, an action in every cut;
- centred within 30 px, mouth-line top;
- no belly, boxer band or skin; sharp footage; no colour filter;
- voice-over, raya/bulan element and watermark.

## What the reference does (measured, not guessed)

**Length and pacing:** 13.4 s, 17 shots, average 0.79 s.
- **Hook, 0–2.5 s:** five shots of about 0.5 s each (0.50 / 0.50 / 0.54 / 0.54 / 0.46).
- **Middle:** shots of 0.6–1.0 s.
- **Ending:** one hold of 1.2 s on a calm pose.

The cuts are *not* tightly on the beat. The music is a slow cover song at
about 89/178 bpm, and the cuts sit within ±0.4 s of an onset. The rhythm
comes from the even 0.5 s, then 1 s spacing.

**Shot order (17 shots):**

| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.00–0.50 | Close-up: hands doing the cuff / placket button |
| 1 | 0.50–0.99 | Close-up: rolling or adjusting the sleeve, watch in shot |
| 2 | 0.99–1.53 | Wide front: hand into pocket |
| 3 | 1.53–2.07 | Closer mid shot (mouth to thigh): same pose |
| 4 | 2.07–2.52 | Wide side: turning to his left profile |
| 5 | 2.52–3.31 | Wide three-quarter: turning back |
| 6 | ~3.35 | Dip to black (about 0.1 s down, 0.1 s up) |
| 7 | 3.52–4.14 | Garment on a hanger, held up by one hand (product alone) |
| 8 | 4.14–4.97 | Close-up: collar and placket on the hanger, hand touching the fabric |
| 9 | 4.97–6.50 | Wide front: hand into pocket, small turn (longest wide shot, 1.5 s) |
| 10 | 6.50–7.53 | Mid shot: hands pull the hem straight |
| 11 | 7.53–8.57 | Wide front: hands relaxed |
| 12 | 8.57–9.48 | Mid shot: hands at the hem / sides |
| 13 | 9.48–10.18 | Wide: hand to the chest |
| 14 | 10.18–11.09 | Close-up: hand flat on the placket (ring, buttons) |
| 15 | 11.09–12.17 | Close-up from the side: hand into the side pocket |
| 16 | 12.17–13.37 | Wide front ending: hands clasped in front, watch showing (1.2 s) |

Wide shots alternate with closer mid shots and close-ups, so no two shots
in a row have the same framing.

**Framing:**
- The top edge is at the chin and mouth (no face); wide shots run to the shoes.
- The body is dead centre.
- The camera is static: no push, no shake.
- The set is bright and plain (white wall, wooden cabinet, a plant, small props).
- There is no colour grade, just bright, even exposure (mean luma about 100/255).

**Text (all white serif, soft shadow, no box, no animation, on and off at the cuts):**

| Time (s) | Text | Position and look |
|---|---|---|
| 0.00–1.94 | **Title card**: "Long sleeve shirt" with "Burgundy" under it | y ≈ 0.35, centred. Name in a bold serif, colour line smaller and lighter. Over the first four shots, gone a beat before the 4th cut. |
| 3.39–4.97 | "- Comfort cotton spandex material" | y ≈ 0.63. Small bold serif with a dash in front. Starts inside the dip and covers the hanger section. |
| 11.09–12.17 | "- Side pocket" | y ≈ 0.44. Covers exactly the pocket close-up. |

The creator's small serif name watermark sits at the right edge from 2.07 s
to the end.

**Audio:** music only (a trending cover song), no voice. Caption: "Fav
kemeja" plus four niche hashtags.

## Our version

Same look and rhythm, but carrying our voice-over. The VO decides the
length, about 20–30 s, so the middle cuts are longer than in the reference.

1. **Style key:** `"style": "boutique"` in the build_focus spec. It renders
   hard cuts and adds one dip to black at cut index `"dip"` (default 5).
   Put the dip where the video moves from the worn-outfit hook to the
   detail section. The usual tracked crop and eased push stay on (CLAUDE.md
   rule 1a), so the shot is never fully static.

2. **Beat:** run `tools/beatsync.py sync` on the cut plan (schedule/DAILY.md).
   With the 100 bpm bed, one beat is 0.6 s, so the hook cuts become exactly
   one beat each and the middle cuts two or three beats.

3. **Cut plan:** map the shot order onto our footage and the VO word times.
   - **Hook (VO hook line, about the first 2.5–3 s):** 4–5 cuts of 0.5–0.6 s.
     Use close-up hands (sleeve roll, button, hand into pocket), then a wide
     front, a wide side, and a closer front if one exists. Every cut still
     needs one clear action.
   - **Detail section:** after the dip, the close-ups that the VO features
     name (fabric pulled by a hand, collar, pocket from the side, waistband
     stretch at the thigh, never the waist skin), alternating with wide cuts.
     Back and the other side go here, so all four angles are in.
   - **Middle cuts:** about 1.0–1.5 s, following the VO lines. Never two
     identical framings back to back.
   - **Ending:** a 1.2–2 s wide front hold on a calm pose (crossed arms,
     hands clasped, hand in pocket) under the CTA.
   - The reference's hanger shot only works if the folder has hanger or
     flat-lay footage. Never fake it with a crop.
   - The hook's 0.5 s cuts are shorter than the default recipe's 2 s / 1.5 s.
     That is the point of this style. The rest of the video keeps cuts long
     enough to read (at least 0.9 s).

4. **Labels:** `tools/feature_text.py ... --style boutique`.
   - **Title card:** first label text `"<Product name>|<Colour>"`, e.g.
     `"Corduroy shirt|Blue"` or `"Relaxed pants|Grey"`. Make it a short
     English name of what it is, from the listing; never a brand claim the
     listing doesn't make. It spans the hook cuts, ending at or just before
     the 4th cut. Then 2–3 feature labels (plain text, drawn as
     "- Feature"), each over its own close-up.
   - Keep text off the key detail (CLAUDE.md):
     - trousers: y about 0.12 (shirt area);
     - shirts: y about 0.70 (trouser area);
     - close-ups: beside the detail.
   - The reference puts its title on the chest, but on our shirts that
     hides the placket, so don't copy that.

5. **Raya / bulan element** as usual (`tools/raya_fx.py`). Keep the swags
   small, because this look is minimal. Turn the moon off on cuts where it
   crowds the title card.

6. **Watermark** as usual (`tools/watermark.py --avoid rf.json`). Never on the
   garment, unlike the reference.

7. **Caption:** keep our rules (under 10 words, no hashtags, no CTA) unless
   the owner changes them. The reference's hashtags are noted above only as
   an idea to offer.

## Spec example (shirt)

```json
{"style": "boutique", "dip": 5,
 "tops": {"IMG_0302.MOV": 158}, "ch": {"IMG_0302.MOV": 3400},
 "cuts": [["IMG_0302.MOV", 29.8, 0.55, "front"],
          ["IMG_0304.MOV", 73.0, 0.55, "detail"],
          ["IMG_0302.MOV", 121.0, 0.55, "front"],
          ["IMG_0302.MOV", 65.0, 0.6, "side"],
          ["IMG_0302.MOV", 151.2, 0.8, "back"],
          ["IMG_0303.MOV", 90.0, 1.4, "detail"],
          "...VO-driven middle cuts...",
          ["IMG_0302.MOV", 50.0, 1.8, "front"]]}
```

Labels for it:

```json
[{"start": 0.0, "end": 2.1, "text": "Corduroy shirt|Blue", "y": 0.70},
 {"start": 3.05, "end": 4.45, "text": "Fine corduroy texture", "y": 0.80}]
```

## QC (on top of the usual daily checks)

- **Hook cuts:** look at every 0.5 s cut's first and last frame. Each must
  show one move and be sharp. Short cuts make blur and repeats easy to miss.
- **Dip:** one frame near black at the chosen cut, and no other dissolves.
- **Title card:** readable on the first frame, not on the placket or
  waistband, gone before the detail section.
- **Feature labels:** each one sits on the close-up it names.
- **Four angles** are present, and the ending hold is a calm, centred wide front.
