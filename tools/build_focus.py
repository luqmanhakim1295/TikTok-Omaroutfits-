"""Build a focus-mode shirt video from a cut list, framing every wide cut
from the mouth down and on the body's centre line (tools/shirtframe.py).

usage: python3 tools/build_focus.py spec.json rawdir out.mp4 workdir

spec.json:
{"style": "classic" | "flash_punch" | "torn_glitch" | "cinematic" | "fast_beat" | "text_behind" | "split_screen" | "detail_first" | "boutique",
 "tops": {"IMG_0275.MOV": 150},          # mouth-line row for back/side views per clip
 "ch": {"IMG_0275.MOV": 3400},           # crop height per clip (room to centre)
 "cuts": [["IMG_0275.MOV", 131.6, 2.0, "back"],   # optional 5th item: crop height for this cut, 6th: {"top": row, "cx": centre} overrides
          ["IMG_0278.MOV", 82.2, 1.5, "detail"], ...],
 "text": {...fx_style spec...},           # text_behind only
 "dip": 6,                                # boutique: index of the cut that gets the quick dip to black
 "tilt": 640,                             # cinematic: tilt-up travel of the first cut (px); no colour grade (owner 2026-11-13)
 "garment": "seluar"}                     # trousers: waist-to-shoe crops tracked on the legs
                                          # (tops default 240, ch 3600, rows 0.4-0.98)
views: front (mouth line from the pose fit), back / side (row from "tops",
torso-mask centre), detail (full frame). Writes the plan and x-expressions to
workdir, renders, then applies the style's post effect.
"""
import json, os, subprocess, sys

spec_path, raw, out, work = sys.argv[1:5]
here = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(spec_path))
style = spec["style"]
os.makedirs(work, exist_ok=True)
seluar = spec.get("garment") == "seluar"
motion_wide = {"cinematic": "drift", "fast_beat": "snap"}.get(style, "push_bottom" if seluar else "push_top")
motion_det = {"cinematic": "drift"}.get(style, "push_soft")
plan, cuts_t, t = [], [], 0.0
for k, (clip, start, length, view, *over) in enumerate(spec["cuts"]):
    if view == "detail":
        # optional overrides: [.., "detail", ch, {"top": row}] to keep a face out
        o = dict(over[1]) if len(over) > 1 else {}
        plan.append([clip, start, length, o.get("top", 0), 1080, over[0] if over else 3840, motion_det])
    elif seluar:
        # Trousers (CLAUDE.md 6b): waist to shoes, crop 90 %+ of the height,
        # x tracked on the legs with segtrack.py.
        o = dict(over[1]) if len(over) > 1 else {}
        ch = int(over[0] if over else spec.get("ch", {}).get(clip, 3600))
        top = int(o.get("top", spec.get("tops", {}).get(clip, 240)))
        cw = int(ch * 9 / 16) // 2 * 2
        xe = os.path.join(work, f"x{k}.txt")
        expr = subprocess.run([sys.executable, os.path.join(here, "segtrack.py"), os.path.join(raw, clip), str(start),
                               str(length), str(cw), "--rows", *map(str, spec.get("rows", [0.4, 0.98]))],
                              capture_output=True, text=True, check=True).stdout.strip()
        if "cx" in o or "dx" in o:
            # Manual centre (source px) when the leg mask is pulled off (crossed
            # leg, shoe pointing forward); "dx" shifts the tracked crop instead.
            sys.path.insert(0, os.path.join(here, ".."))
            import edit_video
            W = edit_video.probe(os.path.join(raw, clip))[0]
            if "cx" in o:
                expr = str(max(0, min(W - cw, int(o["cx"]) - cw // 2)))
            else:
                expr = f"max(0,min({W - cw},({expr})+{int(o['dx'])}))"
        open(xe, "w").write(expr + "\n")
        print(k, clip, start, view, {"top": top, "ch": ch, "cw": cw})
        if style == "cinematic" and k == 0:
            # tilt up from the shoes to the waist, within the frame
            sys.path.insert(0, os.path.join(here, ".."))
            import edit_video
            H = edit_video.probe(os.path.join(raw, clip))[1]
            travel = max(0, min(spec.get("tilt", 600), H - ch - top))
            top = f"'{top + travel}-{travel}*pow(min(t/{length},1),2)*(3-2*min(t/{length},1))'"
        plan.append([clip, start, length, top, 1080, ch, motion_wide, os.path.basename(xe)])
    else:
        xe = os.path.join(work, f"x{k}.txt")
        cmd = [sys.executable, os.path.join(here, "shirtframe.py"), os.path.join(raw, clip),
               str(start), str(length), xe, "--ch", str(over[0] if over else spec["ch"][clip])]
        o = dict(over[1]) if len(over) > 1 else {}
        top_row = o.get("top", spec["tops"][clip])
        cmd += (["--noface"] if view != "front" else []) + ["--top", str(top_row)]
        if "cx" in o:
            cmd += ["--cx", str(o["cx"])]
        r = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1])
        if "dx" in o:
            # shift the tracked shirt crop sideways (source px) when qc centre
            # still reads off (e.g. crossed arms pull the shoulder estimate)
            sys.path.insert(0, os.path.join(here, ".."))
            import edit_video
            W = edit_video.probe(os.path.join(raw, clip))[0]
            cw = int(r["ch"] * 9 / 16) // 2 * 2
            ex = open(xe).read().strip()
            open(xe, "w").write(f"max(0,min({W - cw},({ex})+{int(o['dx'])}))\n")
            r["dx"] = int(o["dx"])
        print(k, clip, start, view, r)
        top = r["top"]
        if style == "cinematic" and k == 0:
            travel = spec.get("tilt", 600)
            top = f"'{top + travel}-{travel}*pow(min(t/{length},1),2)*(3-2*min(t/{length},1))'"
        plan.append([clip, start, length, top, 1080, r["ch"], motion_wide, os.path.basename(xe)])
    t += length
    cuts_t.append(round(t, 3))
cuts_t = cuts_t[:-1]
pj = os.path.join(work, "plan.json")
json.dump(plan, open(pj, "w"), indent=1)
base = os.path.join(work, "base.mp4")
cmd = [sys.executable, os.path.join(here, "render_plan.py"), pj, raw, base, "--fps", "60"]
# No colour grade on any video, cinematic included (owner, 2026-11-13:
# "lepasni edit jangan letak filter"); a "grade" key in a spec is ignored.
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
fx = [sys.executable, os.path.join(here, "style_fx.py"), base, out, "--cuts", *map(str, cuts_t)]
if style == "flash_punch":
    subprocess.run(fx + ["--flash", "--punch"], check=True, stdout=subprocess.DEVNULL)
elif style == "torn_glitch":
    tears = [str(c) for i, c in enumerate(cuts_t) if i % 2 == 0]
    gl = [str(c) for i, c in enumerate(cuts_t) if i % 2 == 1]
    subprocess.run(fx + ["--tears", *tears, "--glitches", *gl], check=True, stdout=subprocess.DEVNULL)
elif style == "text_behind":
    sp = os.path.join(work, "text.json"); json.dump(spec["text"], open(sp, "w"))
    subprocess.run([sys.executable, os.path.join(here, "fx_style.py"), base, out, sp], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
elif style == "split_screen":
    # Opener: the first two wide cuts (front, back) side by side for the
    # length of the first cut, then the rest of the cuts full screen.
    a, b = spec["cuts"][0][2], spec["cuts"][1][2]
    L = min(a, b)
    fc = (f"[0:v]trim=0:{L},setpts=PTS-STARTPTS,split=2[f1][f2];"
          f"[0:v]trim={a}:{a + L},setpts=PTS-STARTPTS,scale=520:924[bk];"
          f"[f1]scale=1080:1920,boxblur=30:3,eq=brightness=-0.12[bg];[f2]scale=520:924[fr];"
          f"[bg][fr]overlay=13:498[t1];[t1][bk]overlay=547:498,setsar=1[op];"
          f"[0:v]trim={a + b},setpts=PTS-STARTPTS[rest];[op][rest]concat=n=2:v=1[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base, "-filter_complex", fc, "-map", "[v]",
                    "-r", "60", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", out], check=True)
    t = t - a - b + L
    cuts_t = [round(c - a - b + L, 3) for c in cuts_t[1:]]
elif style == "boutique":
    # Clean boutique look (study of a reference shop video, 2026-12-29,
    # .claude/skills/boutique-edit): hard cuts everywhere except one quick
    # dip to black (about 0.1 s down, 0.1 s up) where the video moves from
    # the worn-outfit opener to the detail section.
    k = int(spec.get("dip", min(5, len(cuts_t) - 1)))
    if 0 <= k < len(cuts_t):
        c = cuts_t[k]
        fc = (f"color=black:s=1080x1920:r=60:d={t:.3f},format=rgba,"
              f"geq=r=0:g=0:b=0:a='255*max(0,1-abs(T-{c:.3f})/0.11)'[k];"
              f"[0:v][k]overlay=0:0:shortest=1,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", base, "-filter_complex", fc, "-map", "[v]",
                        "-r", "60", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", out], check=True)
    else:
        os.replace(base, out)
else:
    os.replace(base, out)
print("cuts", [0.0] + cuts_t + [round(t, 3)])
