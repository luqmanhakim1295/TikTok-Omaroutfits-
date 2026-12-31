"""The "soul" style, the default for every video (owner, 2026-12-30, after the
Kurta Ammar v4 test: "guna style ni untuk semua video lepas ni").

Slow motion that follows the song: every cut's source window is played at
0.6x (intro and ending 0.5x) and motion-interpolated to 60 fps, cuts of
1.5-2.0 s (never over 2 s, owner 2027-01-01) on the song's beats / lyric phrases, an eased 10 % zoom (12 % on close-ups) that
alternates in and out, quick dips through black on the product-to-worn
reveals, wide cuts framed up to the NOSE (never the eyes) and down to the
shoes, a big centred headline on the intro, no feature labels, no raya/bulan
ornaments, watermark last. Music is mixed afterwards (tools/music_mix.py).

usage: python3 tools/soul_edit.py spec.json rawdir out.mp4 workdir

spec.json:
{"garment": "baju" | "seluar" | "jam",
 "headline": "Kurta Ammar|Light blue",       # "Name|Colour"; null for none
 "headline_y": 0.43,                          # move it off the product (e.g. 0.85 on a big watch dial)
 "speed": 0.6,                                # default speed of every cut
 "tops": {"IMG_1050.MOV": 0},                 # nose row for back/side views (from a front cut)
 "ch": {"IMG_1050.MOV": 1820},                # wide crop height per clip (top to the shoes)
 "cuts": [
   {"clip": "IMG_1055.MOV", "start": 0.0, "len": 2.983, "view": "detail", "speed": 0.5},
   {"clip": "IMG_1050.MOV", "start": 13.3, "len": 2.033, "view": "front", "dip": true},
   {"clip": "IMG_1044.MOV", "start": 1.35, "len": 2.65, "view": "detail", "top": 420, "ch": 1500},
   ...],
 "spots": [...],                              # optional watermark.py --spots
 "trim": 19.58}                               # optional total length (default: sum of len)

Pixel values (tops, ch, top, cx, dx) are in SOURCE pixels; 4K sources are
scaled to 2160 high before the slow motion and the values follow.
"start" is the SOURCE time; the cut shows len*speed seconds of the source
stretched to len, so pick windows whose one movement fits in len*speed.
"len" is the OUTPUT length: make the boundaries land on the song's beats
(tools/beatsync.py beats song.mp3) and lyric line starts. views: front (pose
fit, top at the nose line, x on the shoulders), side / back (top from
"tops", torso mask), detail (full frame or "top"/"ch"/"cx" crop), and for
seluar every wide view is tracked on the legs. Optional per cut: "top",
"ch", "cx", "dx" (shift the crop), "motion" (override), "stab"
(tools/stabilise.py on/off; on by default for detail cuts, owner 2027-01-01
"jangan gegar"; it zooms ~6 %),
"rotate" (degrees, at most 3, to level a tilted collar), "dip" (dip
to black INTO this cut), "track": true (let the crop follow the body; off by
default). The wide crop is STATIC per cut (owner, 2026-12-31: the tracked
crop jittered left and right): the tracker's median x, then only the eased
zoom moves. Pick windows where the body stays centred without a pan.
Prints the cut times and the qc centre lines.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, ".."))
import edit_video as e

spec_path, raw, out, work = sys.argv[1:5]
spec = json.load(open(spec_path))
g = spec.get("garment", "baju")
os.makedirs(os.path.join(work, "slow"), exist_ok=True)
cuts = spec["cuts"]
py = sys.executable
_long = [k for k, c in enumerate(cuts) if c["len"] > 2.05]
if _long:
    sys.exit(f"cuts {_long} are over 2 s: the owner's maximum per scene is 2 s (2027-01-01); use 1.5-2.0 s on the beats")


def scale_of(clip):
    """4K sources are scaled to 2160 high before the interpolation (minterpolate
    on 3840 rows is far too slow); the 1920-row output crop loses nothing."""
    h = e.probe(os.path.join(raw, clip))[1]
    return 1.0 if h <= 2200 else 2160 / h


def slow(k, c):
    sp = float(c.get("speed", spec.get("speed", 0.6)))
    f = scale_of(c["clip"])
    dst = os.path.join(work, "slow", f"c{k}.mp4")
    if os.path.exists(dst) and os.path.getsize(dst) > 0 and c.get("_keep", True):
        return dst
    d = c["len"] * sp + 0.05
    src, ss, pre = os.path.join(raw, c["clip"]), c["start"], ""
    sc = f"scale=-2:2160:flags=lanczos," if f < 1 else ""
    if stab_of(c):
        # Hand-held close-ups wobble, and the slow motion makes it worse (owner,
        # 2027-01-01: "Tak nak video jadi gegar gegar"). tools/stabilise.py
        # follows the whole picture (vidstab locked onto the moving hand).
        m = min(0.5, ss)
        tmp = os.path.join(work, "slow", f"c{k}_src.mp4")
        r = subprocess.run([py, os.path.join(here, "stabilise.py"), src, f"{ss - m:.3f}", f"{d + 2 * m:.3f}", tmp,
                            *(["--scale", "2160"] if f < 1 else [])], check=True, capture_output=True, text=True)
        print("stab cut", k, r.stdout.strip().splitlines()[-1])
        src, ss, sc = tmp, m, ""
    rot = float(c.get("rotate", 0))
    if rot:
        # level a slightly tilted collar / placket (at most 3 degrees): rotate,
        # then zoom just enough to hide the corners
        import math
        a = math.radians(max(-3.0, min(3.0, rot)))
        z = math.cos(a) + (16 / 9) * abs(math.sin(a))
        W, H = e.probe(os.path.join(raw, c["clip"]))[:2]
        W, H = (int(round(W * f / 2)) * 2, int(round(H * f / 2)) * 2)
        pre += (f"rotate={a:.5f}:ow=iw:oh=ih:bilinear=1,scale={int(W * z / 2) * 2 + 2}:{int(H * z / 2) * 2 + 2}:flags=lanczos,"
                f"crop={W}:{H},")
    vf = sc + pre + f"setpts=PTS/{sp}" + (",minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
                                         if sp < 0.99 else ",fps=60")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ss:.3f}", "-t", f"{d:.3f}",
                    "-i", src, "-an", "-vf", vf, "-t", f"{c['len']:.3f}",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", dst], check=True)
    if stab_of(c):
        os.remove(tmp)
    return dst


def stab_of(c):
    """Stabilise hand-held detail cuts by default; "stab": true/false overrides."""
    return bool(c.get("stab", c.get("view") == "detail"))


# The slow clips depend on start/len/speed: a changed spec must not reuse old ones.
sig = os.path.join(work, "slow", "spec.json")
old = json.load(open(sig)) if os.path.exists(sig) else []
for k, c in enumerate(cuts):
    key = [c["clip"], c["start"], c["len"], c.get("speed", spec.get("speed", 0.6)), stab_of(c), c.get("rotate", 0)]
    c["_f"] = scale_of(c["clip"])
    # pixel values in the spec are in SOURCE pixels: bring them to the slow clip
    for kk in ("top", "ch", "cx", "dx"):
        if kk in c:
            c[kk] = int(round(c[kk] * c["_f"]))
    c["_keep"] = k < len(old) and old[k] == key
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda kc: slow(*kc), enumerate(cuts)))
json.dump([[c["clip"], c["start"], c["len"], c.get("speed", spec.get("speed", 0.6)), stab_of(c), c.get("rotate", 0)]
           for c in cuts], open(sig, "w"))

def xeval(expr, t):
    """Value of our own piecewise-linear ffmpeg x expression at time t."""
    return float(eval(expr.replace("if(", "If("), {"__builtins__": {}},
                      {"If": lambda c, a, b: a if c else b, "lt": lambda a, b: a < b,
                       "max": max, "min": min, "t": t}))


# Eased zoom per cut, alternating in / out (owner, 2027-01-01: "Banyakkan main
# zoom in out supaya video nampak hidup"): 10 % on wide cuts, 12 % on
# close-ups (was 5 %); "zoom" / "zoom_detail" in the spec override.
zw, zd = int(spec.get("zoom", 10)), int(spec.get("zoom_detail", 12))
# trousers: anchored at the bottom (the shoes stay, the top moves down over
# the shirt); shirts: centred, so the top only moves from the nose towards the
# mouth (never up to the eyes) and the shoes lose ~5 % at most
anc = {"seluar": "bottom"}.get(g, "soft")
zin, zout = f"push_{anc}{zw}", f"pull_{anc}{zw}"
plan, wide = [], []
for k, c in enumerate(cuts):
    clip = f"c{k}.mp4"; path = os.path.join(work, "slow", clip)
    W, H, _ = e.probe(path)
    view = c["view"] if g != "jam" else "detail"
    zoom_in = (k % 2 == 0) or k == len(cuts) - 1          # alternate in / out, end on a slow push
    sf = c["_f"]
    stop = {kk: int(round(v * sf)) for kk, v in spec.get("tops", {}).items()}
    sch = {kk: int(round(v * sf)) for kk, v in spec.get("ch", {}).items()}
    if view == "detail":
        mot = c.get("motion", f"push_soft{zd}" if zoom_in else f"pull_soft{zd}")
        ch = int(c.get("ch", H)); top = int(c.get("top", 0))
        plan.append([clip, 0, c["len"], top, int(c.get("cx", W // 2)), ch, mot])
        continue
    mot = c.get("motion", zin if zoom_in else zout)
    xe = os.path.join(work, f"x{k}.txt")
    ch = min(H, int(c.get("ch", sch.get(c["clip"], H))))
    cw = int(ch * 9 / 16) // 2 * 2
    if g == "seluar":
        top = int(c.get("top", stop.get(c["clip"], int(240 * sf))))
        expr = subprocess.run([py, os.path.join(here, "segtrack.py"), path, "0", str(c["len"]), str(cw),
                               "--rows", "0.4", "0.98"], capture_output=True, text=True, check=True).stdout.strip()
    else:
        cmd = [py, os.path.join(here, "shirtframe.py"), path, "0", str(c["len"]), xe, "--ch", str(ch),
               "--lip", "-0.45"]
        trow = c.get("top", stop.get(c["clip"]))
        if view != "front":
            cmd += ["--noface"]
        if trow is not None:
            cmd += ["--top", str(trow)]
        if "cx" in c:
            cmd += ["--cx", str(c["cx"])]
        r = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1])
        # Nose-level top: the owner wants the nose in (never the eyes). A
        # fixed "top" in the spec wins over the pose estimate.
        top = int(trow) if trow is not None else r["top"]
        ch = r["ch"]; cw = int(ch * 9 / 16) // 2 * 2
        expr = open(xe).read().strip()
        print(k, c["clip"], c["start"], view, {"top": top, "ch": ch, "mouth": r.get("mouth"), "centres": r.get("centres")})
    if not c.get("track", False):
        # Static camera (owner, 2026-12-31: "kejap ke kiri, kejap ke kanan ...
        # tak smooth ... statik je, just main zoom in zoom out"): one crop x
        # per cut, the median of where the tracker would have put it.
        xs = sorted(xeval(expr, i * 0.02) for i in range(int(c["len"] / 0.02) + 1))
        expr = str(int(round(min(max(xs[len(xs) // 2], 0), W - cw))))
    if "dx" in c:
        expr = f"max(0,min({W - cw},({expr})+{int(c['dx'])}))"
    open(xe, "w").write(expr + "\n")
    plan.append([clip, 0, c["len"], top, W // 2, ch, mot, os.path.basename(xe)])
    wide.append(k)
pj = os.path.join(work, "plan.json"); json.dump(plan, open(pj, "w"), indent=1)
base = os.path.join(work, "base.mp4")
subprocess.run([py, os.path.join(here, "render_plan.py"), pj, os.path.join(work, "slow"), base, "--fps", "60"],
               check=True, stdout=subprocess.DEVNULL, cwd=work)

# Real cut times (render rounding drifts a few frames from the sum of lengths).
sd = subprocess.run(["ffmpeg", "-i", base, "-vf", "scale=96:170,select='gt(scene,0.2)',showinfo", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
det = [float(x.split(":")[1]) for x in sd.split() if x.startswith("pts_time:")]
exp, t = [], 0.0
for c in cuts[:-1]:
    t += c["len"]; exp.append(t)
times = [min(det, key=lambda d: abs(d - x)) if det and min(abs(d - x) for d in det) < 0.15 else round(x, 3)
         for x in exp]
total = float(spec.get("trim", sum(c["len"] for c in cuts) - 0.02))
dips = [str(times[k - 1]) for k, c in enumerate(cuts) if k and c.get("dip")]
fx = os.path.join(work, "fx.mp4")
subprocess.run([py, os.path.join(here, "beat_fx.py"), base, fx, "--cuts", *map(str, times), "--punch", "0",
                *(["--dip", *dips] if dips else []), "--fade-out", "0.7", "--trim", f"{total:.3f}"],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
cur = fx
if spec.get("headline"):
    lab = os.path.join(work, "headline.json")
    json.dump([{"start": 0.35, "end": round(times[0] - 0.2, 3), "text": spec["headline"], "y": float(spec.get("headline_y", 0.43)),
                "style": "headline"}], open(lab, "w"))
    hl = os.path.join(work, "hl.mp4")
    subprocess.run([py, os.path.join(here, "feature_text.py"), cur, hl, lab], check=True, stdout=subprocess.DEVNULL)
    cur = hl
wm = [py, os.path.join(here, "watermark.py"), cur, out, "--cuts", *map(str, times)]
if spec.get("spots"):
    wm += ["--spots", json.dumps(spec["spots"])]
r = subprocess.run(wm, capture_output=True, text=True, check=True)
open(os.path.join(work, "wm.json"), "w").write(r.stdout.strip().splitlines()[-1] + "\n")
b = [0.0] + times + [total]
print("cuts", [round(x, 3) for x in b])
for k in wide:
    rows = ["0.4", "0.95"] if g == "seluar" else ["0.15", "0.6"]
    q = subprocess.run([py, os.path.join(here, "qc.py"), "centre", out, "--rows", *rows, str(b[k] + 0.02),
                        str(b[k + 1] - 0.02)], capture_output=True, text=True).stdout
    print("centre cut", k, cuts[k]["view"], [l for l in q.splitlines() if l.startswith("cut")])
