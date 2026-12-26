"""Mushtari Wafa shayari Short engine (Urdu poetry, Asad voice, 60-88 s).

Usage: python3 wafa_engine.py episode.json OUT.mp4  |  python3 wafa_engine.py --stills episode.json sheet.jpg

episode.json:
{
 "handle": "@mushtariewafa",
 "topic": "وفا",                      # shown on title card
 "music": "wafa_piano",               # optional; default and only good one: wafa_cello (old piano/sitar/strings retired 2026-12-21)
 "intro": "<Urdu narration for title card>",
 "ashaar": [ {"m1": "<misra 1>", "m2": "<misra 2>", "img": "<English mood-picture prompt matching the sher>",
              "fx": "rain|dust|light|stars|embers|none", "bg": "night|..."  (fallback drawing)} ... ],
 "outro": "<Urdu narration for last card>"
}
ALL poetry must be ORIGINAL (never copy known poets).
"""
import asyncio, json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E

# Soft background music under the sher (user's request 2026-12-11). Made once with ElevenLabs,
# then reused from auto/assets/music/. Episode may set "music": one of these keys; default wafa_cello.
WAFA_MUSIC = {
    "wafa_piano": "Very soft melancholic solo piano, slow and tender, gentle reverb, for reciting sad Urdu poetry, "
                  "no drums, instrumental, quiet and intimate.",
    "wafa_sitar": "Soft emotional sitar and gentle tanpura drone, slow romantic South Asian mood for Urdu ghazal "
                  "recitation, no tabla, instrumental, calm.",
    "wafa_strings": "Gentle warm string pad with a soft flute melody, nostalgic and romantic, slow, no drums, "
                    "instrumental, background for poetry.",
    # user 2026-12-21: "background music bilkul bekaar" -> the 3 tracks above sounded cheap/synthetic.
    # New default for EVERY Wafa video: real piano + solo cello (made once, 60 s, checked).
    "wafa_cello": "Intimate, emotional background music for reciting sad romantic Urdu ghazal poetry. Real acoustic grand "
                  "piano playing slow sparse minor-key arpeggios, joined softly by a warm expressive solo cello, natural "
                  "room sound, organic, no synths, no drums, no vocals, very calm and slow, steady gentle dynamics.",
}
OLD_CHEAP = {"wafa_piano", "wafa_sitar", "wafa_strings"}  # retired 2026-12-21 (user disliked them)

def wafa_music(ep, epf):
    import cinema_engine as C
    keys = list(WAFA_MUSIC)
    name = ep.get("music") or "nasheed"  # user 2026-12-26: Laksh + the AS007 nasheed background ("ye achha lagta hai")
    if name in OLD_CHEAP: name = "wafa_cello"
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "music"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{name}.mp3")
    if not os.path.exists(f):
        st, b = C.xi("POST", "/v1/music?output_format=mp3_44100_128", {"prompt": WAFA_MUSIC.get(name, name),
                     "music_length_ms": 45000, "force_instrumental": True})
        if st != 200: print("music failed", st, b[:200]); return None
        open(f, "wb").write(b); print("music generated", name)
    return f

W, H, FPS = E.W, E.H, E.FPS
GAP = 0.9
RATE = "-12%"
EL_VOICE = "X0Kc6dUd5Kws5uwEyOnL"  # VOICE LOCK 2026-12-17: Laksh (Perfume P002 voice) on ALL channels; cinema_engine.voice enforces it
ROSE = (255, 170, 190)

# Picture backgrounds (user's request 2026-12-17: "jaisi shayari ho waisi picture"). A sher may carry
# "img": an English prompt for a photoreal mood picture that matches the poetry, and "fx": rain | dust |
# light | stars | embers | none. Pictures are made once with Gemini (no ElevenLabs credits) and kept in
# auto/assets/wafa_bg/ for reuse. Without "img" the old drawn background ("bg") is used.
WAFA_LOOK = ("Photorealistic cinematic film still, vertical 9:16, moody emotional atmosphere, soft film grain, "
             "shallow depth of field, beautiful light, highly detailed. One single full-frame upright image, never a "
             "collage. No text, no letters, no calligraphy, no watermark, no logos. No clear human faces: people only "
             "from behind, in silhouette or far away.")
BG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "wafa_bg")
_BG = {}

def bg_file(sc):
    import hashlib
    return os.path.join(BG_DIR, hashlib.md5(sc["img"].encode()).hexdigest()[:12] + ".jpg")

def make_bgs(ep):
    import cinema_engine as C
    os.makedirs(BG_DIR, exist_ok=True)
    for a in ep["ashaar"]:
        if not a.get("img"): continue
        f = bg_file(a)
        if os.path.exists(f): continue
        tmp = f[:-4] + ".png"
        try: C.make_image(f"{a['img']} {WAFA_LOOK}", tmp, check=True)
        except SystemExit as e:  # user 2026-12-20: Gemini credit empty -> a saved library picture that fits
            if not str(e).startswith("image failed"): raise
            import library
            c = library.similar_candidates(a, "wafa", set(), k=1, floor=0.1)
            if not c: print("  OFFLINE: no saved picture fits, drawn background used"); a.pop("img"); continue
            library.restore(c[0][0], tmp); print("  OFFLINE reuse (Gemini down), check it:", os.path.basename(c[0][0]))
        Image.open(tmp).convert("RGB").save(f, quality=90); os.remove(tmp); print("  wafa bg", os.path.basename(f))

def photo_bg(sc, t, p):
    f = bg_file(sc)
    if f not in _BG:
        im = Image.open(f).convert("RGB"); iw, ih = im.size; s = max(W / iw, H / ih) * 1.12
        _BG[f] = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    b = _BG[f]; bw, bh = b.size; z = 1 + .10 * p  # slow push-in with a gentle drift
    cw, ch = bw / 1.12 / z, bh / 1.12 / z; cx = bw / 2 + (bw - cw) * .25 * (p - .5); cy = bh / 2
    img = b.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
    import cinema_engine as C
    fx = C.fx_layer(sc.get("fx", "dust"), t)
    if fx is not None: img.alpha_composite(fx)
    return img

def header(lay, ep):
    E.ctext(lay, 105, "مشتری وفا", E.F(72), fill=E.GOLD)
    d = ImageDraw.Draw(lay); d.line((380, 250, 700, 250), fill=E.GOLD + (180,), width=2)
    from PIL import ImageFont
    fe = ImageFont.truetype(E.DEJ, 34); t = ep.get("handle", "@mushtariewafa")
    d.text(((W - d.textlength(t, font=fe)) / 2, H - 150), t, font=fe, fill=(255, 255, 255, 190))

def fade_layer(lay, a):
    if a >= 1: return lay
    arr = np.array(lay); arr[..., 3] = (arr[..., 3] * max(0, a)).astype(np.uint8); return Image.fromarray(arr)

def frame(ep, kind, sc, t, dur):
    p = t / dur
    if kind == "sher" and sc.get("img"):
        img = photo_bg(sc, t, p)
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    else:
        img = E.background(sc.get("bg", "night") if kind == "sher" else "night", t, p)
        z = 1 + .05 * p; cw, ch = W / z, H / z
        img = img.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 135)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if kind == "title":
        E.put(img, E.glow(260, (255, 190, 200), 70), W / 2, 860)
        t1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        E.ctext(t1, 640, "آج کی شاعری", E.F(60), fill=(255, 235, 240))
        E.ctext(t1, 760, ep.get("topic", "وفا"), E.F(170), fill=E.GOLD)
        lay.alpha_composite(fade_layer(t1, t / .8))
    elif kind == "outro":
        t1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        E.ctext(t1, 680, "دل کو چھو جائے تو", E.F(70), fill=(255, 235, 240))
        E.ctext(t1, 840, "شیئر ضرور کریں", E.F(96), fill=E.GOLD)
        E.ctext(t1, 1070, "روز شام چھ بجے نئی شاعری", E.F(52), fill=ROSE)
        lay.alpha_composite(fade_layer(t1, t / .6))
    else:
        d = ImageDraw.Draw(lay)
        f = E.F(62)
        for sz in (62, 56, 50):
            f = E.F(sz); l1 = E.wrap(d, sc["m1"], f, W - 90); l2 = E.wrap(d, sc["m2"], f, W - 90)
            if len(l1) == 1 and len(l2) == 1: break
        n = len(l1) + len(l2); lh = 135; y0 = 900 - n * lh / 2
        d.rounded_rectangle((40, y0 - 90, W - 40, y0 + n * lh + 80), 40, fill=(0, 0, 0, 120))
        a1 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for i, l in enumerate(l1): E.ctext(a1, y0 + i * lh, l, f, fill=(255, 248, 240))
        for i, l in enumerate(l2): E.ctext(a2, y0 + (len(l1) + i) * lh + 30, l, f, fill=E.GOLD)
        lay.alpha_composite(fade_layer(a1, t / .5))
        lay.alpha_composite(fade_layer(a2, (t - sc["_split"]) / .5))
        d.line((W / 2 - 60, y0 - 50, W / 2 + 60, y0 - 50), fill=ROSE + (200,), width=3)
        if sc.get("_short") and t > sc.get("_d", 99) - .2:
            e = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            E.ctext(e, 1290, "دل کو چھو جائے تو شیئر کریں", E.F(50), fill=ROSE)
            E.ctext(e, 1390, "فالو کریں ۔ مشتری وفا", E.F(56), fill=E.GOLD)
            lay.alpha_composite(fade_layer(e, (t - sc["_d"] + .2) / .5))
    header(lay, ep); img.alpha_composite(lay)
    return img

def voice_v3(t, f):
    import cinema_engine as C
    s, b = C.xi("POST", f"/v1/text-to-speech/{C.LOCKED_VOICE}?output_format=mp3_44100_128", {"text": t, "model_id": "eleven_v3",
               "language_code": "ur", "voice_settings": {"stability": 0.5, "similarity_boost": 0.85, "style": 0.3}})
    if s == 200 and len(b) > 2000: open(f, "wb").write(b); return True
    print("  v3 voice failed", s, b[:150]); return False

async def tts_all(texts, wd, hi=None):
    """Afroz-page voice (eleven_v3, Urdu); fallback: Devanagari copy on multilingual_v2 (then edge-tts inside C.voice)."""
    import cinema_engine as C
    out = []
    for i, t in enumerate(texts):
        f = os.path.join(wd, f"l{i}.mp3")
        if (C.library.FREE_MODE and not C.library.PAID_VOICE) or not await asyncio.to_thread(voice_v3, t, f):  # FREE MODE: free voice reads the Urdu script
            await asyncio.to_thread(C.voice, (texts if (C.library.FREE_MODE and not C.library.PAID_VOICE) else (hi or texts))[i], f, EL_VOICE, speed=0.95, stability=0.5, style=0.3)  # thread: edge-tts fallback needs its own loop
        out.append((f, float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))))
    return out

# TALAFFUZ (user 2026-12-20: "dhoop ko dhaup, dariya ko ghalat parh raha hai, sher talaffuz mein bole").
# ElevenLabs reads Urdu script without zer/zabar/pesh and guesses vowels (دھوپ -> "dhaup"). Hindi script is an
# officially supported language and carries every vowel, so the VOICE reads a Devanagari copy of each misra
# (with nukta: क़ ख़ ग़ ज़ फ़) while the SCREEN still shows Urdu. The copy is made once with Gemini (no ElevenLabs
# credits) and saved in the episode JSON as m1_say / m2_say, so it can be checked or corrected by hand.
SAY_FIX = {"धौप": "धूप", "दर्या": "दरिया"}

def translit(lines):
    import urllib.request
    if os.environ.get("FREE_MODE", "1") != "0": return list(lines)  # FREE MODE: no Gemini; the free voice reads Urdu script
    prompt = ("Transliterate each Urdu line into Devanagari (Hindi script) EXACTLY as a native Urdu speaker pronounces it, for a "
              "text-to-speech voice. Rules: keep the same words (do not translate or change any word); use nukta for Urdu sounds "
              "(क़ ख़ ग़ ज़ फ़); long vowels correct (دھوپ=धूप, دریا=दरिया, باقی=बाक़ी, سخت=सख़्त, وقت=वक़्त); keep punctuation; "
              "'۔' becomes '।'. Return ONLY a JSON array of strings, same order.\n" + json.dumps(lines, ensure_ascii=False))
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for model in ("gemini-3.1-pro-preview", "gemini-2.5-flash"):
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY") or "proxy"})
            out = json.loads(json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"])
            if isinstance(out, list) and len(out) == len(lines) and all(isinstance(x, str) and x.strip() for x in out): return out
        except Exception as e: print("  translit", model, e)
    return None

def ensure_say(ep, epf):
    """Adds m1_say/m2_say (Devanagari) to every sher that lacks them and saves the JSON."""
    need = [a for a in ep["ashaar"] if not (a.get("m1_say") and a.get("m2_say"))]
    if not need: return
    hi = translit([x for a in need for x in (a["m1"], a["m2"])])
    if not hi: print("  translit failed: voice reads Urdu script"); return
    for i, a in enumerate(need): a["m1_say"], a["m2_say"] = hi[2 * i], hi[2 * i + 1]
    json.dump(ep, open(epf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# Voice = the Afroz Merchant page setting (user 2026-12-20: "wahi awaaz isme bhi lagao"): Laksh on eleven_v3 with
# language_code "ur", reading the Urdu text itself. User heard samples A/B/C and chose "C" (this one) on 2026-12-20. A few words get a pesh/zabar so v3 cannot guess the vowel wrong.
# If v3 fails, the Devanagari copy (m1_say/m2_say) is read by eleven_multilingual_v2 instead.
UR_FIX = {"دھوپ": "دُھوپ", "دریا": "دَریا", "دریاؤں": "دَریاؤں"}

def said_ur(a, k):
    import re
    t = a[k]
    for x, y in UR_FIX.items(): t = re.sub(rf"(?<![\u0600-\u06FF]){x}(?![\u0600-\u06FF])", y, t)
    return t

def said(a, k):
    t = a.get(k + "_say") or a[k]
    for x, y in SAY_FIX.items(): t = t.replace(x, y)
    return t

def items_of(ep):
    if ep.get("short", True):
        sh = ep["ashaar"][:2]; out = []  # 1 or 2 ashaar (user's rule: never more)
        for a in sh:
            s = dict(a); s["say"] = said_ur(s, "m1") + "۔ ۔ ۔ " + said_ur(s, "m2") + "۔"; s["say_hi"] = said(s, "m1") + "। । । " + said(s, "m2") + "।"; s["_short"] = True
            s["_tail"] = 3.0 if len(sh) == 1 else 1.5; out.append(("sher", s))
        return out
    it = [("title", {"say": ep["intro"]})]
    for s in ep["ashaar"]:
        s = dict(s); s["say"] = said_ur(s, "m1") + "۔ ۔ " + said_ur(s, "m2") + "۔"; s["say_hi"] = said(s, "m1") + "। । " + said(s, "m2") + "।"; it.append(("sher", s))
    it.append(("outro", {"say": ep["outro"]}))
    return it

def render_scene(args):
    ep, kind, sc, d, out = args
    dur = d + (sc.get("_tail", 3.0) if sc.get("_short") else GAP); n = int(round(dur * FPS)); sc["_split"] = d * .48; sc["_d"] = d
    tmp = out[:-4] + ".tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS; img = frame(ep, kind, sc, t, dur)
        fade = min(1, t / .3, (dur - t) / .3)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)
    return out

def main(epf, outf):
    from multiprocessing import Pool
    ep = json.load(open(epf, encoding="utf-8")); wd = tempfile.mkdtemp(); ensure_say(ep, epf); items = items_of(ep)
    make_bgs(ep)
    aud = asyncio.run(tts_all([s["say"] for _, s in items], wd, [s.get("say_hi") or s["say"] for _, s in items]))
    import cinema_engine as C  # keep the clip <= 20 s whatever the voice's pace (user's rule)
    _tails = [s.get("_tail", 3.0) if s.get("_short") else GAP for _, s in items]
    _fit = C.fit_voices([f for f, _ in aud], 19.6, extra=sum(_tails))
    aud = [(g, C.dur(g)) for g in _fit]
    jobs = [(ep, k, s, d, os.path.join(wd, f"s{i}.mp4")) for i, ((k, s), (f, d)) in enumerate(zip(items, aud))]
    with Pool(min(8, os.cpu_count() or 2)) as pool: outs = pool.map(render_scene, jobs)
    open(os.path.join(wd, "list.txt"), "w").write("".join(f"file '{o}'\n" for o in outs))
    ins, fl = [], []
    tails = [s.get("_tail", 3.0) if s.get("_short") else GAP for _, s in items]
    for i, (f, d) in enumerate(aud):
        tail = tails[i]; dd = round((d + tail) * FPS) / FPS; ins += ["-i", f]
        fl.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{dd:.4f},asetpts=PTS-STARTPTS[a{i}]")
    total = sum(round((d + t) * FPS) / FPS for (_, d), t in zip(aud, tails))
    mf = wafa_music(ep, epf)
    if mf:  # voice + soft looping music, ducked under the voice, fades in/out
        ins += ["-stream_loop", "-1", "-i", mf]; m = len(aud)
        fc = (";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(aud))) + f"concat=n={len(aud)}:v=0:a=1,aecho=0.8:0.5:35:0.06,asplit=2[vo][key];"  # much lighter echo (was 0.15 = washed out; 2026-12-21)
              f"[{m}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume=0.26,afade=t=in:d=1.2,"
              f"afade=t=out:st={max(0, total - 2):.3f}:d=2[mu];[mu][key]sidechaincompress=threshold=0.05:ratio=4:attack=30:release=500[duck];"
              f"[vo][duck]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]")
    else:
        fc = ";".join(fl) + ";" + "".join(f"[a{i}]" for i in range(len(aud))) + f"concat=n={len(aud)}:v=0:a=1,aecho=0.8:0.5:35:0.06,loudnorm=I=-14:TP=-1.5[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[a]", "-c:a", "aac", "-b:a", "160k", os.path.join(wd, "voice.m4a")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(wd, "list.txt"), "-c", "copy", os.path.join(wd, "v.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, "v.mp4"), "-i", os.path.join(wd, "voice.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-shortest", "-movflags", "+faststart", outf], check=True)
    print(f"OK {outf} {sum(d + t for (_, d), t in zip(aud, tails)):.1f}s")

if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        ep = json.load(open(sys.argv[2], encoding="utf-8")); ims = []; make_bgs(ep)
        for k, s in items_of(ep):
            s["_split"] = 1.0; ims.append(frame(ep, k, s, 3.0, 6.0).convert("RGB"))
        sh = Image.new("RGB", (len(ims) * 216, 384))
        for i, im in enumerate(ims): sh.paste(im.resize((216, 384)), (i * 216, 0))
        sh.save(sys.argv[3], quality=85)
    else:
        main(sys.argv[1], sys.argv[2])
