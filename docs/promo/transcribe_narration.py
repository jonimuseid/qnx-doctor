import json, os
from faster_whisper import WhisperModel
BASE = os.path.dirname(os.path.abspath(__file__))
model = WhisperModel(os.path.expanduser("~/workspace/models/whisper-small"), device="cpu", compute_type="int8")
out = {}
for f in sorted(os.listdir(BASE)):
    if not f.startswith("seg-") or not f.endswith(".mp3"):
        continue
    segs, _ = model.transcribe(os.path.join(BASE, f), language="en", word_timestamps=True)
    words = []
    for s in segs:
        for w in (s.words or []):
            words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    out[f] = words
    print(f, " ".join(w["w"] for w in words))
with open(os.path.join(BASE, "narration-words.json"), "w") as fh:
    json.dump(out, fh, indent=1)
