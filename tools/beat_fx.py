"""Beat-driven camera moves on a finished cut (owner, 2026-12-30, Kurta Ammar
test: "edit video ... ikut rhythm music ni, no vo. Pastikan video ada soul
dengan movement, zoom dan sebagainya").

usage: python3 tools/beat_fx.py in.mp4 out.mp4 --cuts 1.347 2.008 ...
          [--punch 0.10] [--pulses 4.005:0.035 6.676:0.02 ...]
          [--zoomblur 2.682 10.008] [--dip 2.98] [--fade-out 0.35] [--trim 14.70]

--cuts      cut times (the music's hits). Each cut gets a punch: the first
            0.22 s zooms from 100+punch % back to 100 % (eased).
--pulses    t:amount  a quick "breath" on a strong beat inside a cut:
            +amount scale with a 90 ms decay, so the frame bumps with the kick.
--zoomblur  cuts that get a radial zoom-blur pass (about 0.07 s either side),
            like a whip-zoom from one shot into the next.
--dip       cuts that flash through black (~0.05 s black, eased), like a
            hanger-to-worn reveal.
--fade-out  fade to black over the last seconds (after --trim).
No colour grade (owner 2026-11-13). Frames are streamed.
"""
import argparse, json, subprocess
import numpy as np, cv2

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--cuts", type=float, nargs="+", required=True)
ap.add_argument("--punch", type=float, default=0.10)
ap.add_argument("--pulses", nargs="*", default=[])
ap.add_argument("--zoomblur", type=float, nargs="*", default=[])
ap.add_argument("--dip", type=float, nargs="*", default=[])
ap.add_argument("--fade-out", type=float, default=0.0)
ap.add_argument("--trim", type=float, default=None)
a = ap.parse_args()
pulses = [tuple(map(float, p.split(":"))) for p in a.pulses]

p = json.loads(subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
     "stream=width,height,r_frame_rate:format=duration", "-of", "json", a.src],
    capture_output=True, text=True).stdout)
st = p["streams"][0]
W, H = st["width"], st["height"]
num, den = map(int, st["r_frame_rate"].split("/")); fps = num / den
dur = a.trim or float(p["format"]["duration"])
nmax = int(round(dur * fps))

dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                       stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                        "-s", f"{W}x{H}", "-r", f"{num}/{den}", "-i", "-", "-c:v", "libx264", "-crf", "16",
                        "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.dst],
                       stdin=subprocess.PIPE)


def scaled(f, s):
    if abs(s - 1) < 1e-4:
        return f
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


n = 0
while n < nmax:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    t = n / fps
    s = 1.0
    since = [t - c for c in a.cuts if 0 <= t - c < 0.22]
    if since:
        u = since[0] / 0.22
        s *= 1 + a.punch * (1 - u) ** 2
    for pt, amt in pulses:
        d = t - pt
        if 0 <= d < 0.35:
            s *= 1 + amt * np.exp(-d / 0.09)
    f = scaled(f, s)
    zb = [abs(t - c) for c in a.zoomblur if abs(t - c) < 0.075]
    if zb:
        k = 1 - zb[0] / 0.075              # 1 on the cut, 0 at the edges
        acc = np.zeros_like(f, np.float32)
        steps = 7
        for i in range(steps):
            acc += scaled(f, 1 + 0.16 * k * i / (steps - 1)).astype(np.float32)
        f = (acc / steps).astype(np.uint8)
    for c in a.dip:                        # quick dip to black on a cut
        d = abs(t - c)
        if d < 0.09:
            g = min(1.0, max(0.0, (d - 0.025) / 0.065))
            f = (f.astype(np.float32) * g).astype(np.uint8)
    if a.fade_out and t > dur - a.fade_out:
        g = max(0.0, (dur - t) / a.fade_out)
        f = (f.astype(np.float32) * g).astype(np.uint8)
    enc.stdin.write(np.ascontiguousarray(f).tobytes())
    n += 1
dec.stdout.close(); dec.terminate()
enc.stdin.close(); enc.wait()
print(n, "frames", round(n / fps, 3), "s")
