#!/usr/bin/env python3
"""Cut boundaries on a song's beats, every cut 1.5-2.0 s (owner, 2027-01-01:
"1 scene tu jangan lama sangat, max 2 saat dah cukup ... jangan slow dan
jangan laju sangat").

usage: python3 tools/cutgrid.py song.mp3 end [--start 0] [--min 1.5] [--max 2.0]

`end` is where the video ends in the song (a gap between lyric lines). Every
boundary is a detected beat (tools/beatsync.beat_grid), or a half-beat when
whole beats cannot give 1.5-2.0 s; a dynamic programme
picks the path from start to end whose cut lengths all lie in [min, max] and
stay closest to an even pace (target 1.8 s). If no path ends exactly at
`end`, it prints the nearest beat ends that work. Prints the boundaries and
the "len" values for the soul_edit spec (song time minus start).
"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beatsync import beat_grid

a = sys.argv[1:]
song, end = a[0], float(a[1])
opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
start, lo, hi, target = opt("--start", 0.0), opt("--min", 1.5), opt("--max", 2.0), opt("--target", 1.8)
per, beats, _, _ = beat_grid(song)
bt = [float(b) for b in beats]
# half-beats are allowed too (still on the music), with a small penalty, so a
# tempo whose whole beats skip over 1.5-2.0 s (or a first beat far from 0)
# still gets an even 1.5-2.0 s pace
half = [(x + y) / 2 for x, y in zip(bt, bt[1:])]
cand = {round(start, 3): 0.0, round(end, 3): 0.0}
for b in bt:
    if start + lo - 0.01 <= b <= end + 1.0:
        cand.setdefault(round(b, 3), 0.0)
for b in half:
    if start + lo - 0.01 <= b <= end + 1.0:
        cand.setdefault(round(b, 3), 0.04)
pts = sorted(cand)
n = len(pts)
cost = [np.inf] * n; prev = [-1] * n; cost[0] = 0.0
for j in range(1, n):
    for i in range(j):
        L = pts[j] - pts[i]
        if lo - 0.01 <= L <= hi + 0.01 and cost[i] < np.inf:
            c = cost[i] + (L - target) ** 2 + cand[pts[j]]
            if c < cost[j]:
                cost[j], prev[j] = c, i
print(f"beat {per:.3f} s ({60 / per:.0f} bpm)")
ie = pts.index(round(end, 3))
if cost[ie] == np.inf:
    ok = [k for k, p in enumerate(pts) if cost[k] < np.inf and abs(p - end) <= 2.0]
    if not ok:
        sys.exit(f"no 1.5-2.0 s path ends near {end}")
    ie = min(ok, key=lambda k: (abs(pts[k] - end), cost[k]))
    print(f"no path ends exactly at {end}; nearest end that works: {pts[ie]} "
          f"(check it is still in a gap between lyric lines; the other ends: {[pts[k] for k in ok]})")
b, k = [], ie
while k >= 0:
    b.append(pts[k]); k = prev[k]
b = b[::-1]
L = [round(y - x, 3) for x, y in zip(b, b[1:])]
print("bounds", b)
print("lens", L, f"({len(L)} cuts, {b[-1] - b[0]:.2f} s)")
hb = [x for x in b[1:-1] if cand[x] > 0]
if hb:
    print("on half-beats:", hb)
