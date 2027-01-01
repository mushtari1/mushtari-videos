# REAL (live-action look) motion film, art "real" in tools/motion_story.py (user 2026-12-31: "asli jaisi tasveerein,
# har scene mein asli harkat, peeche suspense music, 3 minute, wahi intro"). First used for Aakhri Call episode 1 (AC01v2).
#
#   cd auto && python3 tools/motion_story.py film/aakhri-call/ep1v2/AC01v2.json ../film/aakhri-call/AC01v2-aakhri-call-ep1.mp4
#   REAL_STAGE=voice|clips|render stops after that stage; MOTION_DRY=1 renders with the scene pictures (no paid clips).
#
# 1. voice: Laksh only (VOICE LOCK), ep voice_speed (never above 1.0: the voice is never sped up), every line trimmed
#    of its leading/trailing silence; scene length = LEAD + speech + TAIL.
# 2. clips: one ElevenLabs image-to-video clip per scene (veo-3.1-fast, 720p, 4/6/8 s chosen from the voice), the start
#    frame is the scene picture clips/<id>/Sxx.jpg, prompt = veo2d + camera + ep motion_style, negative = ep motion_negative.
#    4 at a time, state in cache/<id>/clips.json (a crash never pays twice), kept as clips/<id>/Sxx.mp4.
#    Spend guard: library.can_spend (EL_DAILY_BUDGET raised for an approved run) AND the job cap REAL_JOB_CAP.
# 3. render: each clip slowed at most ~1.25x (frame-blended to 30 fps), upscaled to 1080x1920, one grade + light film
#    grain + vignette for every shot; cuts on the voice gaps with short dissolves / hard cuts / dips to black (scene
#    "cut"); subtitles (roman, hl words yellow), name tags (scene "tag", first 2.5 s), outro card; suspense music through
#    the whole story, ducked under the voice, rising at the marked shots; scene SFX (saved / free only); the ep intro
#    (first N s of an older episode) joined in front; loudness -14 LUFS; <100 MB.
import base64, json, math, os, re, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import cinema_engine as C, library

W, H, FPS = 1080, 1920, 30
LEAD, TAIL = 0.15, 0.40          # silence before / after each line inside its shot
TH = "2"                          # ffmpeg -threads (shared machine)
JOB_CAP = int(os.environ.get("REAL_JOB_CAP", "130000"))  # ElevenLabs credits this job may spend on clips
DEJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DEJR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GRADE = ("eq=contrast=1.06:saturation=0.90:gamma=0.97,"
         "colorbalance=rs=-0.03:gs=0.0:bs=0.04:rm=0.01:bm=-0.01:rh=0.04:gh=0.01:bh=-0.03,"
         "unsharp=5:5:0.35:5:5:0.0")
GRAIN = "noise=c0s=4:c0f=t"

def log(*a): print(*a, flush=True)
def run(cmd): subprocess.run(cmd, check=True)
def q(t): return round(t * FPS) / FPS  # frame-exact time

# ------------------------------------------------------------------ 1. voice
def voice_stage(ep, wd):
    assert ep.get("voice_id", C.LOCKED_VOICE) == C.LOCKED_VOICE, "VOICE LOCK: Laksh only"
    sp = min(1.0, float(ep.get("voice_speed", 1.0)))  # never faster than normal
    items = ep["scenes"] + [ep["outro"]]
    for k, s in enumerate(items):
        say = C.spoken(s)
        if re.search(r"क़िस्त|किस्त|قسط|\bqist\b", say, re.I): raise SystemExit(f"line {k}: 'qist' in the voice - use 'episode'")
        C.voice(say, os.path.join(wd, f"v{k}.mp3"), ep.get("voice", "laksh"), speed=sp)
    sp_d = []
    for k in range(len(items)):
        v, t = os.path.join(wd, f"v{k}.mp3"), os.path.join(wd, f"t{k}.wav")
        if not os.path.exists(t) or os.path.getmtime(t) < os.path.getmtime(v):
            run(["ffmpeg", "-y", "-v", "error", "-i", v, "-af",
                 "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse,"
                 "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse", "-ar", "44100", "-ac", "2", t])
        sp_d.append(C.dur(t))
    return sp_d

def timeline(ep, speech):
    """Shot lengths (frame exact) from the trimmed speech; the outro holds 1.8 s after its line."""
    n = len(ep["scenes"]); D = [q(LEAD + speech[k] + TAIL) for k in range(n)]
    D.append(q(LEAD + speech[n] + 2.2))
    for k, s in enumerate(ep["scenes"]):
        if s.get("hold"): D[k] = q(D[k] + float(s["hold"]))  # a beat of silence after the line (suspense)
    return D

# ------------------------------------------------------------------ 2. clips
def clip_secs(d): return 4 if d <= 4.9 else 6 if d <= 7.3 else 8

def start_frame(src, out):
    im = Image.open(src).convert("RGB"); w, h = im.size; th = int(w * 16 / 9)
    if h > th: y0 = (h - th) // 2; im = im.crop((0, y0, w, y0 + th))
    im.resize((1080, 1920), Image.LANCZOS).save(out, quality=93)

def clips_stage(ep, wd, keep, D, sty, neg, redo=()):
    stf = os.path.join(wd, "clips.json"); st = json.load(open(stf)) if os.path.exists(stf) else {}
    save = lambda: json.dump(st, open(stf, "w"), indent=1)
    cap = int(os.environ.get("MAX_MOTION_S", ep.get("max_motion_s", 200)))
    want = []
    for k, s in enumerate(ep["scenes"]):
        if not s.get("motion"): continue
        sh = s.get("shot", f"S{k + 1:02d}"); sec = int(s.get("clip_s_force") or clip_secs(D[k]))
        e = st.setdefault(sh, {"sec": sec, "takes": []})
        if sh in redo: e["redo"] = True
        have = os.path.exists(os.path.join(keep, sh + ".mp4")) and not e.get("redo")
        if not have: want.append((k, sh, e.get("sec", sec) if not e.get("redo") else sec))
    total_s = sum(v["sec"] for v in st.values())
    if total_s > cap: raise SystemExit(f"motion seconds {total_s} over the cap {cap}")
    spent = lambda: sum(t.get("cost", 0) for v in st.values() for t in v["takes"])
    log(f"clips to make: {len(want)} ({sum(x[2] for x in want)} s), job spend so far {spent()}")
    queue, flying = list(want), {}
    while queue or flying:
        while queue and len(flying) < 4:
            k, sh, sec = queue.pop(0); s = ep["scenes"][k]; e = st[sh]
            # a pending (paid) generation from a crashed run is waited for, never paid again
            pend = [t for t in e["takes"] if t.get("status") == "pending"]
            if pend: flying[sh] = (k, pend[-1]); continue
            cost = 606 * sec
            if spent() + cost > JOB_CAP: log(f"JOB CAP {JOB_CAP}: {sh} not made"); continue
            if not library.can_spend(cost): log(f"daily budget guard: {sh} not made ({library.spent_today()} spent)"); continue
            jpg = os.path.join(wd, f"start_{sh}.jpg"); start_frame(os.path.join("clips", ep["id"], sh + ".jpg"), jpg)
            prompt = f"{s['veo2d']} Camera: {s.get('camera', 'slow push in')}.{sty}" + (" " + s["veo_extra"] if s.get("veo_extra") else "")
            body = {"model_id": "veo-3.1-fast-generate-001", "prompt": prompt, "negative_prompt": neg, "duration_secs": sec,
                    "aspect_ratio": "9:16", "resolution": "720p", "generate_audio": False,
                    "start_frame": {"type": "inline_base64", "content_base64": base64.b64encode(open(jpg, "rb").read()).decode(), "mime_type": "image/jpeg"}}
            code, b = C.xi("POST", "/v1/flows/video", body)
            if code != 200:
                log("clip submit failed", sh, code, b[:300])
                if b"quota" in b[:600].lower(): save(); raise SystemExit("ElevenLabs quota: " + b[:400].decode("utf-8", "replace"))
                continue
            t = {"id": json.loads(b)["id"], "status": "pending", "cost": cost, "sec": sec, "prompt": prompt, "at": time.strftime("%H:%M:%S")}
            e["sec"] = sec; e["takes"].append(t); e.pop("redo", None); save(); flying[sh] = (k, t)
            log(f"clip submitted {sh} {sec}s take {len(e['takes'])} (job spend {spent()})"); time.sleep(2)
        time.sleep(12)
        for sh, (k, t) in list(flying.items()):
            code, b = C.xi("GET", f"/v1/flows/video/{t['id']}")
            try: j = json.loads(b)
            except Exception: continue
            if j.get("status") == "completed":
                n = len(st[sh]["takes"]); dst = os.path.join(wd, f"{sh}_t{n}.mp4")
                urllib.request.urlretrieve(j["content_url"], dst); t["status"] = "done"; t["file"] = dst
                if not os.path.exists(os.path.join(keep, sh + ".mp4")):  # first good take goes straight in; a redo waits for review
                    os.replace(dst, os.path.join(keep, sh + ".mp4")); t["file"] = os.path.join(keep, sh + ".mp4")
                save(); flying.pop(sh); log("clip ok", sh, "take", n)
            elif j.get("status") == "failed":
                t["status"] = "failed"; save(); flying.pop(sh); log("clip FAILED", sh, str(j)[:200])
    log(f"clips stage done; job spend {spent()} credits")
    return st

# ------------------------------------------------------------------ 3. render
def seg(src, is_clip, d, out, move="in"):
    """One shot, graded, 1080x1920 30 fps, exactly d seconds."""
    if os.path.exists(out): return out
    if is_clip:
        cd = C.dur(src); f = min(1.25, max(1.0, d / max(0.1, cd - 0.05)))
        vf = (f"setpts={f:.4f}*PTS,framerate=fps={FPS},scale={W}:{H}:flags=lanczos,{GRADE},"
              f"tpad=stop_mode=clone:stop_duration={max(0.0, d - cd * f) + 1:.3f},trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p")
        cmd = ["ffmpeg", "-y", "-v", "error", "-threads", TH, "-i", src, "-vf", vf]
    else:
        n = int(round(d * FPS)); z = {"in": f"1+0.10*on/{n}", "out": f"1.10-0.10*on/{n}"}.get(move, f"1.03+0.03*on/{n}")
        vf = (f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
              f"{GRADE},trim=duration={d:.4f},setpts=PTS-STARTPTS,format=yuv420p")
        cmd = ["ffmpeg", "-y", "-v", "error", "-threads", TH, "-loop", "1", "-i", src, "-vf", vf]
    run(cmd + ["-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", TH, "-an", out])
    return out

def chunks(roman, maxc=30):
    """Subtitle pieces: split at sentence ends (. ? ! : …) first, then a long sentence into the fewest pieces of
    about <= maxc letters, balanced by length (no orphan words)."""
    out = []
    for sent in re.findall(r"[^.?!:…]+[.?!:…]*", roman):
        w = sent.split()
        if not w: continue
        parts = max(1, math.ceil(len(sent.strip()) / maxc)); target = len(sent.strip()) / parts; cur, acc = [], 0
        for x in w:
            if cur and parts > 1 and acc + len(x) / 2 > target and acc >= target * 0.6:
                out.append(" ".join(cur)); cur, acc = [], 0; parts -= 1
            cur.append(x); acc += len(x) + 1
        out.append(" ".join(cur))
    merged = []
    for c in out:  # a one-word piece joins its neighbour when the line stays short
        if merged and (len(c.split()) <= 1 or len(merged[-1].split()) <= 1) and len(merged[-1]) + len(c) <= 32: merged[-1] += " " + c
        else: merged.append(c)
    return merged

def sub_png(text, hl, path):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); size = 60
    while size > 38:
        f = ImageFont.truetype(DEJ, size)
        if d.textlength(text, font=f) <= 960: break
        size -= 2
    x = (W - d.textlength(text, font=f)) / 2; y = int(H * .705)
    for wd_ in text.split(" "):
        key = re.sub(r"[^a-z0-9]", "", wd_.lower())
        d.text((x, y), wd_, font=f, fill=(255, 214, 64) if key and key in hl else (255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
        x += d.textlength(wd_ + " ", font=f)
    return lay

def tag_layer(tag, a, slide):
    parts = [p.strip() for p in tag.split("·")]; big, small = parts[0], (parts[1] if len(parts) > 1 else "")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0 = 72 - int(40 * slide); y0 = int(H * .575)
    fb, fs = ImageFont.truetype(DEJ, 66), ImageFont.truetype(DEJ, 38)
    bw = max(d.textlength(big, font=fb), d.textlength(small, font=fs)) + 36
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 - 24, y0 - 20, x0 + bw, y0 + 150), 14, fill=(0, 0, 0, 105))
    lay.alpha_composite(sh)
    d.text((x0, y0), big, font=fb, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.rectangle((x0, y0 + 84, x0 + min(bw - 36, 260 + 40 * (1 - slide)), y0 + 90), fill=(255, 204, 0))
    d.text((x0, y0 + 102), small, font=fs, fill=(255, 226, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    if a < 1:
        import numpy as np
        arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype("uint8"); lay = Image.fromarray(arr)
    return lay

def outro_layer(ep):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); C.ensure_fonts()
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, 520, W, 1280), fill=(0, 0, 0, 120))
    lay.alpha_composite(sh.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(60)))
    C.ctext(lay, 640, ep.get("title", "آخری کال"), C.F(150), fill=(255, 255, 255), stroke=5)
    d = ImageDraw.Draw(lay); f = ImageFont.truetype(DEJ, 76); t = "EPISODE 2"
    d.text(((W - d.textlength(t, font=f)) / 2, 1000), t, font=f, fill=(255, 204, 0), stroke_width=4, stroke_fill=(0, 0, 0))
    f2 = ImageFont.truetype(DEJ, 54); t2 = "JALD"
    d.text(((W - d.textlength(t2, font=f2)) / 2, 1110), t2, font=f2, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.rectangle((W / 2 - 160, 1205, W / 2 + 160, 1210), fill=(200, 30, 40))
    return lay

def handle_layer(ep):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(DEJ, 28); t = ep.get("handle", "")
    d.text(((W - d.textlength(t, font=f)) / 2, H - 112), t, font=f, fill=(255, 255, 255, 120)); return lay

def overlay_track(ep, wd, starts, D, speech):
    """All text (subtitles, name tags, outro card, handle) as one PNG sequence with durations (ffconcat)."""
    od = os.path.join(wd, "ov"); os.makedirs(od, exist_ok=True)
    for f in os.listdir(od): os.remove(os.path.join(od, f))
    total = starts[-1] + D[-1]; events = []  # (t0, t1, kind, payload)
    items = ep["scenes"] + [ep["outro"]]
    for k, s in enumerate(items):
        t0 = starts[k] + LEAD; sp = speech[k]; ch = chunks(s.get("roman", "")); L = sum(len(c) for c in ch) or 1; acc = t0
        for i, c in enumerate(ch):
            t1 = acc + sp * len(c) / L; end = t1 if i < len(ch) - 1 else min(starts[k] + D[k] - 0.05, t1 + 0.35)
            if k < len(ep["scenes"]): events.append((q(acc), q(end), "sub", (c, s.get("hl", []))))
            acc = t1
        if s.get("tag"): events.append((q(starts[k] + 0.35), q(starts[k] + 0.35 + 2.6), "tag", s["tag"]))
    events.append((q(starts[-1] + 0.5), q(total), "outro", None))
    cuts = sorted({0.0, q(total)} | {e[0] for e in events} | {e[1] for e in events})
    # tag fades: extra cut points every frame during the 0.3 s fade in / out
    for e in events:
        if e[2] == "tag":
            for i in range(1, 10): cuts.append(q(e[0] + i / FPS)); cuts.append(q(e[1] - i / FPS))
        if e[2] == "outro":
            for i in range(1, 24): cuts.append(q(e[0] + i / FPS))
    cuts = sorted(set(c for c in cuts if 0 <= c <= total)); hand = handle_layer(ep); outro = outro_layer(ep)
    lst, cache = [], {}
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 0.5 / FPS: continue
        m = (a + b) / 2; key = []; lay = hand.copy()
        for t0, t1, kind, p in events:
            if not (t0 <= m < t1): continue
            if kind == "sub": lay.alpha_composite(sub_png(p[0], {h.lower() for h in p[1]}, None)); key.append(("s", p[0]))
            elif kind == "tag":
                fa = min(1, (m - t0) / 0.3, (t1 - m) / 0.3); sl = 1 - min(1, (m - t0) / 0.3)
                lay.alpha_composite(tag_layer(p, fa, sl)); key.append(("t", p, round(fa, 2), round(sl, 2)))
            elif kind == "outro":
                fa = min(1, (m - t0) / 0.8)
                if fa < 1:
                    import numpy as np
                    arr = np.array(outro); arr[..., 3] = (arr[..., 3] * fa).astype("uint8"); lay.alpha_composite(Image.fromarray(arr))
                else: lay.alpha_composite(outro)
                key.append(("o", round(fa, 2)))
        key = tuple(key)
        if key not in cache:
            p = os.path.join(od, f"o{len(cache):04d}.png"); lay.save(p); cache[key] = p
        lst.append((cache[key], b - a))
    f = os.path.join(wd, "ov.txt")
    with open(f, "w") as fh:
        fh.write("ffconcat version 1.0\n")
        for p, d in lst: fh.write(f"file '{os.path.abspath(p)}'\nduration {d:.5f}\n")
        fh.write(f"file '{os.path.abspath(lst[-1][0])}'\n")
    log(f"overlay: {len(cache)} pictures, {len(lst)} pieces")
    return f

def music_bed(ep, total, wd):
    """The saved suspense track made long enough with a soft crossfade loop (no click at the seam)."""
    src = os.path.join("assets", "music", ep.get("music", "suspense") + ".mp3"); md = C.dur(src); out = os.path.join(wd, "music_bed.wav")
    n = max(1, math.ceil(total / (md - 4)) + 1)
    ins = []; [ins.extend(["-i", src]) for _ in range(n)]
    fl = ";".join(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo[m{i}]" for i in range(n)); cur = "m0"
    for i in range(1, n): fl += f";[{cur}][m{i}]acrossfade=d=4:c1=tri:c2=tri[x{i}]"; cur = f"x{i}"
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fl + f";[{cur}]atrim=0:{total + 1:.3f}[o]", "-map", "[o]", out])
    return out

def synth(kind, L, wd):
    """Free cinematic sounds made with ffmpeg: a noise+tone riser of L s that ends on the beat, or a deep braam hit."""
    out = os.path.join(wd, f"syn_{kind}_{L}.wav")
    if os.path.exists(out): return out
    if kind == "riser":
        e = (f"0.55*sin(2*PI*(110*t+{900 / (2 * L):.3f}*t*t))*pow(t/{L},2.2)"
             f"+0.35*sin(2*PI*(55*t+{220 / (2 * L):.3f}*t*t))*pow(t/{L},1.6)")
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc='{e}':s=48000:d={L}",
             "-f", "lavfi", "-i", f"anoisesrc=color=pink:d={L}:a=0.5:r=48000", "-filter_complex",
             f"[1:a]highpass=f=400,lowpass=f=6000,volume='pow(t/{L},2.5)':eval=frame[n];[0:a][n]amix=inputs=2:normalize=0,"
             f"aecho=0.6:0.5:60|120:0.3|0.2,afade=t=out:st={L - 0.04}:d=0.04,aformat=channel_layouts=stereo", out])
    else:  # braam / hit
        e = "0.9*sin(2*PI*41*t)*exp(-t*0.9)+0.45*sin(2*PI*82*t)*exp(-t*1.6)+0.2*sin(2*PI*123.5*t)*exp(-t*2.5)"
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"aevalsrc='{e}':s=48000:d={L}",
             "-f", "lavfi", "-i", f"anoisesrc=color=brown:d=0.6:a=0.8:r=48000", "-filter_complex",
             "[1:a]lowpass=f=180,afade=t=out:st=0.05:d=0.5[n];[0:a][n]amix=inputs=2:normalize=0,afade=t=in:d=0.01,"
             f"aecho=0.7:0.6:90|180:0.35|0.25,afade=t=out:st={L - 0.8}:d=0.8,aformat=channel_layouts=stereo", out])
    return out

def audio_mix(ep, wd, starts, D, speech, total):
    items = ep["scenes"] + [ep["outro"]]; ins, fl, mix = [], [], []
    for k in range(len(items)):
        ins += ["-i", os.path.join(wd, f"t{k}.wav")]; ms = int((starts[k] + LEAD) * 1000)
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume=1.0,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[v{k}]")
    n = len(items)
    fl.append("".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,asplit=2[voice][key]")
    ins += ["-i", music_bed(ep, total, wd)]; mi = n
    # music swells at the marked shots (ep music_rise: list of shot names) and at the end
    rise = [k for k, s in enumerate(ep["scenes"]) if s.get("shot") in ep.get("music_rise", ["S20", "S23", "S33", "S34"])]
    expr = "1"
    for k in rise:
        a, b = starts[k], starts[k] + D[k]
        expr += f"+0.7*min(1,max(0,(t-{a:.2f})/0.6))*min(1,max(0,({b:.2f}-t)/0.8))"
    a = starts[-1]; expr += f"+0.9*min(1,max(0,(t-{a:.2f})/0.5))"
    mv = float(ep.get("music_volume", 0.2))
    fl.append(f"[{mi}:a]atrim=0:{total:.3f},volume='{mv}*({expr})':eval=frame,afade=t=in:d=1.2,afade=t=out:st={total - 2.0:.3f}:d=2.0[mus];"
              f"[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=500:makeup=1[duck]")
    mix = ["[voice]", "[duck]"]; idx = mi + 1
    os.environ["SFX_NO_XI"] = "1"  # saved / free sounds only (no credits)
    for k, s in enumerate(items):
        p = s.get("sfx_file") or (C.sfx(s["sfx"], D[k] + 1) if s.get("sfx") else None)
        if not p: continue
        if not os.path.isabs(p) and not os.path.exists(p): p = os.path.join("assets", "sfx", p)
        d = D[k] + (0.4 if k < len(items) - 1 else 0); vol = float(s.get("sfx_vol", ep.get("sfx_volume", 0.3))); ms = int(starts[k] * 1000)
        ins += ["-stream_loop", "-1", "-i", p]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{d:.3f},volume={vol},"
                  f"afade=t=in:d=0.3,afade=t=out:st={max(0, d - 0.7):.3f}:d=0.7,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[s{k}]")
        mix.append(f"[s{k}]"); idx += 1
    for j, (shot, f_, at, vol) in enumerate(ep.get("sfx_hits", [])):  # extra one-shot sounds: [shot, file, seconds into shot, volume]
        k = next(i for i, s in enumerate(ep["scenes"]) if s.get("shot") == shot) if shot != "OUTRO" else len(items) - 1
        if f_.startswith("synth:"):  # synth:riser:2.5 ends AT the given time; synth:hit:4 starts at it
            _, kind, L = f_.split(":"); p = synth(kind, float(L), wd); at = at - float(L) if kind == "riser" else at
        else: p = f_ if os.path.exists(f_) else os.path.join("assets", "sfx", f_)
        ms = max(0, int((starts[k] + at) * 1000))
        ins += ["-i", p]; fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms},apad,atrim=0:{total:.3f}[h{j}]")
        mix.append(f"[h{j}]"); idx += 1
    rt = float(ep.get("room_tone", 0.0))  # a quiet air/room bed under the whole story, so no cut is dead silent
    if rt:
        ins += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anoisesrc=color=brown:a=1:r=48000"]
        fl.append(f"[{idx}:a]lowpass=f=420,highpass=f=40,volume={rt},aformat=channel_layouts=stereo,afade=t=in:d=1,afade=t=out:st={total - 1.5:.3f}:d=1.5[rt]")
        mix.append("[rt]"); idx += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0,alimiter=limit=0.89:level=false[a]")
    out = os.path.join(wd, "story_audio.wav")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-ar", "48000", out])
    return out

def render_stage(ep, wd, keep, D, speech, out, dry=False):
    items = ep["scenes"] + [ep["outro"]]; n = len(ep["scenes"])
    # transitions after each shot: ("dissolve", s) / ("cut",) / ("black", s); scene "cut" overrides
    trans = []
    for k in range(n):
        c = ep["scenes"][k].get("cut", "dissolve")
        trans.append({"dissolve": ("fade", 0.30), "cut": ("fade", 1 / FPS), "black": ("fadeblack", 0.70)}[c])
    starts = [0.0]
    for k in range(n): starts.append(q(starts[-1] + D[k]))
    total = q(starts[-1] + D[-1])
    sd = os.path.join(wd, "seg"); os.makedirs(sd, exist_ok=True)
    segs = []
    for k, s in enumerate(items):
        ov = trans[k][1] if k < n else 0
        sh = s.get("shot", "OUTRO"); clip = os.path.join(keep, sh + ".mp4")
        if k < n and os.path.exists(clip) and not dry: src, isc = clip, True
        else:
            src = os.path.join("clips", ep["id"], (sh if k < n else ep["scenes"][ep["outro"].get("img_from_scene", n - 1)]["shot"]) + ".jpg"); isc = False
        tagk = f"{sh}_{'c' if isc else 'i'}_{q(D[k] + ov):.3f}_{int(os.path.getmtime(src))}.mp4"
        segs.append(seg(src, isc, q(D[k] + ov), os.path.join(sd, tagk), "in" if k < n else "out"))
        log("shot", sh, "clip" if isc else "still", f"{D[k]:.2f}s")
    for f in os.listdir(sd):
        if os.path.join(sd, f) not in segs: os.remove(os.path.join(sd, f))
    ovf = overlay_track(ep, wd, starts, D, speech)
    aud = audio_mix(ep, wd, starts, D, speech, total)
    # intro + story audio, loudness -14 LUFS (two pass)
    intro = ep.get("intro", {}); isec = float(intro.get("seconds", 0)); ifile = intro.get("path")
    full = os.path.join(wd, "full_audio.wav")
    if ifile and isec:
        run(["ffmpeg", "-y", "-v", "error", "-t", f"{isec}", "-i", ifile, "-i", aud, "-filter_complex",
             f"[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{isec},apad,atrim=0:{isec}[i];[1:a]aformat=channel_layouts=stereo[s];[i][s]concat=n=2:v=0:a=1[a]",
             "-map", "[a]", full])
    else: os.replace(aud, full)
    comp = os.path.join(wd, "full_audio_c.wav")  # gentle glue compression so -14 LUFS is reached under the -1.5 dB peak limit
    run(["ffmpeg", "-y", "-v", "error", "-i", full, "-af", "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=250:makeup=2,"
         "alimiter=limit=0.8:level=false", comp]); os.replace(comp, full)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", full, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    norm = os.path.join(wd, "full_audio_norm.m4a")
    run(["ffmpeg", "-y", "-v", "error", "-i", full, "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", norm])
    # video: xfade chain + grain/vignette + text overlay, intro in front
    ins, fl = [], []
    for p in segs: ins += ["-i", p]
    for i in range(len(segs)): fl.append(f"[{i}:v]settb=AVTB,fps={FPS},format=yuv420p[g{i}]")
    cur, acc = "g0", q(D[0] + trans[0][1])
    for i in range(1, len(segs)):
        kind, o = trans[i - 1]; off = q(acc - o)
        fl.append(f"[{cur}][g{i}]xfade=transition={kind}:duration={o:.4f}:offset={off:.4f}[x{i}]"); cur = f"x{i}"
        acc = q(off + D[i] + (trans[i][1] if i < n else 0))
    oi = len(segs); ins += ["-f", "concat", "-safe", "0", "-i", ovf]
    lb = int(ep.get("letterbox_px", 0))  # thin cinema bars top and bottom (the text stays inside the picture)
    lbf = f",drawbox=x=0:y=0:w=iw:h={lb}:color=black:t=fill,drawbox=x=0:y=ih-{lb}:w=iw:h={lb}:color=black:t=fill" if lb else ""
    fl.append(f"[{cur}]{GRAIN},vignette=angle=PI/5.5{lbf},trim=duration={total:.4f},setpts=PTS-STARTPTS[base];"
              f"[{oi}:v]fps={FPS},format=rgba[ov];[base][ov]overlay=0:0:eof_action=repeat:format=auto,format=yuv420p[story]")
    vmap = "[story]"
    if ifile and isec:
        ii = oi + 1; ins += ["-t", f"{isec}", "-i", ifile]
        fl.append(f"[{ii}:v]fps={FPS},scale={W}:{H},setsar=1,trim=duration={isec},setpts=PTS-STARTPTS,format=yuv420p[intro];"
                  f"[story]setsar=1[st];[intro][st]concat=n=2:v=1:a=0[v]"); vmap = "[v]"
    tmp = out + ".part.mp4"
    br = os.environ.get("REAL_VBR", "3900k")
    run(["ffmpeg", "-y", "-v", "error", "-stats_period", "30", *ins, "-i", norm, "-filter_complex", ";".join(fl),
         "-map", vmap, "-map", f"{ins.count('-i')}:a", "-c:v", "libx264", "-preset", "medium", "-b:v", br, "-maxrate", "5500k",
         "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-threads", TH, "-filter_complex_threads", TH, "-c:a", "copy",
         "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, out)
    log(f"RENDER OK {out} {C.dur(out):.1f}s {os.path.getsize(out) / 1e6:.1f} MB (story {total:.1f}s)")
    return starts, total

def main(js, out, sty, neg):
    ep = json.load(open(js, encoding="utf-8")); eid = ep["id"]
    wd = os.path.join("cache", eid); keep = os.path.join("clips", eid); os.makedirs(wd, exist_ok=True); os.makedirs(keep, exist_ok=True)
    stage = os.environ.get("REAL_STAGE", "all"); dry = os.environ.get("MOTION_DRY") == "1"
    speech = voice_stage(ep, wd); D = timeline(ep, speech)
    log(f"voice: {len(speech)} lines, speech {sum(speech):.1f}s, story {sum(D):.1f}s + intro {ep.get('intro', {}).get('seconds', 0)}s")
    for k, s in enumerate(ep["scenes"]): log(f"  {s.get('shot')} speech {speech[k]:.2f}s shot {D[k]:.2f}s clip {clip_secs(D[k])}s")
    if stage == "voice": return
    if not dry and stage != "render":  # REAL_STAGE=render: only the clips already made, no new paid clips
        redo = [x for x in os.environ.get("REAL_REDO", "").split(",") if x]
        clips_stage(ep, wd, keep, D, sty, neg, redo)
        if stage == "clips": return
    render_stage(ep, wd, keep, D, speech, out, dry)
