"""Put the music bed on a finished video, no voice-over (owner, 2026-12-29:
"Cuba jangan letak vo. Just letak music dan video tu bagi beats dia sama dgn
music"). Use it after tools/beatsync.py has put the cuts on the beat. Pass
the same music_start that beatsync chose, so t=0 is the downbeat.

usage: python3 tools/music_mix.py video.mp4 music.mp3 out.mp4 --start S
           [--db 0] [--fade-out 0.6] [--lufs -14]

The video stream is copied untouched. The output keeps the video's exact
length. Audio: AAC 192 kbps 48 kHz stereo, loudness-normalised. A fade-in
is not needed (the music starts on a downbeat): there is a 10 ms ramp to
avoid a click, and a short fade at the end.
"""
import argparse, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("music"); ap.add_argument("out")
ap.add_argument("--start", type=float, required=True)
ap.add_argument("--db", type=float, default=0.0)
ap.add_argument("--fade-out", type=float, default=0.6)
ap.add_argument("--lufs", type=float, default=-14)
a = ap.parse_args()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            a.video], capture_output=True, text=True, check=True).stdout)
f = (f"[1:a]atrim={a.start:.3f}:{a.start + dur:.3f},asetpts=PTS-STARTPTS,"
     f"aformat=sample_rates=48000:channel_layouts=stereo,volume={a.db}dB,afade=t=in:d=0.01,"
     f"afade=t=out:st={max(dur - a.fade_out, 0):.3f}:d={a.fade_out},"
     f"loudnorm=I={a.lufs}:TP=-1.5:LRA=9,aresample=48000,apad,atrim=0:{dur:.3f}[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", a.music, "-filter_complex", f,
                "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-ac", "2", "-t", f"{dur:.3f}", "-movflags", "+faststart", a.out], check=True)
print("ok", a.out, round(dur, 2))
