#!/usr/bin/env python3
"""Steady a hand-held close-up (owner, 2027-01-01: "Tak nak video jadi gegar
gegar"). vidstab locks onto the moving hand in our close-ups (it made the
fabric wobble more), so this follows the shift of the whole picture instead:
phase correlation of each frame against the previous one (the garment fills
most of the frame), a smoothed camera path (Gaussian, sigma 0.35 s), and each
frame moved by the difference. A fixed zoom just large enough for the largest
correction hides the borders (capped at 6 %); corrections beyond the cap are
clipped, so a real pan is kept.

usage: python3 tools/stabilise.py src.mp4 start dur out.mp4 [--scale 2160]
Prints the zoom used and the shake (p90 px at 1080 wide) before and after.
"""
import subprocess, sys
import cv2, numpy as np

src, t0, dur, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
H = int(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 0

cap = cv2.VideoCapture(src)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
frames = []
for _ in range(int(round(dur * fps))):
    ok, f = cap.read()
    if not ok:
        break
    if H and f.shape[0] != H:
        f = cv2.resize(f, (int(round(f.shape[1] * H / f.shape[0] / 2)) * 2, H), interpolation=cv2.INTER_LANCZOS4)
    frames.append(f)
cap.release()
h, w = frames[0].shape[:2]
sc = 360 / w
win = None
prev, shifts = None, [(0.0, 0.0)]
for f in frames:
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None, fx=sc, fy=sc).astype(np.float32)
    if win is None:
        win = cv2.createHanningWindow(g.shape[::-1], cv2.CV_32F)
    if prev is not None:
        (dx, dy), _ = cv2.phaseCorrelate(prev, g, win)
        shifts.append((dx / sc, dy / sc))
    prev = g
path = np.cumsum(np.array(shifts), axis=0)
sig = 0.35 * fps
r = int(3 * sig)
ker = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); ker /= ker.sum()
smooth = np.stack([np.convolve(np.pad(path[:, i], r, mode="edge"), ker, "valid") for i in range(2)], 1)
corr = smooth - path                                   # move each frame by this
cap_px = np.array([w, h]) * 0.06 / 2
corr = np.clip(corr, -cap_px, cap_px)
need = np.max(np.abs(corr) / (np.array([w, h]) / 2), axis=0).max() if len(corr) else 0
zoom = 1 + min(0.06, need) + 0.004


def p90(sh):
    p = np.cumsum(sh, axis=0)
    s = np.stack([np.convolve(np.pad(p[:, i], 7, mode="edge"), np.ones(15) / 15, "valid") for i in range(2)], 1)
    return float(np.percentile(np.linalg.norm(np.diff(p - s, axis=0), axis=1), 90)) * 1080 / w


before = p90(np.array(shifts))
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                       "-r", f"{fps}", "-i", "-", "-c:v", "libx264", "-crf", "10", "-preset", "veryfast",
                       "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
cx, cy = w / 2, h / 2
for f, (dx, dy) in zip(frames, corr):
    M = np.array([[zoom, 0, (1 - zoom) * cx + dx * zoom], [0, zoom, (1 - zoom) * cy + dy * zoom]])
    ff.stdin.write(cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).tobytes())
ff.stdin.close(); ff.wait()
after = p90(np.array(shifts) + np.diff(np.vstack([[0, 0], corr]), axis=0))
print(f"zoom {zoom:.3f} shake p90 {before:.2f} -> {after:.2f} px")
