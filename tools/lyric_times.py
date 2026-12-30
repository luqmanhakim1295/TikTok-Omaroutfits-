"""Lyric line times of a song, locally (no ElevenLabs credits), for cutting
the soul-style videos on the lyric phrases (owner, 2026-12-30: "follow
rhythm lyric").

usage: python3 -I tools/lyric_times.py song.mp3 out.json [--from 0] [--to 60] [--model small]

Runs faster-whisper (pip install faster-whisper; the model downloads once to
~/.cache/omar/whisper) on the stretch and writes [{start, end, text, words}].
The words are rough (sung Malay), the line start/end times are what matter:
put a cut on the beat nearest each line start and end the video in a gap
between lines, never inside a word. Print also shows the lines.
"""
import argparse, json, subprocess
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("song"); ap.add_argument("out")
ap.add_argument("--from", dest="t0", type=float, default=0.0)
ap.add_argument("--to", dest="t1", type=float, default=60.0)
ap.add_argument("--model", default="small")
a = ap.parse_args()
pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.t0), "-t", str(a.t1 - a.t0), "-i", a.song,
                      "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
from faster_whisper import WhisperModel
import os
m = WhisperModel(a.model, device="cpu", compute_type="int8", download_root=os.path.expanduser("~/.cache/omar/whisper"))
segs, _ = m.transcribe(x, language="ms", word_timestamps=True, vad_filter=False, beam_size=5)
out = []
for s in segs:
    if "terima kasih" in s.text.lower() and "menonton" in s.text.lower():
        continue                      # whisper's usual hallucination on instrumentals
    out.append({"start": round(s.start + a.t0, 2), "end": round(s.end + a.t0, 2), "text": s.text.strip(),
                "words": [[round(w.start + a.t0, 2), round(w.end + a.t0, 2), w.word.strip()] for w in s.words]})
    print(f"{s.start + a.t0:6.2f}-{s.end + a.t0:6.2f} {s.text.strip()}")
json.dump(out, open(a.out, "w"), ensure_ascii=False, indent=1)
