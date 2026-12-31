"""Study the owner's songs before picking one: what they sound like and what
they say (owner, 2026-12-31: "Lagu kena study betul2 ... jangan lagu raya g
letak kt tshirt").

usage: python3 -I tools/song_study.py <music dir> <out.json> [--lyrics-s 60]

For every mp3 it writes:
  tags    AudioSet labels (genre, instruments, mood) averaged over 10 s windows,
          from the AST audio classifier (MIT/ast-finetuned-audioset; needs
          torch + transformers, CPU is fine);
  windows the top labels of each 10 s window (the intro can differ from the hook);
  lyrics  faster-whisper "medium" over the first --lyrics-s seconds
          [start, end, text, no_speech_prob]. Lines with no_speech > 0.8 or
          stock phrases ("Thanks for watching", subtitle credits) are whisper
          hallucinations on instrumentals, not lyrics.
Raya / kenduri sound: accordion, folk / traditional, flute, violin, "Wedding
music", plus lyric words raya, syawal, lebaran, kampung, ketupat, maaf zahir.
Such songs go only on raya content (kurta, baju melayu, samping), never on
tees, jeans, joggers, jackets or Jam. Then listen to the stretch you pick.
"""
import argparse, json, os, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("dir"); ap.add_argument("out")
ap.add_argument("--lyrics-s", type=float, default=60)
a = ap.parse_args()


def pcm(path, secs=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-t", str(secs)] if secs else []) + \
          ["-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(np.float32) / 32768


import torch
from transformers import ASTFeatureExtractor, ASTForAudioClassification
from faster_whisper import WhisperModel

name = "MIT/ast-finetuned-audioset-10-10-0.4593"
fe = ASTFeatureExtractor.from_pretrained(name)
ast = ASTForAudioClassification.from_pretrained(name).eval()
lab = ast.config.id2label
wh = WhisperModel("medium", device="cpu", compute_type="int8",
                  download_root=os.path.expanduser("~/.cache/omar/whisper"))
RAYA = {"Accordion", "Folk music", "Traditional music", "Flute", "Wedding music", "Violin, fiddle"}
out = {}
for f in sorted(os.listdir(a.dir)):
    if not f.lower().endswith((".mp3", ".m4a", ".wav")):
        continue
    x = pcm(os.path.join(a.dir, f))
    W = []
    for s in range(0, max(1, len(x) - 16000 * 3), 16000 * 10):
        with torch.no_grad():
            W.append(torch.sigmoid(ast(**fe(x[s:s + 160000], sampling_rate=16000, return_tensors="pt")).logits)[0].numpy())
    W = np.array(W); mean = W.mean(0)
    tags = [(lab[i], round(float(mean[i]), 3)) for i in mean.argsort()[::-1][:15] if lab[i] != "Music"]
    wins = [[lab[i] for i in w.argsort()[::-1][:6] if lab[i] != "Music"][:5] for w in W]
    segs, info = wh.transcribe(pcm(os.path.join(a.dir, f), a.lyrics_s), beam_size=5,
                               vad_filter=False, condition_on_previous_text=False)
    lyr = [[round(s.start, 1), round(s.end, 1), s.text.strip(), round(s.no_speech_prob, 2)] for s in segs]
    raya = sum(v for k, v in tags if k in RAYA)
    out[f] = {"length_s": round(len(x) / 16000, 2), "tags": tags, "windows": wins,
              "lang": info.language, "lyrics": lyr, "raya_score": round(raya, 3)}
    print(f, out[f]["length_s"], "raya", round(raya, 3), tags[:6]); sys.stdout.flush()
json.dump(out, open(a.out, "w"), ensure_ascii=False, indent=1)
