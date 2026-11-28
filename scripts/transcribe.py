"""Transcribe audio16k.wav in 20-min chunks with word timestamps. Resumable: skips chunks already on disk."""
import json, os, sys, time, wave
import numpy as np
import mlx_whisper

WAV = "audio16k.wav"
OUT = "tx"
CHUNK = 20 * 60
SR = 16000
MODEL = "mlx-community/whisper-large-v3-turbo"
os.makedirs(OUT, exist_ok=True)

with wave.open(WAV) as w:
    n = w.getnframes()
    total = n / SR
    print(f"duration {total:.0f}s", flush=True)
    for i, start in enumerate(range(0, int(total) + 1, CHUNK)):
        path = f"{OUT}/chunk_{i:03d}.json"
        if os.path.exists(path):
            continue
        w.setpos(start * SR)
        raw = w.readframes(CHUNK * SR)
        audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        if len(audio) < SR:
            break
        t0 = time.time()
        r = mlx_whisper.transcribe(
            audio, path_or_hf_repo=MODEL, language="en", word_timestamps=True,
            condition_on_previous_text=False, verbose=None,
        )
        segs = []
        for s in r["segments"]:
            segs.append({
                "start": s["start"] + start, "end": s["end"] + start, "text": s["text"].strip(),
                "no_speech_prob": s.get("no_speech_prob"), "avg_logprob": s.get("avg_logprob"),
                "words": [{"w": x["word"], "s": x["start"] + start, "e": x["end"] + start} for x in s.get("words", [])],
            })
        with open(path + ".tmp", "w") as f:
            json.dump({"offset": start, "segments": segs}, f)
        os.rename(path + ".tmp", path)
        print(f"chunk {i} @ {start}s done in {time.time()-t0:.0f}s, {len(segs)} segs", flush=True)
print("ALL_CHUNKS_DONE", flush=True)
