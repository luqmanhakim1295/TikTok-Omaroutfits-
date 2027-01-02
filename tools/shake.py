#!/usr/bin/env python3
"""Camera shake and blur profile of a source window (owner, 2027-01-01:
"Tak nak video jadi gegar gegar, jangan ambil part blur").

    python3 tools/shake.py clip.MOV start dur          # one window
    python3 tools/shake.py --plan "<history scenes string>" --dir rawdir
    python3 tools/shake.py --scan clip t0 t1 --win 1.8   # steadiest windows

For each frame pair the global shift of the whole picture is measured with
phase correlation on a downscaled grey frame (pixels at 1080 px width). The
slow drift of a hand-held camera (or a pan) is removed with a 0.5 s moving
average; what is left is the shake (jitter). Printed per window:

  jitter  median |high-pass shift| per frame, px at 1080 wide
  p90     90th percentile of it
  lap     median Laplacian variance (sharpness) of the frames at 1080 wide
  sharp   lap as a share of the clip's sharp end (90th percentile of the
          Laplacian over the clip's keyframes)
  verdict ok / SHAKY (p90 > 2.5 px) / SOFT (sharp < 0.7)

SOFT is measured against the clip's SHARP end, not its median (owner,
2027-01-02: "banyak scene blur ko pilih, kenapa asyik berulang je
kesilapan?"). Tripod and hand-held clips drift in and out of focus for whole
stretches; against the median a soft stretch passed when half the clip was
soft (belt video: IMG_1040 20.65 and 58.67, IMG_1038 13.85/115.4/118.3).
Never use a SOFT window; a close-up and a wide cut of the same clip are
both judged against that clip.

Tripod clips read ~0.1-0.4 px. Hand-held close-ups up to ~1.5 px look steady
after the slow motion; above ~2.5 px at p90 they wobble on screen (the
interpolated slow motion makes it worse). A person moving fills part of the
frame and can raise the value: look at the strip before rejecting a tripod cut.
"""
import sys, cv2, numpy as np


def lap1080(grey):
    """Laplacian variance at 1080 px wide, the scale the video is watched at
    (full 4K frames are dominated by sensor noise and hide focus blur)."""
    h, w = grey.shape[:2]
    if w != 1080:
        grey = cv2.resize(grey, (1080, round(h * 1080 / w)), interpolation=cv2.INTER_AREA)
    return cv2.Laplacian(grey, cv2.CV_64F).var()


def series(path, t0, dur):
    """Per-frame high-pass shake (px at 1080 wide) and Laplacian, plus fps.
    Frames are streamed (a minute of 1080p held in memory is ~11 GB)."""
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    prev, win, sh, lap, w, sc = None, None, [], [], None, None
    for _ in range(int(dur * fps)):
        ok, f = cap.read()
        if not ok:
            break
        grey = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if w is None:
            w = f.shape[1]; sc = 360 / w
        lap.append(lap1080(grey))
        g = cv2.resize(grey, None, fx=sc, fy=sc).astype(np.float32)
        if win is None:
            win = cv2.createHanningWindow(g.shape[::-1], cv2.CV_32F)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g, win)
            sh.append((dx, dy))
        prev = g
    cap.release()
    if len(sh) < 3:
        return None
    lap = np.array(lap)
    sh = np.array(sh) / sc * (1080 / w)
    path_xy = np.cumsum(sh, axis=0)
    k = max(3, int(fps * 0.5) | 1)
    ker = np.ones(k) / k
    smooth = np.stack([np.convolve(np.pad(path_xy[:, i], k // 2, mode="edge"), ker, "valid") for i in range(2)], 1)
    hp = np.linalg.norm(np.diff(path_xy - smooth, axis=0), axis=1)
    return hp, lap, fps


_REF = {}


def clip_ref(path):
    """90th percentile of the Laplacian over the clip's keyframes (about one a
    second): what this camera and clip look like when they are in focus."""
    if path in _REF:
        return _REF[path]
    import subprocess
    cap = cv2.VideoCapture(path)
    ok, f = cap.read(); cap.release()
    if not ok:
        return None
    h, w = f.shape[:2]
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-i", path, "-vsync", "vfr",
                           "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    laps = []
    while True:
        b = pr.stdout.read(w * h)
        if len(b) < w * h:
            break
        laps.append(lap1080(np.frombuffer(b, np.uint8).reshape(h, w)))
    pr.wait()
    _REF[path] = float(np.percentile(laps, 90)) if laps else None
    return _REF[path]


def verdict(p90, lap, ref):
    if p90 > 2.5:
        return "SHAKY"
    if ref and lap < 0.7 * ref:
        return "SOFT"
    return "ok"


def profile(path, t0, dur):
    r = series(path, t0, dur)
    if r is None:
        return None
    hp, lap, _ = r
    return float(np.median(hp)), float(np.percentile(hp, 90)), float(np.median(lap))


def scan(path, t0, t1, win, top=12):
    hp, lap, fps = series(path, t0, t1 - t0)
    n = int(win * fps)
    rows = []
    for i in range(0, len(hp) - n, max(1, int(fps * 0.2))):
        rows.append((float(np.percentile(hp[i:i + n], 90)), float(np.median(lap[i:i + n])), t0 + i / fps))
    ref = clip_ref(path)
    print(f"clip sharp end (p90 keyframe lap) {ref:.0f}; best {win} s windows, ok first "
          f"(p90 shake px, lap, share of the sharp end):")
    rows = [(verdict(p90, l, ref) != "ok", p90, l, t) for p90, l, t in rows]
    for bad, p90, l, t in sorted(rows)[:top]:
        print(f"  {t:7.2f}  p90 {p90:4.2f}  lap {l:6.0f}  sharp {l / ref:4.2f}  {verdict(p90, l, ref)}")


def main():
    a = sys.argv[1:]
    if a and a[0] == "--scan":
        win = float(a[a.index("--win") + 1]) if "--win" in a else 1.8
        return scan(a[1], float(a[2]), float(a[3]), win)
    if a and a[0] == "--plan":
        # "IMG_0723 131.00-132.94 front; ..." with --dir rawdir
        scenes, raw = a[1], a[3] if len(a) > 3 and a[2] == "--dir" else "."
        rows = []
        for s in scenes.split(";"):
            p = s.split()
            t0, t1 = map(float, p[1].split("-"))
            rows.append((f"{raw}/{p[0]}.MOV", t0, t1 - t0, " ".join(p[2:])))
    else:
        rows = [(a[0], float(a[1]), float(a[2]), "")]
    res = [(r, profile(r[0], r[1], r[2])) for r in rows]
    for (path, t0, dur, lab), pr in res:
        if pr is None:
            print(path, t0, "no frames"); continue
        j, p90, lap = pr
        ref = clip_ref(path)
        v = verdict(p90, lap, ref)
        print(f"{path.split('/')[-1]:14s} {t0:7.2f} +{dur:4.2f} {lab:14s} jitter {j:4.2f} p90 {p90:4.2f} lap {lap:6.0f} "
              f"sharp {lap / ref if ref else 0:4.2f} {v}")


if __name__ == "__main__":
    main()
