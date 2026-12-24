#!/usr/bin/env python3
"""Afroz Merchant daily motivation video: the user's own cloned voice + his photo lip-synced.

Usage: python3 motivation_engine.py motivation/<id>.json ../motivation/<id>-<slug>.mp4 [--stills]

Episode JSON: {"id": "M001", "title": "...", "photo": "p3-versace-polo",
               "lines": [{"ur": "<Urdu script>", "ro": "<Roman Urdu subtitle>"}, ...]}
- Voice: ElevenLabs "Afroz voice" (user's own clone), eleven_v3, Urdu.
- Lip-sync: ElevenLabs flows/video, model creatify-aurora-2, 720p. The model glitches on long
  audio (random logos, changed clothes), so audio goes in chunks of <= 15 s; every chunk is
  checked frame by frame and regenerated (max 3 tries, then split smaller, then a still-photo
  fallback for that chunk so the run never fails).
- Output: 1080x1920 30 fps, Roman Urdu subtitles, small @afrozmerchant tag. No LIVE badge.
"""
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_ID = "X0Kc6dUd5Kws5uwEyOnL"  # VOICE LOCK 2026-12-17: Laksh on ALL channels
PHOTOS = os.path.join(HERE, "assets", "afroz_photos")
XI = "https://api.elevenlabs.io"
MAX_CHUNK = 15.0
FONTS = "/usr/share/fonts/truetype/google-fonts"

def key():
    return os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"

def api(path, body=None, raw=False, timeout=300):
    if body is not None and os.environ.get("FREE_MODE", "1") != "0":  # FREE MODE (user 2026-12-25): no ElevenLabs credits
        raise SystemExit("free mode: this engine needs ElevenLabs (lip-sync) - not run while FREE_MODE is on")
    req = urllib.request.Request(XI + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"xi-api-key": key(), "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            r = urllib.request.urlopen(req, timeout=timeout)
            return r.read() if raw else json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read()[:500].decode(errors="replace")
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(10 * (attempt + 1)); continue
            raise RuntimeError(f"ElevenLabs {path} HTTP {e.code}: {msg}")

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

# ---------- voice ----------
def tts(lines, wd):
    files = []
    for i, ln in enumerate(lines):
        f = os.path.join(wd, f"line{i:02d}.mp3")
        if not os.path.exists(f):
            body = {"text": ln["ur"], "model_id": "eleven_v3", "language_code": "ur",
                    "voice_settings": {"stability": 0.5, "similarity_boost": 0.85, "style": 0.3}}
            open(f, "wb").write(api(f"/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128", body, raw=True))
        files.append(f)
    return files

def build_voice(files, wd):
    t, spans, parts = 0.4, [], []
    for i, f in enumerate(files):
        d = dur(f); spans.append((t, t + d)); parts.append((f, t))
        t += d + (0.6 if i == 0 else 0.4)
    total = t + 0.5
    ins, flt = [], []
    for k, (f, st) in enumerate(parts):
        ins += ["-i", f]; flt.append(f"[{k}:a]aresample=44100,adelay={int(st*1000)}:all=1[a{k}]")
    flt.append("".join(f"[a{k}]" for k in range(len(parts))) +
               f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5[o]")
    out = os.path.join(wd, "voice.wav")
    ff(*ins, "-filter_complex", ";".join(flt), "-map", "[o]", "-ar", "44100", out)
    return out, spans, total

def cut_points(spans, total, max_len=MAX_CHUNK):
    """Cut in the middle of the pause between lines so each chunk <= max_len (a single long line stays whole)."""
    cuts, start = [0.0], 0.0
    for i in range(len(spans) - 1):
        mid = (spans[i][1] + spans[i + 1][0]) / 2
        nxt_end = spans[i + 1][1]
        if nxt_end - start > max_len and mid - start > 3:
            cuts.append(mid); start = mid
    cuts.append(total)
    return cuts

# ---------- lip-sync ----------
def _hist(fr):
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(h, h).flatten()

def is_clean(path, photo_hist):
    """Glitches = sudden logos/washed colours/changed clothes -> colour histogram jumps.
    Natural head/body motion and camera moves keep the histogram steady."""
    c = cv2.VideoCapture(path); d = []
    while True:
        ok, fr = c.read()
        if not ok: break
        d.append(cv2.compareHist(photo_hist, _hist(fr), cv2.HISTCMP_BHATTACHARYYA))
    if len(d) < 5: return False
    d = np.array(d); med = float(np.median(d))
    return int((d - med > 0.1).sum()) <= 2 and med < 0.45

def lipsync(img_b64, audio, out, photo_small):
    body = {"model_id": "creatify-aurora-2", "resolution": "720p",
            "image": {"type": "inline_base64", "content_base64": img_b64, "mime_type": "image/jpeg"},
            "audio": {"type": "inline_base64", "content_base64": base64.b64encode(open(audio, "rb").read()).decode(), "mime_type": "audio/mpeg"}}
    gid = api("/v1/flows/video", body)["id"]
    try:
        import library; library.record("/v1/flows/video", int(606 * max(1.0, float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio])))))
    except Exception as e: print("  ledger", e, flush=True)
    for _ in range(90):
        time.sleep(10)
        r = api(f"/v1/flows/video/{gid}")
        if r.get("status") == "completed":
            open(out, "wb").write(urllib.request.urlopen(r["content_url"], timeout=300).read())
            return is_clean(out, photo_small)
        if r.get("status") == "failed":
            print("  lipsync failed:", r, flush=True); return False
    return False

def still_clip(photo, seconds, out):
    n = max(1, int(seconds * 24))
    ff("-loop", "1", "-framerate", "24", "-i", photo, "-vf",
       f"scale=1440:2560,zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=24",
       "-t", f"{seconds:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", out)

def make_chunk(img_b64, photo, photo_small, voice, a, b, wd, tag, depth=0):
    """Returns list of clip paths covering [a, b)."""
    audio = os.path.join(wd, f"{tag}.mp3")
    ff("-ss", f"{a:.3f}", "-i", voice, "-t", f"{b-a:.3f}", "-c:a", "libmp3lame", "-b:a", "192k", audio)
    out = os.path.join(wd, f"{tag}.mp4")
    if os.path.exists(out) and is_clean(out, photo_small) and abs(dur(out) - (b - a)) < 0.3:
        return [out]  # already made in an earlier (interrupted) run
    for t in range(3):
        print(f"  chunk {tag} {a:.1f}-{b:.1f}s try {t+1}", flush=True)
        if lipsync(img_b64, audio, out, photo_small):
            return [out]
    if depth == 0 and b - a > 7:
        m = (a + b) / 2
        return (make_chunk(img_b64, photo, photo_small, voice, a, m, wd, tag + "a", 1) +
                make_chunk(img_b64, photo, photo_small, voice, m, b, wd, tag + "b", 1))
    print(f"  chunk {tag}: still-photo fallback", flush=True)
    still_clip(photo, b - a, out)
    return [out]

# ---------- subtitles ----------
def ts(x):
    return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

def subs(lines, spans, total, path):
    ev = []
    for (st, en), ln in zip(spans, lines):
        words = ln["ro"].split(); chunks = []
        while words:
            take = 5 if len(words) > 7 else len(words)
            chunks.append(" ".join(words[:take])); words = words[take:]
        tot = sum(len(c) for c in chunks); cur = st
        for c in chunks:
            d = (en - st) * len(c) / tot
            ev.append(f"Dialogue: 0,{ts(cur)},{ts(cur+d)},Sub,,0,0,0,,{{\\fad(80,60)}}{c}"); cur += d
    ev.append(f"Dialogue: 1,{ts(0)},{ts(total)},Tag,,0,0,0,,{{\\pos(1040,70)}}@afrozmerchant")
    open(path, "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Poppins,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,2,70,70,330,1
Style: Tag,Poppins,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,3,1,9,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")

# ---------- main ----------
def main():
    ep_path, out = sys.argv[1], sys.argv[2]
    ep = json.load(open(ep_path))
    wd = os.path.join("/tmp", "motiv_" + ep["id"]); os.makedirs(wd, exist_ok=True)
    photo = os.path.join(PHOTOS, ep["photo"] + ".jpg")
    img_b64 = base64.b64encode(open(photo, "rb").read()).decode()
    photo_small = _hist(cv2.imread(photo))

    voice, spans, total = build_voice(tts(ep["lines"], wd), wd)
    print(f"voice {total:.1f}s", flush=True)
    cuts = cut_points(spans, total)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(make_chunk, img_b64, photo, photo_small, voice, cuts[i], cuts[i + 1], wd, f"c{i}")
                for i in range(len(cuts) - 1)]
        clips = [c for f in futs for c in f.result()]
    ass = os.path.join(wd, "subs.ass"); subs(ep["lines"], spans, total, ass)
    ins = []
    for c in clips: ins += ["-i", c]
    n = len(clips)
    fdir = f":fontsdir={FONTS}" if os.path.isdir(FONTS) else ""
    flt = "".join(f"[{k}:v]scale=720:1280,setsar=1,fps=24[v{k}];" for k in range(n)) + \
          "".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0,scale=1080:1920:flags=lanczos,fps=30,ass={ass}{fdir},format=yuv420p[v]"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    ff(*ins, "-i", voice, "-filter_complex", flt, "-map", "[v]", "-map", f"{n}:a", "-t", f"{total:.2f}",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    print(f"done {out} {dur(out):.1f}s", flush=True)
    if "--stills" in sys.argv:
        for t in (2, total / 2, total - 3):
            ff("-ss", f"{t:.2f}", "-i", out, "-frames:v", "1", "-vf", "scale=360:-1", out.replace(".mp4", f"_still{int(t)}.jpg"))

if __name__ == "__main__":
    main()
