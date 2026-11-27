import json
from faster_whisper import WhisperModel
model = WhisperModel("/home/hatch/workspace/models/whisper-small", device="cpu", compute_type="int8")
segs, _ = model.transcribe("/home/hatch/workspace/qnx-hackathon/repo/docs/promo/verify/final-audio.wav", language="en", word_timestamps=True)
words = []
for s in segs:
    for w in (s.words or []):
        words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
print(" ".join(w["w"] for w in words))
json.dump(words, open("/home/hatch/workspace/qnx-hackathon/repo/docs/promo/verify/final-words.json", "w"), indent=1)
