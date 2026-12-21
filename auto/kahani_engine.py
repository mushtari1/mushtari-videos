"""Daily moral-story Short for Mushtari Neki (Fajr slot, since 2026-12-12).

Look (from the reference the user sent): warm 3D-cartoon stills (characters do NOT move, so no
Veo credits), one picture every ~4 s inside a rounded card, blurred copy of the picture behind,
a short hook title bar on top, Roman Urdu captions under the card a few words at a time with
key words in yellow, Khair Muhammad's emotional Urdu voice, soft sad/calm music + a few sound
effects, end card "Mushtari Neki / follow".

Usage:  python3 kahani_engine.py kahani/<id>-<slug>.json ../kahani/<id>-<slug>.mp4

Episode JSON (see KAHANI_AUTOMATION.md):
{
 "id": "K001", "handle": "@mushtarieneki", "voice": "khair", "music": "sad",
 "title": ["Ek ruki hui TRAIN ne", "dua poori kar di"],     # 1-2 lines, ALL-CAPS words turn yellow
 "characters": {"abba": "elderly man, white beard, white cap, brown kurta ..."},
 "scenes": [
   {"text": "<Urdu narration>", "roman": "<same line in Roman Urdu>", "hl": ["train", "dua"],
    "img": "<English picture prompt>", "chars": ["abba"], "sfx": "<optional sound prompt>"}
 ],
 "outro": {"text": "<Urdu>", "roman": "<Roman Urdu>"}
}
Optional keys: "music_volume" (default 0.38; ~0.2 for loud epic tracks), "sfx_volume" (default 0.4), "ref": "Sahih Bukhari 2363" (shown on the card), "brand"/"follow" (end-card text, default Mushtari Neki), "setting": "<who/where/era>"
(replaces the default Pakistani setting, e.g. for stories of earlier peoples).
Characters: a new description makes a reference sheet that is SAVED to the character library
(auto/assets/chars/kahani/, index.json) so it can be reused in later videos; write
"lib:<name>" instead of a description to reuse a saved character.
RULES (since 2026-12-12): stories from SAHIH BUKHARI only, following the saved hadith text;
never depict the Prophet (SAW), prophets, angels, the Prophet's family or companions.
"""
import json, math, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cinema_engine as C

AUTO = C.AUTO
W, H, FPS, GAP = 1080, 1920, 30, 0.35
CARD_X, CARD_Y, CARD_W, CARD_H = 40, 330, 1000, 1250
YELLOW, WHITE = (255, 205, 60), (255, 255, 255)
SETTING = "South Asian (Pakistani) setting and clothes"
STYLE = ("Stylized 3D animated feature-film still, Pixar-like CGI look, expressive characters with big warm eyes, "
         f"{SETTING}, warm cinematic golden lighting, rich detail, soft depth of field.")
STYLE_2D = ("Hand-painted 2D anime-style illustration, soft cel shading, painterly detailed backgrounds, expressive gentle faces, "
            f"{SETTING}, warm cinematic dawn or lamp light, emotional storybook mood, film still composition.")
# "look": "2d" in the episode JSON = the 2D painted style of the user's 2026-12-22 reference (Neki sabaq kahani).
# "same": <scene index> on a scene = reuse that scene's picture (no new image, saves Gemini credit).
LIB = os.path.join(AUTO, "assets", "chars", "kahani")

def library():
    f = os.path.join(LIB, "index.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}

def save_to_library(name, desc, img, eid, setting):
    """Keep every character sheet so it can be reused in other videos ("lib:<name>")."""
    os.makedirs(LIB, exist_ok=True); lib = library()
    for k, v in lib.items():
        if v["desc"] == desc: return k
    key = name if name not in lib else f"{name}_{eid.lower()}"
    Image.open(img).convert("RGB").save(os.path.join(LIB, f"{key}.jpg"), quality=92)
    lib[key] = {"desc": desc, "img": f"{key}.jpg", "first_story": eid, "setting": setting}
    json.dump(lib, open(os.path.join(LIB, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return key
GUARD = ("No text, no letters, no captions, no watermark, no logos. Do not show any prophet, angel, winged being, "
         "glowing-faced holy figure or halo.")
POP = ["/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf", "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf",
       "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def ensure_fonts():
    C.ensure_fonts()
    d = "/usr/share/fonts/truetype/poppins"; os.makedirs(d, exist_ok=True)
    for w in ("Bold", "ExtraBold"):
        f = f"{d}/Poppins-{w}.ttf"
        if not os.path.exists(f):
            try: C.urllib.request.urlretrieve(f"https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-{w}.ttf", f)
            except Exception as e: print("font download failed", e)

def P(size):
    for f in POP:
        if os.path.exists(f): return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
MASK = None

def words_line(d, x, y, words, font, hl):
    for w in words:
        key = re.sub(r"[^\w]", "", w).lower()
        col = YELLOW if (key in hl or (w.isupper() and len(key) > 1)) else WHITE
        d.text((x, y), w, font=font, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
        x += d.textlength(w + " ", font=font)

def centered_words(d, y, text, font, hl):
    ws = text.split(); tw = d.textlength(" ".join(ws), font=font)
    words_line(d, (W - tw) / 2, y, ws, font, hl)

def title_bar(lay, lines):
    d = ImageDraw.Draw(lay, "RGBA"); f = P(46); lh = 62
    d.rounded_rectangle((60, 150, W - 60, 150 + 40 + lh * len(lines)), 22, fill=(8, 8, 10, 225))
    for i, l in enumerate(lines): centered_words(d, 168 + i * lh, l, f, set())

def chunks(roman, n=4):
    ws = roman.split(); out = []
    for i in range(0, len(ws), n): out.append(" ".join(ws[i:i + n]))
    if len(out) > 1 and len(out[-1].split()) == 1:
        last = out.pop(); out[-1] += " " + last
    return out

def caption(lay, roman, hl, t, speak):
    cs = chunks(roman)
    if not cs: return
    lens = np.cumsum([len(c) + 2 for c in cs]); lens = lens / lens[-1] * speak
    k = int(np.searchsorted(lens, t, side="right")); k = min(k, len(cs) - 1)
    d = ImageDraw.Draw(lay, "RGBA"); f = P(58)
    pop = min(1, (t - (lens[k - 1] if k else 0)) / .12)
    centered_words(d, 1650 + int(10 * (1 - pop)), cs[k], f, hl)

def card_frame(img, p, k):
    """Slow push-in / drift inside the card (pictures stay still, the camera moves)."""
    iw, ih = img.size; z = 1 + .08 * p; cw, ch = iw / z, ih / z
    dx = (iw - cw) / 2 * (.6 if k % 2 else -.6) * (2 * p - 1)
    box = ((iw - cw) / 2 + dx, (ih - ch) / 2, (iw + cw) / 2 + dx, (ih + ch) / 2)
    return img.resize((CARD_W, CARD_H), Image.BILINEAR, box=box)

def render_scene(job):
    global MASK
    ep, k, kind, sc, img_path, d, speak, out = job
    MASK = MASK or rounded_mask(CARD_W, CARD_H, 34)
    n = int(round(d * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    if kind == "outro":
        bg = Image.new("RGBA", (W, H), (6, 6, 10, 255))
        if img_path:
            b = Image.open(img_path).convert("RGB"); s = max(W / b.width, H / b.height)
            b = b.resize((int(b.width * s), int(b.height * s))).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40)).convert("RGBA")
            b.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 200))); bg = b
        for i in range(n):
            t = i / FPS; img = bg.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            a = min(1, t / .6)
            br = ep.get("brand", "مشتری نیکی")
            if br.isascii():  # Latin brand name: the Urdu font has no Latin letters (F001 showed boxes)
                fb = P(96)
                while dd.textlength(br, font=fb) > W - 120 and fb.size > 50: fb = P(fb.size - 6)
                dd.text(((W - dd.textlength(br, font=fb)) / 2, 830), br, font=fb, fill=C.GOLD)
            else: C.ctext(lay, 760, br, C.F(110), fill=C.GOLD)
            f = P(44); hd = ep.get("handle", "@mushtarieneki"); dd.text(((W - dd.textlength(hd, font=f)) / 2, 1000), hd, font=f, fill=WHITE)
            f2 = P(38); tx = ep.get("follow", "Aise aur sabaq ke liye follow karein")
            dd.text(((W - dd.textlength(tx, font=f2)) / 2, 1080), tx, font=f2, fill=(230, 230, 235))
            if a < 1: arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
            img.alpha_composite(lay)
            fade = min(1, (d - t) / .5)
            if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
            ff.stdin.write(img.convert("RGB").tobytes())
        ff.stdin.close(); ff.wait(); return out
    src = Image.open(img_path).convert("RGB")
    s = max(CARD_W / src.width, CARD_H / src.height) * 1.02
    src = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    b = src.resize((int(src.width * H / src.height * 1.1), int(H * 1.1)))
    bx = (b.width - W) // 2; bg = b.crop((bx, 0, bx + W, H)).filter(ImageFilter.GaussianBlur(45)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 165)))
    static = Image.new("RGBA", (W, H), (0, 0, 0, 0)); title_bar(static, ep["title"])
    sd = ImageDraw.Draw(static, "RGBA"); fh = P(24); hd = ep.get("handle", "@mushtarieneki").upper()
    sd.text((CARD_X + CARD_W - 30 - sd.textlength(hd, font=fh), CARD_Y + 24), hd, font=fh, fill=(255, 255, 255, 170))
    if ep.get("ref"):
        fr = P(30); rt = ep["ref"].upper(); tw = sd.textlength(rt, font=fr)
        sd.rounded_rectangle((CARD_X + 24, CARD_Y + CARD_H - 74, CARD_X + 24 + tw + 36, CARD_Y + CARD_H - 24), 16, fill=(8, 8, 10, 200))
        sd.text((CARD_X + 42, CARD_Y + CARD_H - 68), rt, font=fr, fill=YELLOW)
    hl = {h.lower() for h in sc.get("hl", [])}
    for i in range(n):
        t = i / FPS; p = t / d; img = bg.copy()
        card = card_frame(src, p, k).convert("RGBA")
        sh = Image.new("RGBA", (CARD_W + 60, CARD_H + 60), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 40, CARD_W + 30, CARD_H + 40), 34, fill=(0, 0, 0, 160))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (CARD_X - 30, CARD_Y - 30))
        img.paste(card, (CARD_X, CARD_Y), MASK)
        img.alpha_composite(static)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(lay, sc["roman"], hl, t, speak); img.alpha_composite(lay)
        fade = min(1, t / .2, (d - t) / .2) if k else min(1, (d - t) / .2)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); return out

def main(epf, outf):
    ensure_fonts()
    ep = json.load(open(epf, encoding="utf-8")); eid = ep["id"]
    wd = os.path.join(AUTO, "cache", "kahani", eid); os.makedirs(wd, exist_ok=True)
    items = [("scene", s) for s in ep["scenes"]] + [("outro", ep["outro"])]
    vname = ep.get("voice", "amjid")
    for k, (_, s) in enumerate(items): C.voice(C.spoken(s), os.path.join(wd, f"v{k}.mp3"), vname, speed=1.05, stability=0.45, style=0.4)
    vfiles = C.fit_voices([os.path.join(wd, f"v{k}.mp3") for k in range(len(items))], ep.get("max_len", 87.5), GAP, extra=0.8)  # family movies: "max_len": 118
    speaks = [C.dur(f) for f in vfiles]
    durs = [x + GAP for x in speaks]; durs[-1] += 0.8
    total = sum(durs); print(f"narration {total:.1f}s", flush=True)
    global STYLE
    setting = ep.get("setting", SETTING)
    if ep.get("look") == "2d": STYLE = STYLE_2D
    STYLE = STYLE.replace(SETTING, setting)
    refs, lib = {}, library()
    for name, desc in ep.get("characters", {}).items():
        if desc.startswith("lib:"):
            key = desc[4:].strip()
            if key not in lib: sys.exit(f"character {key} not in library {LIB}")
            refs[name] = os.path.join(LIB, lib[key]["img"]); print(f"  character {name} <- library {key}", flush=True); continue
        f = os.path.join(wd, f"char_{C.slug(name)}.png")
        C.make_image(f"Character reference sheet: full body and clear face of {desc}. Plain neutral background, even light. {STYLE} {GUARD}", f, aspect="4:5")
        refs[name] = f; print(f"  character {name} saved to library as {save_to_library(name, desc, f, eid, setting)}", flush=True)
    for k, s in enumerate(ep["scenes"]):
        if s.get("same") is not None:
            continue
        r = [refs[c] for c in s.get("chars", []) if c in refs]
        keep = " Keep every character's face, age, beard, clothes and colours exactly as in the reference image(s)." if r else ""
        C.make_image(f"{s['img']}{keep} {STYLE} {GUARD}", os.path.join(wd, f"i{k}.png"), r, aspect="4:5")
    for k, s in enumerate(ep["scenes"]):
        if s.get("same") is not None:
            __import__("shutil").copyfile(os.path.join(wd, f"i{s['same']}.png"), os.path.join(wd, f"i{k}.png"))
    last_img = os.path.join(wd, f"i{len(ep['scenes']) - 1}.png")
    jobs = [(ep, k, kind, s, os.path.join(wd, f"i{k}.png") if kind == "scene" else last_img, durs[k], speaks[k], os.path.join(wd, f"p{k}.mp4"))
            for k, (kind, s) in enumerate(items)]
    with Pool(min(4, os.cpu_count() or 2)) as pool: parts = pool.map(render_scene, jobs)
    lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(wd, "v.mp4")], check=True)
    # audio: voice + music (ducked) + optional sound effects
    ins, fl, starts, t0 = [], [], [], 0.0
    for k, d in enumerate(durs):
        ins += ["-i", vfiles[k]]
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f},asetpts=PTS-STARTPTS[a{k}]")
        starts.append(t0); t0 += d
    n = len(durs); fl.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,asplit=2[voice][key]")
    mix = ["[voice]"]; idx = n
    mf = C.music(ep.get("music", "sad"), total)
    if mf:
        ins += ["-stream_loop", "-1", "-i", mf]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={ep.get('music_volume', 0.38)},afade=t=in:d=1.5,"
                  f"afade=t=out:st={total - 2.5:.3f}:d=2.5[mus];[mus][key]sidechaincompress=threshold=0.05:ratio=4:attack=25:release=450[duck]")
        mix.append("[duck]"); idx += 1
    else: fl.append("[key]anullsink")
    for k, (kind, s) in enumerate(items):
        if not s.get("sfx"): continue
        f = C.sfx(s["sfx"], durs[k] + 1)
        if not f: continue
        ins += ["-i", f]; d = durs[k]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d:.3f},volume={ep.get('sfx_volume', 0.4)},afade=t=in:d=0.3,"
                  f"afade=t=out:st={max(0, d - 0.5):.3f}:d=0.5,adelay={int(starts[k] * 1000)}|{int(starts[k] * 1000)}[s{k}]")
        mix.append(f"[s{k}]"); idx += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", "-c:a", "aac", "-b:a", "160k",
                    os.path.join(wd, "a.m4a")], check=True)
    os.makedirs(os.path.dirname(os.path.abspath(outf)), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, "v.mp4"), "-i", os.path.join(wd, "a.m4a"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-c:a", "copy", "-shortest",
                    "-movflags", "+faststart", outf], check=True)
    L = C.dur(outf)
    lo, hi = ep.get("min_len", 70), ep.get("max_len", 87.5) + 0.5
    print(f"OK {outf} {L:.1f}s  {'LENGTH OK' if lo <= L <= hi else f'LENGTH OUTSIDE {lo}-{hi:.0f} s: add/trim a line'}")
    if C.CREDITS_LOG: print("ElevenLabs calls:", ", ".join(f"{p}:{s}" + (f"({c})" if c else "") for p, s, c in C.CREDITS_LOG))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
