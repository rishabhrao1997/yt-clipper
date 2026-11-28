"""Score every second of the stream for 'Speed loses it' energy: loudness spikes over the local baseline
+ density of hype phrases + repeated shouted words. Writes candidates.txt with transcript context."""
import glob, json, re
import numpy as np

rel = np.load("rel.npy")            # loudness above rolling 5-min baseline (dB)
N = len(rel)

segs = []
for p in sorted(glob.glob("tx/chunk_*.json")):
    for s in json.load(open(p))["segments"]:
        if (s.get("no_speech_prob") or 0) > 0.6 and (s.get("avg_logprob") or 0) < -1:
            continue
        segs.append(s)
segs.sort(key=lambda s: s["start"])

HYPE = re.compile(r"\b(oh my (god|gosh|days|lord)|let'?s go+|no way|what the (hell|fuck|heck)|holy|bro+|yo+|a+h+|no+ no+|yes+|crazy|insane|wha+t|stop|run|go go|siu+|chat|ain'?t no way|i'?m dead|oh+|w+ha+t|bruh|nah+|god damn|shit|fuck)\b", re.I)

hype = np.zeros(N); rep = np.zeros(N); rate = np.zeros(N)
for s in segs:
    for w in s["words"]:
        t = int(w["s"])
        if 0 <= t < N:
            rate[t] += 1
    t = int(s["start"])
    if 0 <= t < N:
        hype[t] += len(HYPE.findall(s["text"]))
# repeated words within a 6s window (screaming the same thing)
allw = [(int(w["s"]), re.sub(r"[^a-z']", "", w["w"].lower())) for s in segs for w in s["words"]]
for i, (t, w) in enumerate(allw):
    if not w or len(w) < 2:
        continue
    cnt = sum(1 for t2, w2 in allw[max(0, i - 12): i + 12] if w2 == w and abs(t2 - t) <= 6)
    if cnt >= 3 and 0 <= t < N:
        rep[t] += 1


def win(x, k):
    return np.convolve(x, np.ones(k), mode="same")


def z(x):
    return (x - x.mean()) / (x.std() + 1e-9)


L = win(np.clip(rel, 0, None), 15) / 15
score = 1.0 * z(L) + 0.8 * z(win(hype, 20)) + 0.5 * z(win(rep, 20)) + 0.3 * z(win(rate, 20))
np.save("score.npy", score)

order = np.argsort(-score)
picked = []
for i in order:
    if all(abs(i - j) > 75 for j in picked):
        picked.append(i)
    if len(picked) >= 45:
        break


def hms(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{int(t%60):02d}"


with open("candidates.txt", "w") as f:
    for r, i in enumerate(picked, 1):
        f.write(f"\n##### #{r}  {hms(i)}  t={i}  score={score[i]:.2f}  loud={L[i]:.1f}\n")
        spark = " ".join(f"{rel[t]:.0f}" for t in range(max(0, i - 30), min(N, i + 30), 3))
        f.write(f"loud(-30..+30s, step3): {spark}\n")
        for s in segs:
            if i - 40 <= s["start"] <= i + 35:
                f.write(f"  {s['start']:8.1f} {s['text']}\n")
print("wrote", len(picked))
