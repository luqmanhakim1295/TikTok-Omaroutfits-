"""Put the cuts of a spec on the beat of the music bed (owner, 2026-12-29:
"cuba masukkan sekali music bagi rhythm selari dgn video").

usage:
  python3 tools/beatsync.py beats music.mp3
      prints tempo and the beat grid (first beats)
  python3 tools/beatsync.py sync spec.json music.mp3 VO_END out_spec.json
          [--mix mix.json] [--labels labels.json] [--cuts cuts.txt]
          [--from SECONDS] [--max-shift 0.32] [--min-cut 0.45] [--max-len 30]

sync: picks music_start on a strong beat (bar start) so that video t=0 lands
on it. It then moves every internal cut boundary to the nearest beat, never
by more than --max-shift and never making a cut shorter than --min-cut. The
end of the video goes to the first beat after VO_END (the VO end time + 0.1 s),
unless that would pass --max-len. A cut normally keeps its start in the clip
and gains or loses at its end. List cut indices under "keep_end" in the spec
to move the start instead, for example a phone-into-pocket cut that must end
with the phone fully in. The script writes:
  out_spec.json  the spec with new durations ("beat_synced" records the grid)
  --mix          mix.json gets "music_start" (and "beat")
  --labels       label start/end moved with the boundaries they sat on
  --cuts         cuts.txt with the new boundaries
After syncing, re-check the first/last frames of every changed cut (one
movement, phone fully in, no skin), because a window end moved by up to 0.3 s.
"""
import json, subprocess, sys
import numpy as np

SR, HOP, N = 22050, 256, 1024


def flux_of(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    fr = np.lib.stride_tricks.sliding_window_view(x, N)[::HOP] * np.hanning(N).astype(np.float32)
    S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)))
    f = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    return (f - f.mean()) / (f.std() + 1e-9)


def beat_grid(path):
    f = flux_of(path)
    fps = SR / HOP
    ac = np.correlate(f, f, "full")[len(f) - 1:]
    lags = np.arange(len(ac)) / fps
    ok = (lags > 60 / 160) & (lags < 60 / 70)          # beat period for 70-160 bpm
    per = lags[ok][np.argmax(ac[ok])]
    # refine the period and phase with a comb over the whole track
    best = (-1e9, per, 0.0)
    for p in np.arange(per * 0.985, per * 1.015, 0.0005):
        for ph in np.arange(0, p, 1 / fps):
            idx = np.round((ph + np.arange(0, len(f) / fps - ph, p)) * fps).astype(int)
            idx = idx[idx < len(f)]
            sc = f[idx].mean()
            if sc > best[0]:
                best = (sc, p, ph)
    _, per, ph = best
    beats = ph + np.arange(0, len(f) / fps - ph, per)
    # snap each beat to the local flux peak (+-35 ms) so slow drift is absorbed
    w = int(0.035 * fps)
    out = []
    for b in beats:
        i = int(round(b * fps)); lo, hi = max(i - w, 0), min(i + w + 1, len(f))
        out.append((lo + int(np.argmax(f[lo:hi]))) / fps if hi > lo else b)
    beats = np.array(out)
    strength = np.array([f[min(int(round(b * fps)), len(f) - 1)] for b in beats])
    # bar phase: which of 4 beats is strongest on average = downbeat
    bar0 = int(np.argmax([strength[k::4].mean() for k in range(4)]))
    return float(per), beats, strength, bar0


def main():
    a = sys.argv[1:]
    if a[0] == "beats":
        per, beats, st, bar0 = beat_grid(a[1])
        print(f"tempo {60 / per:.1f} bpm, beat {per:.3f} s, bar {4 * per:.3f} s, downbeat phase {bar0}")
        print("beats:", [round(b, 3) for b in beats[:16]])
        return
    assert a[0] == "sync"
    opts = {"--mix": None, "--labels": None, "--cuts": None, "--from": "0", "--max-shift": "0.32",
            "--min-cut": "0.45", "--max-len": "30"}
    pos = []
    i = 1
    while i < len(a):
        if a[i] in opts: opts[a[i]] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    spec_p, music, vo_end, out_p = pos[0], pos[1], float(pos[2]), pos[3]
    spec = json.load(open(spec_p))
    cuts = spec["cuts"]
    durs = [float(c[2]) for c in cuts]
    old = np.concatenate([[0], np.cumsum(durs)])
    per, beats, st, bar0 = beat_grid(music)
    total_needed = max(vo_end, old[-1])
    # music_start: a downbeat after --from that leaves room for the whole video
    music_len = beats[-1]
    cands = [b for k, b in enumerate(beats) if (k - bar0) % 4 == 0 and b >= float(opts["--from"])
             and b + total_needed + per < music_len]
    ms = cands[0] if cands else 0.0
    grid = beats[beats >= ms] - ms                      # beats in video time
    maxs, minc = float(opts["--max-shift"]), float(opts["--min-cut"])
    keep_end = set(spec.get("keep_end", []))
    new = [0.0]
    for k in range(1, len(old) - 1):
        t = old[k]
        b = grid[np.argmin(np.abs(grid - t))]
        if abs(b - t) > maxs or b - new[-1] < minc:
            later = grid[(grid >= new[-1] + minc) & (np.abs(grid - t) <= maxs)]
            b = later[0] if len(later) else t
        new.append(float(b))
    end = grid[grid >= vo_end - 1e-3]
    end_t = float(end[0]) if len(end) and end[0] <= float(opts["--max-len"]) else vo_end
    if end_t - new[-1] < minc:
        end_t = max(end_t, new[-1] + minc)
    new.append(end_t)
    new = np.array(new)
    report = []
    for k, c in enumerate(cuts):
        d_old, d_new = durs[k], float(new[k + 1] - new[k])
        if k in keep_end:   # keep the window end in the clip, move its start
            c[1] = round(float(c[1]) + (d_old - d_new), 3)
        c[2] = round(d_new, 3)
        report.append(f"cut {k}: {old[k]:.2f}-{old[k + 1]:.2f} -> {new[k]:.2f}-{new[k + 1]:.2f}"
                      f" ({d_new - d_old:+.2f} s{' start moved' if k in keep_end else ''})")
    spec["beat_synced"] = {"music_start": round(float(ms), 3), "beat": round(per, 4),
                           "bpm": round(60 / per, 1), "end": round(end_t, 3)}
    json.dump(spec, open(out_p, "w"), indent=1, ensure_ascii=False)
    if opts["--mix"]:
        m = json.load(open(opts["--mix"]))
        m["music_start"] = round(float(ms), 3); m["beat"] = round(per, 4)
        json.dump(m, open(opts["--mix"], "w"))
    if opts["--labels"]:
        L = json.load(open(opts["--labels"]))
        def mv(t):
            j = int(np.argmin(np.abs(old - t)))
            return round(float(new[j]), 3) if abs(old[j] - t) < 0.05 else round(float(t), 3)
        for l in L:
            l["start"], l["end"] = mv(l["start"]), mv(l["end"])
        json.dump(L, open(opts["--labels"], "w"))
    if opts["--cuts"]:
        open(opts["--cuts"], "w").write(" ".join(str(round(float(x), 3)) for x in new))
    print(f"tempo {60 / per:.1f} bpm, music_start {ms:.3f}, video {end_t:.2f} s (VO ends {vo_end:.2f})")
    print("\n".join(report))


if __name__ == "__main__":
    main()
