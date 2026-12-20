"""Seerat-un-Nabi (SAW) series for Mushtari Neki (Fajr slot, since 2026-12-13, user's choice).

Look (from the reference the user sent, 2026-12-12): flat 2D layered-silhouette art (dark shapes
against soft gradient skies), slow camera drift, a small place/era label top-left ("MAKKAH · c. 570 CE"),
series/part label top-right, Roman Urdu subtitle with the English line under it, a deep documentary
Urdu narrator (Amjid) with a light echo, suspense/epic orchestral music under it, a few sound effects.

Usage:  python3 seerat_engine.py seerat/<id>-<slug>.json ../seerat/<id>-<slug>.mp4

Episode JSON (see SEERAT_AUTOMATION.md):
{
 "id": "S001", "part": "1", "handle": "@mushtarieneki", "voice": "amjid", "music": "suspense",
 "hook": ["Jab HAATHI ne", "KAABA ki taraf qadam na barhaya"],   # big text over the first scene; CAPS words turn yellow
 "place": "MAKKAH · c. 570 CE",                                  # default label; a scene may override with "place"
 "sources": ["Quran 105:1-5", "Sahih Bukhari 2434", "Seerat Ibn Hisham"],
 "scenes": [
   {"text": "<Urdu narration>", "roman": "<same in Roman Urdu>", "en": "<English subtitle>",
    "hl": ["haathi"], "img": "<English picture prompt>", "place": "SANA'A, YEMEN", "sfx": "<optional>"}
 ],
 "outro": {"text": "<Urdu>", "roman": "<Roman Urdu>", "en": "<English>"}
}
RULES: never depict Rasool Allah (SAW), any prophet, angel, the Prophet's family or the Sahaba in ANY
form (no figure, silhouette, back view, glow, hand). People may appear only as tiny anonymous crowds or
armies of ordinary/opposing people. Facts only from Quran, Sahih hadith and mainstream seerat books.
"""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cinema_engine as C
from kahani_engine import ensure_fonts, P, centered_words, chunks

AUTO = C.AUTO
W, H, FPS, GAP = 1080, 1920, 30, 0.35
YELLOW, WHITE, GOLD = (255, 205, 60), (255, 255, 255), (235, 190, 90)
STYLE = ("Flat 2D vector illustration in a layered silhouette style, like paper-cut parallax layers: dark near-black "
         "silhouette shapes against a soft smooth gradient sky (warm orange, dusty rose, deep violet or misty grey), "
         "atmospheric haze between layers, minimal clean shapes, subtle film grain, calm cinematic mood, ancient Arabia "
         "in the 6th century, vertical composition.")
GUARD = ("No text, no letters, no writing, no watermark. Any people are only tiny anonymous solid-black silhouettes far "
         "away with no faces. Never show any prophet, angel, winged being, holy figure, halo or glowing person.")
ECHO = "aecho=0.8:0.6:60|110:0.22|0.12"

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def fit(d, text, size, maxw, minsize=34):
    while size > minsize and d.textlength(text, font=P(size)) > maxw: size -= 2
    return P(size)

def pill(d, x, y, text, font, fg, right=False):
    tw = d.textlength(text, font=font)
    if right: x = x - tw - 36
    d.rounded_rectangle((x, y, x + tw + 36, y + 54), 14, fill=(0, 0, 0, 150))
    d.text((x + 18, y + 10), text, font=font, fill=fg)

def subtitles(lay, sc, t, speak):
    d = ImageDraw.Draw(lay, "RGBA")
    cs = chunks(sc["roman"], 5)
    lens = np.cumsum([len(c) + 2 for c in cs]); lens = lens / lens[-1] * max(speak, .1)
    k = min(int(np.searchsorted(lens, t, side="right")), len(cs) - 1)
    pop = min(1, (t - (lens[k - 1] if k else 0)) / .12)
    centered_words(d, 1490 + int(8 * (1 - pop)), cs[k], fit(d, cs[k], 56, 980), {h.lower() for h in sc.get("hl", [])})
    fe = P(32)
    for i, l in enumerate(wrap(d, sc.get("en", ""), fe, 940)[:3]):
        d.text(((W - d.textlength(l, font=fe)) / 2, 1590 + i * 44), l, font=fe, fill=(215, 215, 222))

def hook(lay, lines, a):
    d = ImageDraw.Draw(lay, "RGBA"); lh = 92
    f = min((fit(d, l, 70, 900) for l in lines), key=lambda x: x.size)
    y0 = 520
    d.rounded_rectangle((50, y0 - 30, W - 50, y0 + lh * len(lines) + 10), 28, fill=(0, 0, 0, int(150 * a)))
    for i, l in enumerate(lines): centered_words(d, y0 + i * lh, l, f, set())

def frame_base(src, p, k):
    iw, ih = src.size; z = 1.04 + .08 * p; cw, ch = iw / z, ih / z
    dx = (iw - cw) / 2 * (.7 if k % 2 else -.7) * (2 * p - 1)
    box = ((iw - cw) / 2 + dx, (ih - ch) / 2, (iw + cw) / 2 + dx, (ih + ch) / 2)
    return src.resize((W, H), Image.BILINEAR, box=box).convert("RGBA")

def shade():
    g = np.zeros((H, W, 4), np.uint8)
    ys = np.arange(H)[:, None]
    a = np.clip((ys - 1250) / 420, 0, 1) * 200 + np.clip((260 - ys) / 260, 0, 1) * 120
    g[..., 3] = a.astype(np.uint8)
    return Image.fromarray(g, "RGBA")

def render_scene(job):
    ep, k, kind, sc, img_path, d, speak, out = job
    n = int(round(d * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    src = Image.open(img_path).convert("RGB")
    s = max(W / src.width, H / src.height) * 1.0
    src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    sh = shade()
    static = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(static, "RGBA")
    if kind == "scene":
        pill(sd, 40, 60, sc.get("place", ep.get("place", "MAKKAH")).upper(), P(28), WHITE)
        pill(sd, W - 40, 60, f"SEERAT-UN-NABI (SAW) · PART {ep.get('part', '1')}", P(28), GOLD, right=True)
        fh = P(30); hd = ep.get("handle", "@mushtarieneki").upper()
        sd.text((W - 50 - sd.textlength(hd, font=fh), 1180), hd, font=fh, fill=(255, 255, 255, 120))
    for i in range(n):
        t = i / FPS; p = t / d
        if kind == "outro":
            img = frame_base(src, .5 + .2 * p, k).filter(ImageFilter.GaussianBlur(30))
            img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 175)))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            C.ctext(lay, 560, "سیرت النبی ﷺ", C.F(90), fill=C.GOLD)
            C.ctext(lay, 840, "مشتری نیکی", C.F(76), fill=WHITE)
            for j, (tx, f) in enumerate([(ep.get("handle", "@mushtarieneki"), P(44)), (sc.get("roman", ""), P(38)), (sc.get("en", ""), P(30))]):
                for m, l in enumerate(wrap(dd, tx, f, 940)[:2]):
                    dd.text(((W - dd.textlength(l, font=f)) / 2, 1060 + j * 90 + m * 46), l, font=f, fill=WHITE if j < 2 else (210, 210, 218))
            a = min(1, t / .6)
            if a < 1: arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            img.alpha_composite(lay)
        else:
            img = frame_base(src, p, k); img.alpha_composite(sh); img.alpha_composite(static)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if k == 0 and ep.get("hook"): hook(lay, ep["hook"], min(1, t / .3))
            subtitles(lay, sc, t, speak); img.alpha_composite(lay)
        fade = min(1, t / .25, (d - t) / .25) if k else min(1, (d - t) / .25)
        if kind == "outro": fade = min(1, t / .25, (d - t) / .6)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); return out

def main(epf, outf):
    ensure_fonts()
    ep = json.load(open(epf, encoding="utf-8")); eid = ep["id"]
    wd = os.path.join(AUTO, "cache", "seerat", eid); os.makedirs(wd, exist_ok=True)
    items = [("scene", s) for s in ep["scenes"]] + [("outro", ep["outro"])]
    vname = ep.get("voice", "amjid")
    for k, (_, s) in enumerate(items): C.voice(C.spoken(s), os.path.join(wd, f"v{k}.mp3"), vname, speed=1.0, stability=0.5, style=0.3)
    vfiles = C.fit_voices([os.path.join(wd, f"v{k}.mp3") for k in range(len(items))], 86.0, GAP, extra=1.0)
    speaks = [C.dur(f) for f in vfiles]
    durs = [x + GAP for x in speaks]; durs[0] += 0.4; durs[-1] += 1.0
    total = sum(durs); print(f"narration {total:.1f}s", flush=True)
    first = os.path.join(wd, "i0.png"); used_off = set()
    for k, s in enumerate(ep["scenes"]):
        f = os.path.join(wd, f"i{k}.png")
        refs = [first] if k and os.path.exists(first) else []
        keep = " Match the art style, colour palette and silhouette look of the reference image exactly." if refs else ""
        try: C.make_image(f"{s['img']}{keep} {STYLE} {GUARD}", f, refs, aspect="9:16")
        except SystemExit as e:  # user 2026-12-20: Gemini credit empty -> build from saved Seerat pictures
            if os.path.exists(f) or not str(e).startswith("image failed"): raise
            import library
            c = library.similar_candidates(s, "seerat", used_off, k=1, floor=0.1)
            if not c: raise SystemExit(f"{e} - Gemini is down and no saved Seerat picture fits scene {k}: set a reuse by hand")
            library.restore(c[0][0], f); used_off.add(os.path.basename(c[0][0])); print("  OFFLINE reuse (Gemini down), check frame", k, os.path.basename(c[0][0]), flush=True)
    last = os.path.join(wd, f"i{len(ep['scenes']) - 1}.png")
    jobs = [(ep, k, kind, s, os.path.join(wd, f"i{k}.png") if kind == "scene" else last, durs[k], speaks[k], os.path.join(wd, f"p{k}.mp4"))
            for k, (kind, s) in enumerate(items)]
    with Pool(min(4, os.cpu_count() or 2)) as pool: parts = pool.map(render_scene, jobs)
    lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(wd, "v.mp4")], check=True)
    ins, fl, starts, t0 = [], [], [], 0.0
    for k, d in enumerate(durs):
        ins += ["-i", vfiles[k]]
        lead = 0.4 if k == 0 else 0
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={int(lead*1000)}|{int(lead*1000)},apad,atrim=0:{d:.4f},asetpts=PTS-STARTPTS[a{k}]")
        starts.append(t0); t0 += d
    n = len(durs)
    fl.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,{ECHO},asplit=2[voice][key]")
    mix = ["[voice]"]; idx = n
    mf = C.music(ep.get("music", "suspense"), total)
    if mf:
        ins += ["-stream_loop", "-1", "-i", mf]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume=0.42,afade=t=in:d=1.2,"
                  f"afade=t=out:st={total - 2.5:.3f}:d=2.5[mus];[mus][key]sidechaincompress=threshold=0.05:ratio=3:attack=25:release=500[duck]")
        mix.append("[duck]"); idx += 1
    else: fl.append("[key]anullsink")
    for k, (kind, s) in enumerate(items):
        if not s.get("sfx"): continue
        f = C.sfx(s["sfx"], durs[k] + 1)
        if not f: continue
        ins += ["-i", f]; d = durs[k]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d:.3f},volume=0.45,afade=t=in:d=0.3,"
                  f"afade=t=out:st={max(0, d - 0.5):.3f}:d=0.5,adelay={int(starts[k] * 1000)}|{int(starts[k] * 1000)}[s{k}]")
        mix.append(f"[s{k}]"); idx += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]")
    aud = os.path.join(wd, "a.m4a")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "160k", aud], check=True)
    os.makedirs(os.path.dirname(os.path.abspath(outf)), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, "v.mp4"), "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    "-movflags", "+faststart", "-shortest", outf], check=True)
    L = C.dur(outf); ok = "LENGTH OK" if 70 <= L <= 88 else "LENGTH OUT OF RANGE (70-88): trim or add a line"
    print(f"OK {outf} {L:.1f}s  {ok}", flush=True)
    print("ElevenLabs calls:", ", ".join(f"{p}:{s}({c})" for p, s, c in C.CREDITS_LOG))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
