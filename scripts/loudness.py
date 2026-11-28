"""Per-second loudness (RMS dB) plus vocal-band energy, saved to loud.npy. Prints top sustained peaks."""
import wave
import numpy as np

SR = 16000
with wave.open("audio16k.wav") as w:
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
n = len(a) // SR
a = a[: n * SR].reshape(n, SR)
rms = 20 * np.log10(np.sqrt((a ** 2).mean(1)) + 1e-9)
# 95th-percentile of 50ms frames within each second: catches short screams
f = a.reshape(n, 20, 800)
peak = 20 * np.log10(np.sqrt((f ** 2).mean(2)) + 1e-9)
p95 = np.percentile(peak, 95, axis=1)
np.save("loud.npy", np.stack([rms, p95]))

# z-score against a rolling 5-minute baseline so loud game sections don't dominate
k = 300
pad = np.pad(rms, (k // 2, k // 2), mode="edge")
base = np.array([np.median(pad[i:i + k]) for i in range(n)])
rel = p95 - base
sm = np.convolve(rel, np.ones(5) / 5, mode="same")
np.save("rel.npy", sm)
order = np.argsort(-sm)
picked = []
for i in order:
    if all(abs(i - j) > 60 for j in picked):
        picked.append(i)
    if len(picked) >= 60:
        break
for i in picked:
    print(f"{i//3600}:{i%3600//60:02d}:{i%60:02d}  t={i}  rel={sm[i]:.1f}  rms={rms[i]:.1f}")
