#!/usr/bin/env python3
"""WhatsApp Status copies (user's request 2026-12-19: Neki and Viral videos sent in chat for his WhatsApp status).

WhatsApp Status takes up to 60 s per video, so a longer video is cut into equal parts of at most 59 s.
usage: python3 auto/tools/status_pack.py <video.mp4> <name> [date]
Writes status/<date>/<name>[-partN].mp4 (status/ is not in git) and prints the paths.
"""
import math, os, subprocess, sys, datetime

src, name = sys.argv[1], sys.argv[2]
date = sys.argv[3] if len(sys.argv) > 3 else datetime.datetime.utcnow().strftime("%Y-%m-%d")
outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "status", date)
outdir = os.path.normpath(outdir)
os.makedirs(outdir, exist_ok=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", src]).strip())
n = max(1, math.ceil(dur / 59.0))
part = dur / n
outs = []
for i in range(n):
    out = os.path.join(outdir, f"{name}.mp4" if n == 1 else f"{name}-part{i + 1}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{i * part:.2f}", "-t", f"{part:.2f}", "-i", src,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", out], check=True)
    outs.append(out)
print("\n".join(outs))
