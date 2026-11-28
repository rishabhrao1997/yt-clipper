"""Render vertical 9:16 clips (face top, gameplay bottom, burned word-highlight captions).
Usage: python render.py clips.json   (list of {rank, slug, start, end})"""
import glob, json, os, re, subprocess, sys

SRC = "../speed_gta6_stream.mp4"
OUTDIR = "../clips"
W, H = 1080, 1920
FACE_H = 668                      # face panel height
GAME_H = H - FACE_H               # 1252
# source regions (1280x720 stream layout)
FACE_CROP = "256:158:0:308"
GAME_CROP = "542:628:369:52"      # ~1080:1252 aspect, centre of gameplay, keeps in-game subs
CAP_Y = FACE_H + 70               # caption centre, just under the seam

words = []
for p in sorted(glob.glob("tx/chunk_*.json")):
    for s in json.load(open(p))["segments"]:
        for w in s["words"]:
            words.append(w)
words.sort(key=lambda w: w["s"])


def ts(t):
    t = max(t, 0)
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{int(t%60):02d}.{int(t*100%100):02d}"


def clean(w):
    return re.sub(r"\s+", " ", w).strip()


def build_ass(start, end, path):
    ws = [dict(w, w=clean(w["w"])) for w in words if w["s"] >= start - 0.05 and w["e"] <= end + 0.05 and clean(w["w"])]
    # group into chunks of <=3 words, break on pauses
    chunks, cur = [], []
    for w in ws:
        if cur and (len(cur) >= 3 or w["s"] - cur[-1]["e"] > 0.6 or len(" ".join(x["w"] for x in cur)) > 16):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    lines = []
    for ci, c in enumerate(chunks):
        c_end = c[-1]["e"] + 0.25
        if ci + 1 < len(chunks):
            c_end = min(c_end, chunks[ci + 1][0]["s"])
        for i, w in enumerate(c):
            a = w["s"]
            b = c[i + 1]["s"] if i + 1 < len(c) else c_end
            if b <= a:
                continue
            parts = []
            for j, x in enumerate(c):
                t = x["w"].upper().replace("{", "").replace("}", "")
                parts.append(r"{\c&H00E6FF&\fscx112\fscy112}" + t + r"{\c&HFFFFFF&\fscx100\fscy100}" if j == i else t)
            lines.append(f"Dialogue: 0,{ts(a-start)},{ts(b-start)},Cap,,0,0,0,,{' '.join(parts)}")
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,7,3,8,60,60,{CAP_Y - 45},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(path, "w").write(hdr + "\n".join(lines) + "\n")
    return len(lines)


def render(c):
    os.makedirs(OUTDIR, exist_ok=True)
    name = f"{c['rank']:02d}_{c['slug']}"
    ass = f"ass/{name}.ass"
    os.makedirs("ass", exist_ok=True)
    build_ass(c["start"], c["end"], ass)
    dur = c["end"] - c["start"]
    fc = (f"[0:v]crop={FACE_CROP},scale={W}:{FACE_H}:flags=lanczos,setsar=1[f];"
          f"[0:v]crop={GAME_CROP},scale={W}:{GAME_H}:flags=lanczos,setsar=1[g];"
          f"[f][g]vstack,fps=30,ass={ass}[v]")
    out = f"{OUTDIR}/{name}.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c['start']:.2f}", "-t", f"{dur:.2f}", "-i", SRC,
           "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("rendered", out, flush=True)


if __name__ == "__main__":
    clips = json.load(open(sys.argv[1]))
    only = set(sys.argv[2:])
    for c in clips:
        if not only or str(c["rank"]) in only:
            render(c)
