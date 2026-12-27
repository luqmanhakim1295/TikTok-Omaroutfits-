"""Moon / Raya element on every video (owner, 2026-12-27: "Start harini semua
content perlu ada elemen bulan atau raya, pilih salah satu atau gabungkan
kedua2nya").

Two drawn ornaments (no outside artwork, no text, no colour grade):
  garland  two festive swags hung from the top corners (each ~250 px wide,
           y < ~230 px) with small hanging ornaments that sway: ketupat
           (raya), crescent moons and stars (bulan), or both. The middle of
           the frame stays clear, so the trouser waistband and the shirt
           collar are never covered; the corners are background, arms or
           the shirt on trouser videos. On a shirt cut where the garment
           fills the top corners (close-ups) it is left out.
  moon     a golden crescent with a soft glow and twinkling stars, floating
           in a free corner of the background (themes bulan and both), on
           every cut that has room for it.

usage: python3 tools/raya_fx.py in.mp4 out.mp4 --theme bulan|raya|both
       --garment baju|seluar|jam [--cuts 0 2.4 ...]
       [--garland '[true, false, null, ...]'] [--moon '["none", null, ...]']
       [--spec spec.json] [--avoid wm.json] [--labels labels.json]

--cuts: cut times (build_focus prints them). --spec: the build_focus spec, so
close-ups (view "detail") only get the garland where the top corners are
background. --garland / --moon: per-cut
override (true/false for the garland; "none" or [x, y] for the moon; null =
automatic). --avoid: a watermark.py result, --labels: the feature_text
labels; the moon keeps off both. Prints one JSON line with what went where.
Order: labels -> raya_fx -> watermark -> vo_mix. Check a frame of every cut.
"""
import argparse, json, math, os, shutil, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--theme", choices=["bulan", "raya", "both"], default="both")
ap.add_argument("--garment", choices=["baju", "seluar", "jam"], default="baju")
ap.add_argument("--cuts", type=float, nargs="+")
ap.add_argument("--garland", help="JSON list per cut: true/false/null")
ap.add_argument("--moon", help="JSON list per cut: \"none\", [x, y] or null")
ap.add_argument("--avoid", help="watermark.py JSON result (list of {t,o,x,y})")
ap.add_argument("--labels", help="feature_text labels.json")
ap.add_argument("--spec", help="build_focus spec.json: its views tell wide cuts from close-ups")
ap.add_argument("--max-overlap", type=float, default=0.04)
a = ap.parse_args()

W, H = 1080, 1920
FPS, LOOP, SS = 60, 240, 2          # 4 s animation loop, 2x supersampling
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src],
                           capture_output=True, text=True).stdout)

GOLD = (247, 212, 110, 255)
CREAM = (255, 243, 200, 255)
STRING = (238, 220, 160, 255)


def sparkle(d, cx, cy, r, alpha):
    if alpha <= 0.02:
        return
    w = max(2, r // 5)
    d.polygon([(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
               (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)], fill=(255, 246, 214, int(255 * alpha)))


def crescent(size, glow=True, pulse=0.5):
    """Golden crescent (opening to the upper right) on a size x size canvas."""
    s = size
    m = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(m)
    cx, cy, r = s * 0.5, s * 0.5, s * 0.34
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    ox, oy, r2 = cx + r * 0.42, cy - r * 0.30, r * 0.88
    md.ellipse([ox - r2, oy - r2, ox + r2, oy + r2], fill=0)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    if glow:
        g = m.filter(ImageFilter.GaussianBlur(s * 0.07)).point(lambda v: int(v * pulse))
        img.paste(Image.new("RGBA", (s, s), (255, 214, 120, 255)), (0, 0), g)
    inner = m.filter(ImageFilter.GaussianBlur(s * 0.025)).point(lambda v: 255 if v > 245 else int(v * 0.6))
    body = Image.composite(Image.new("RGBA", (s, s), CREAM), Image.new("RGBA", (s, s), GOLD), inner)
    img.paste(body, (0, 0), m)
    return img


def ketupat(size):
    """Woven ketupat (palm-leaf diamond) with two leaf tails; size = texture side."""
    s = size
    tex = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(tex)
    n, c = 4, size / 4
    pal = [(150, 190, 82), (116, 160, 60), (182, 208, 112)]
    lw = max(1, s // 70)
    for i in range(n):
        for j in range(n):
            x0, y0 = i * c, j * c
            d.rectangle([x0, y0, x0 + c, y0 + c], fill=pal[(i + j) % 2] + (255,))
            for k in range(1, 3):
                if (i + j) % 2:
                    d.line([x0, y0 + k * c / 3, x0 + c, y0 + k * c / 3], fill=(88, 128, 44, 255), width=lw)
                else:
                    d.line([x0 + k * c / 3, y0, x0 + k * c / 3, y0 + c], fill=(88, 128, 44, 255), width=lw)
    dia = tex.rotate(45, resample=Image.BICUBIC, expand=True)
    D = dia.size[0]
    mask = Image.new("L", (D, D), 0)
    ImageDraw.Draw(mask).polygon([(D / 2, 0), (D, D / 2), (D / 2, D), (0, D / 2)], fill=255)
    out = Image.new("RGBA", (D, int(D * 1.5)), (0, 0, 0, 0))
    out.paste(dia, (0, 0), mask)
    od = ImageDraw.Draw(out)
    od.line([(D / 2, 0), (D, D / 2), (D / 2, D), (0, D / 2), (D / 2, 0)], fill=(70, 104, 34, 255), width=max(2, s // 30))
    bx, by = D / 2, D
    for sgn in (-1, 1):
        od.polygon([(bx, by), (bx + sgn * D * 0.12, by + D * 0.22), (bx + sgn * D * 0.07, by + D * 0.48),
                    (bx + sgn * D * 0.02, by + D * 0.46), (bx + sgn * D * 0.04, by + D * 0.20)],
                   fill=(124, 166, 64, 255), outline=(78, 112, 38, 255))
    return out


def star(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sparkle(ImageDraw.Draw(img), size // 2, size // 2, size // 2 - 1, 1.0)
    return img


# ---------------------------------------------------------------- garland
GH = 260                              # band height (output px)
KET_S = ketupat(46 * SS)              # ~65 px diamond
MOON_S = crescent(78 * SS, glow=False)
STAR_S = star(34 * SS)
if a.theme == "raya":
    seqL, seqR = ["k", "k", "s"], ["k", "k", "s"]
elif a.theme == "bulan":
    seqL, seqR = ["m", "m", "s"], ["m", "m", "s"]
else:
    seqL, seqR = ["k", "m", "s"], ["k", "m", "s"]
SWAG = 250                            # each corner swag spans 250 px from the edge (the middle stays clear)
XL = [48, 135, 215]                   # biggest ornaments nearest the edge, a small star innermost
DROPS = [50, 24, 30]


def sag(x):
    """Swag hung from the corner (x = -10) to x = SWAG (left; mirrored right)."""
    u = min(max((x + 10) / (SWAG + 10), 0), 1)
    return 8 + 48 * math.sin(math.pi * u) - 6 * u


def garland_frame(i):
    t = i / FPS
    w, h = W * SS, GH * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for side, seq in (("L", seqL), ("R", seqR)):
        fx = (lambda x: x) if side == "L" else (lambda x: W - x)
        d = ImageDraw.Draw(img)
        pts = [(fx(x) * SS, sag(x) * SS) for x in range(-10, SWAG + 1, 6)]
        d.line(pts, fill=STRING, width=3 * SS)
        for k, (kind, x, drop) in enumerate(zip(seq, XL, DROPS)):
            y0 = sag(x)
            ang = 7.0 * math.sin(2 * math.pi * (t / 4 + k * 0.17 + (0.5 if side == "R" else 0)))
            spr = {"k": KET_S, "m": MOON_S, "s": STAR_S}[kind]
            if side == "R" and kind == "m":
                spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
            sw, sh = spr.size
            layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ax, ay = fx(x) * SS, y0 * SS
            L = drop * SS
            ld.line([(ax, ay), (ax, ay + L)], fill=STRING, width=2 * SS)
            top = ay + L - (sh * 0.12 if kind == "m" else 0)
            layer.paste(spr, (int(ax - sw / 2), int(top)), spr)
            layer = layer.rotate(ang, resample=Image.BICUBIC, center=(ax, ay))
            img = Image.alpha_composite(img, layer)
        d = ImageDraw.Draw(img)
        for k, x in enumerate((92, 178)):
            al = 0.5 + 0.5 * math.sin(2 * math.pi * (t / 2 + k * 0.31 + (0.25 if side == "R" else 0)))
            sparkle(d, int(fx(x) * SS), int((sag(x) + 60) * SS), 9 * SS, al)
    return img.resize((W, GH), Image.LANCZOS)


# ---------------------------------------------------------------- corner moon
MW, MH = 250, 270


def moon_frame(i):
    t = i / FPS
    w, h = MW * SS, MH * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dy = int(7 * SS * math.sin(2 * math.pi * t / 4))
    pulse = 0.55 + 0.12 * math.sin(2 * math.pi * t / 2)
    cr = crescent(int(w * 0.80), glow=True, pulse=pulse)
    img.paste(cr, (int(w * 0.06), int(h * 0.12) + dy), cr)
    d = ImageDraw.Draw(img)
    for k, (fx, fy, fr) in enumerate([(0.82, 0.20, 24), (0.18, 0.14, 14), (0.86, 0.68, 12), (0.60, 0.08, 9)]):
        al = 0.55 + 0.45 * math.sin(2 * math.pi * (t / 2 + k * 0.27))
        sparkle(d, int(w * fx), int(h * fy) + dy // 2, fr * SS, al)
    return img.resize((MW, MH), Image.LANCZOS)


tmp = os.path.join(os.path.dirname(os.path.abspath(a.dst)), ".rf_" + os.path.basename(a.dst))
os.makedirs(tmp, exist_ok=True)
need_moon = a.theme in ("bulan", "both")
for i in range(LOOP):
    garland_frame(i).save(os.path.join(tmp, f"g_{i:03d}.png"))
    if need_moon:
        moon_frame(i).save(os.path.join(tmp, f"m_{i:03d}.png"))

# ---------------------------------------------------------------- where he is
w, h, fps = 270, 480, 5
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", a.src, "-vf", f"fps={fps},scale={w}:{h}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
from stepscan import segmenter
import mediapipe as mp
with segmenter() as seg:
    cats = [seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(f))
                        ).category_mask.numpy_view().reshape(h, w) for f in F]


def body(c):
    m = (c > 0).astype(np.uint8)
    e = cv2.erode(m, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(e, 8)
    if n <= 1:
        return m
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return cv2.dilate((lab == i).astype(np.uint8), np.ones((9, 9), np.uint8)) & m


person = np.array([cv2.dilate(body(c), np.ones((7, 7), np.uint8)) for c in cats])
clothes = np.array([((c == 4) & (b > 0)).astype(np.uint8) for c, b in zip(cats, person)])
if a.cuts:
    bounds = sorted({0, len(F), *[min(len(F), int(round(c * fps))) for c in a.cuts if 0 < c * fps < len(F)]})
else:
    g = F.astype(np.int16).mean(3)
    diff = np.abs(np.diff(g, axis=0)).mean((1, 2))
    thr = max(18.0, float(np.median(diff)) * 4)
    bounds = [0] + [i + 1 for i, d in enumerate(diff) if d > thr] + [len(F)]

avoid = []
if a.avoid:
    for sp in json.load(open(a.avoid)):
        bw, bh = (290, 40) if sp["o"] == "h" else (40, 290)
        avoid.append((sp["t"][0], sp["t"][1], sp["x"], sp["y"], bw, bh))
if a.labels:
    for lb in json.load(open(a.labels)):
        lw = 30 * len(lb["text"]) + 80
        avoid.append((lb["start"], lb["end"], (W - lw) // 2, int(lb.get("y", 0.12) * H) - 10, lw, 110))

MOON_SLOTS = [(x, y) for y in (290, 420, 560, 700, 840) for x in (20, W - 20 - MW, 140, W - 20 - MW - 120)]
MOON_SLOTS = [s_ for s_ in MOON_SLOTS if not (s_[0] > 600 and s_[1] > 760)]   # TikTok's buttons


def hits(b1, b2):
    return b1[0] < b2[0] + b2[2] and b2[0] < b1[0] + b1[2] and b1[1] < b2[1] + b2[3] and b2[1] < b1[1] + b1[3]


def cover(box, M):
    x, y, bw, bh = box
    x0, y0, x1, y1 = (int(v * w / W) for v in (x, y, x + bw, y + bh))
    reg = M[max(y0, 0):y1, max(x0, 0):x1]
    return float(reg.mean()) if reg.size else 1.0


g_manual = json.loads(a.garland) if a.garland else []
views = [c[3] for c in json.load(open(a.spec))["cuts"]] if a.spec else []
m_manual = json.loads(a.moon) if a.moon else []
placed, prev = [], None
for k in range(len(bounds) - 1):
    f0, f1 = bounds[k], bounds[k + 1]
    t0, t1 = f0 / fps, min((f1 / fps if f1 < len(F) else dur), dur)
    if f1 <= f0:
        continue
    # garland: off only when the garment itself fills the top band (shirt close-ups)
    yb, xb = int(230 * h / H), int(SWAG * w / W)
    band = float(np.concatenate([clothes[f0:f1, :yb, :xb].ravel(), clothes[f0:f1, :yb, w - xb:].ravel()]).mean())
    view = views[k] if k < len(views) else None
    if view == "detail":
        show_g = band < 0.15          # close-up: only where the top corners are background
    elif view is not None:
        show_g = True                 # wide cut: corners are background, arms or the shirt above the trousers
    else:
        show_g = not (a.garment == "baju" and band > 0.35)
    if k < len(g_manual) and g_manual[k] is not None:
        show_g = bool(g_manual[k])
    item = {"t": [round(t0, 2), round(t1, 2)], "garland": show_g, "top_band_garment": round(band, 3)}
    if need_moon:
        M = person[f0:f1].max(0).astype(np.float32)
        forced = m_manual[k] if k < len(m_manual) else None
        if forced == "none":
            pass
        elif isinstance(forced, list):
            item["moon"] = [forced[0], forced[1]]
            item["moon_person"] = round(cover((forced[0] + 30, forced[1] + 30, MW - 60, MH - 50), M), 3)
        else:
            best = None
            for r, sl in enumerate(MOON_SLOTS):
                b = (sl[0] + 30, sl[1] + 30, MW - 60, MH - 50)
                sc = cover(b, M) + 0.002 * r - (0.01 if sl == prev else 0)
                sc += sum(1.0 for at0, at1, ax, ay, aw, ah in avoid if at0 < t1 and at1 > t0 and hits(b, (ax, ay, aw, ah)))
                if best is None or sc < best[0]:
                    best = (sc, sl)
            if best[0] <= a.max_overlap + 0.03:
                item["moon"] = list(best[1]); item["moon_person"] = round(best[0], 3)
        prev = tuple(item["moon"]) if "moon" in item else None
    placed.append(item)

# ---------------------------------------------------------------- render
groups = {"g": [(p["t"], (0, 0)) for p in placed if p["garland"]],
          "m": [(p["t"], tuple(p["moon"])) for p in placed if p.get("moon")]}
inputs, chain, last, n, idx = [], [], "0:v", 0, 0
for pref, U in groups.items():
    if not U:
        continue
    idx += 1
    inputs += ["-stream_loop", "-1", "-framerate", str(FPS), "-i", os.path.join(tmp, f"{pref}_%03d.png")]
    labs = [f"{pref}{j}" for j in range(len(U))]
    chain.append(f"[{idx}:v]format=rgba," + (f"split={len(U)}" + "".join(f"[{l}]" for l in labs)
                                             if len(U) > 1 else f"null[{labs[0]}]"))
    for (tt, (x, y)), l in zip(U, labs):
        end = tt[1] if tt[1] < dur - 0.01 else dur + 1
        chain.append(f"[{last}][{l}]overlay={x}:{y}:shortest=1:enable='between(t,{tt[0]:.3f},{end:.3f})'[o{n}]")
        last = f"o{n}"; n += 1
if n == 0:
    sys.exit("nothing placed: force the garland with --garland on a wide cut")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.src, *inputs, "-filter_complex", ";".join(chain),
                "-map", f"[{last}]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", a.dst], check=True)
shutil.rmtree(tmp, ignore_errors=True)
print(json.dumps(placed))
