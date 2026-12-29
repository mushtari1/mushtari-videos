"""App promo video (user 2026-12-29: "promo video jis mein saare apps hon... lage ke bhai video hai").
Real screen recordings of each app inside a phone frame, app name + tagline on top, Laksh voice (talaffuz checked), music.
Usage: cd auto && python3 tools/app_promo.py ../promo/APP7-mushtari-apps.json ../promo/APP7-mushtari-apps.mp4"""
import json, os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AUTO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, AUTO)
import talaffuz_run
REPO = os.path.dirname(AUTO); CL = os.path.join(REPO, "clips", "app_promo"); FD = os.path.join(AUTO, "assets", "fonts")
W, H, FPS, PW, PH, PX, PY, XF = 1080, 1920, 30, 600, 1222, 240, 440, 0.3
GOLD, WHITE = (232, 190, 92), (245, 245, 245)
F = lambda n, s: ImageFont.truetype(os.path.join(FD, n), s)

def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def background():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=(int(8 + 16 * k), int(8 + 11 * k), int(8 + 4 * k)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([-200, -500, W + 200, 700], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(160)); im = Image.composite(Image.new("RGB", (W, H), (120, 90, 30)), im, glow)
    d = ImageDraw.Draw(im)
    for x in range(-H, W, 90): d.line([(x, H), (x + H, 0)], fill=(30, 24, 14), width=2)
    return im

def fit(d, text, font, size, maxw):
    while size > 30 and d.textlength(text, font=F(font, size)) > maxw: size -= 2
    return F(font, size)

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    im = im.convert("RGBA"); im.putalpha(m); return im

def header(im, i, n, s):
    d = ImageDraw.Draw(im)
    f = F("NotoSans-ExtraBold.ttf", 34); t = "MUSHTARI  APPLICATIONS"; d.text(((W - d.textlength(t, font=f)) / 2, 52), t, font=f, fill=GOLD)
    d.line([(120, 110), (W - 120, 110)], fill=(110, 86, 36), width=2)
    ic = rounded(Image.open(os.path.join(CL, f"icon-{s['icon']}.png")).convert("RGB").resize((170, 170), Image.LANCZOS), 38)
    d.rounded_rectangle([56, 146, 56 + 182, 146 + 182], 44, outline=GOLD, width=4); im.paste(ic, (62, 152), ic)
    d.rounded_rectangle([268, 146, 268 + 120, 146 + 50], 25, fill=GOLD); f = F("NotoSans-Black.ttf", 30)
    t = f"{i} / {n}"; d.text((268 + (120 - d.textlength(t, font=f)) / 2, 150), t, font=f, fill=(20, 14, 4))
    d.rounded_rectangle([404, 146, 404 + 150, 146 + 50], 25, fill=(37, 211, 102)); t = "FREE"
    d.text((404 + (150 - d.textlength(t, font=f)) / 2, 150), t, font=f, fill=(4, 40, 16))
    f = fit(d, s["name"], "NotoSans-Black.ttf", 78, W - 268 - 40); d.text((268, 200), s["name"], font=f, fill=GOLD)
    f = fit(d, s["tag"], "NotoSans-SemiBold.ttf", 38, W - 268 - 40); d.text((268, 300), s["tag"], font=f, fill=WHITE)

def footer(im):
    d = ImageDraw.Draw(im); y = 1730; t = "Download FREE:  mushtaritrader.com"; f = F("NotoSans-ExtraBold.ttf", 44)
    w = d.textlength(t, font=f) + 80; d.rounded_rectangle([(W - w) / 2, y, (W + w) / 2, y + 84], 42, fill=(16, 12, 6), outline=GOLD, width=4)
    d.text(((W - w) / 2 + 40, y + 12), t, font=f, fill=GOLD)

def phone_layers(wd):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([PX - 14, PY - 6, PX + PW + 14, PY + PH + 22], 60, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle([PX - 12, PY - 12, PX + PW + 12, PY + PH + 12], 56, outline=(20, 20, 20), width=14)
    d.rounded_rectangle([PX - 14, PY - 14, PX + PW + 14, PY + PH + 14], 58, outline=GOLD, width=4)
    m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, PW - 1, PH - 1], 44, fill=255)
    sh.save(f"{wd}/shadow.png"); fr.save(f"{wd}/frame.png"); m.save(f"{wd}/mask.png")

def header_layer(i, n, s, wd):
    """Header + footer on dark see-through bands; the middle stays clear for the blurred live background."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, 470): d.line([(0, y), (W, y)], fill=(6, 5, 3, int(245 * min(1, (470 - y) / 140))))
    for y in range(1660, H): d.line([(0, y), (W, y)], fill=(6, 5, 3, int(235 * min(1, (y - 1660) / 90))))
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-300, 200, W + 300, H + 200], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(220)); dark = Image.new("RGBA", (W, H), (0, 0, 0, 150)); dark.putalpha(vg.point(lambda v: int((255 - v) * .6)))
    im = Image.alpha_composite(dark, im); header(im, i, n, s); footer(im)
    im.alpha_composite(Image.open(f"{wd}/shadow.png")); im.save(f"{wd}/hd{i}.png")

def glare(wd):
    g = Image.new("RGBA", (PW, PH), (255, 255, 255, 0)); d = ImageDraw.Draw(g)
    for k in range(-90, 91, 3): d.line([(PW // 2 + k - 700, PH + 200), (PW // 2 + k + 700, -200)], fill=(255, 255, 255, int(70 * (1 - abs(k) / 90))), width=4)
    g.save(f"{wd}/glare.png")

def app_section(s, i, n, d, wd, out):
    header_layer(i, n, s, wd); glare(wd)
    clip = os.path.join(CL, s["clip"] + ".mp4")
    y = f"if(lt(t,0.45),{PY}+(0.45-t)/0.45*{H - PY},{PY})"
    gx = f"-{PW}*2+(t-0.5)*{PW}*3"  # glass shine sweeps across once
    z = f"1+0.03*t/{d:.3f}"          # slow camera push-in
    fc = (f"[1:v]setpts=PTS-STARTPTS,fps={FPS},split[c0][b0];"
          f"[b0]scale=1080:2200,crop=1080:1920,boxblur=28:2,eq=brightness=-0.18:saturation=1.25[bg];"
          f"[c0]scale={PW}:{PH},setsar=1,format=rgba[c1];[4:v]format=rgba[gl];[c1][gl]overlay=x='{gx}':y=0:eval=frame[c2];"
          f"[2:v]format=gray,scale={PW}:{PH}[m];[c2][m]alphamerge[cm];[3:v]format=rgba[fr];[0:v]format=rgba[hd];"
          f"[bg][hd]overlay=0:0[b1];[b1][cm]overlay=x={PX}:y='{y}':eval=frame[a];[a][fr]overlay=0:'{y}-{PY}':eval=frame,"
          f"scale=w='trunc({W}*({z})/2)*2':h='trunc({H}*({z})/2)*2':eval=frame,crop={W}:{H},setsar=1,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", f"{wd}/hd{i}.png", "-stream_loop", "-1", "-i", clip,
                    "-loop", "1", "-i", f"{wd}/mask.png", "-loop", "1", "-i", f"{wd}/frame.png", "-loop", "1", "-i", f"{wd}/glare.png",
                    "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}", "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)

def whoosh(wd):
    f = f"{wd}/whoosh.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.55:c=pink:a=0.6", "-af",
                    "highpass=f=300,lowpass=f=4500,afade=t=in:d=0.25,afade=t=out:st=0.25:d=0.3,volume=0.55", f], check=True)
    return f

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def card_section(s, d, wd, out, outro):
    base = background(); icons = [rounded(Image.open(os.path.join(CL, f"icon-{k}.png")).convert("RGB").resize((210, 210), Image.LANCZOS), 48)
                                 for k in ["trader", "simulator", "accounts", "tv", "fight", "dangal", "flight", "karachi"]]
    pos = [(105, 0), (325, 0), (545, 0), (765, 0), (105, 1), (325, 1), (545, 1), (765, 1)]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fb, fm, fs = F("NotoSans-Black.ttf", 210), F("NotoSans-Black.ttf", 96), F("NotoSans-ExtraBold.ttf", 52)
    for k in range(int(d * FPS)):
        t = k / FPS; im = base.copy(); dr = ImageDraw.Draw(im)
        f = F("NotoSans-ExtraBold.ttf", 34); tt = "MUSHTARI  APPLICATIONS"; dr.text(((W - dr.textlength(tt, font=f)) / 2, 52), tt, font=f, fill=GOLD)
        if outro:
            a = ease(t / 0.5); tt = "SAB BILKUL FREE"; f2 = F("NotoSans-Black.ttf", 92)
            dr.text(((W - dr.textlength(tt, font=f2)) / 2, 150 - 60 * (1 - a)), tt, font=f2, fill=(37, 211, 102))
            gy = 330
        else:
            a = ease(t / 0.5); sc = 0.6 + 0.4 * a; f7 = F("NotoSans-Black.ttf", int(300 * sc)); tt = str(len(icons))
            dr.text(((W - dr.textlength(tt, font=f7)) / 2, 150 + 140 * (1 - sc)), tt, font=f7, fill=GOLD)
            tt = "APPS"; dr.text(((W - dr.textlength(tt, font=fm)) / 2, 520), tt, font=fm, fill=WHITE)
            gy = 720
        for j, (ic, (x, r)) in enumerate(zip(icons, pos)):
            e = ease((t - 0.35 - j * 0.12) / 0.35)
            if e <= 0: continue
            sz = int(200 * (0.5 + 0.5 * e)); im2 = ic.resize((sz, sz)); cx, cy = x + 105, gy + r * 250 + 105
            dr.rounded_rectangle([cx - sz // 2 - 6, cy - sz // 2 - 6, cx + sz // 2 + 6, cy + sz // 2 + 6], 54, outline=GOLD, width=4)
            im.paste(im2, (cx - sz // 2, cy - sz // 2), im2)
        e = ease((t - 1.3) / 0.5)
        if e > 0:
            y0 = gy + 2 * 250 + 60
            if outro:
                tt = "mushtaritrader.com"; f3 = fit(dr, tt, "NotoSans-Black.ttf", 96, W - 80)
                w = dr.textlength(tt, font=f3) + 60; dr.rounded_rectangle([(W - w) / 2, y0, (W + w) / 2, y0 + 140], 40, fill=GOLD)
                dr.text(((W - w) / 2 + 30, y0 + 10), tt, font=f3, fill=(20, 14, 4))
                tt = "Abhi download karein  ·  @mushtaritrader"; f4 = fit(dr, tt, "NotoSans-ExtraBold.ttf", 52, W - 100); dr.text(((W - dr.textlength(tt, font=f4)) / 2, y0 + 180), tt, font=f4, fill=WHITE)
            else:
                tt = "Bilkul FREE  ·  mushtaritrader.com"; dr.text(((W - dr.textlength(tt, font=fs)) / 2, y0 + 20 * (1 - e)), tt, font=fs, fill=WHITE)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

def main(js, out):
    ep = json.load(open(js, encoding="utf-8")); L = ep["lines"]; wd = os.path.join(AUTO, "cache", ep["id"]); os.makedirs(wd, exist_ok=True)
    files = [os.path.join(wd, f"v{k}.mp3") for k in range(len(L))]
    talaffuz_run.run([s["say"] for s in L], files, "Laksh", ep["id"])
    phone_layers(wd); n = len([s for s in L if "clip" in s]); parts, durs = [], []
    for k, s in enumerate(L):
        vd = dur(files[k]); d = vd + (1.6 if s.get("kind") == "outro" else 0.75); d = max(d, 3.6); durs.append(d)
        o = os.path.join(wd, f"s{k}.mp4"); parts.append(o)
        if "clip" in s: app_section(s, k, n, d, wd, o)
        else: card_section(s, d, wd, o, s.get("kind") == "outro")
        print("section", k, round(d, 2), flush=True)
    # join with quick slide transitions
    inp = sum([["-i", p] for p in parts], []); fc, last, off = "", "0:v", 0.0; starts = [0.0]
    for k in range(1, len(parts)):
        off += durs[k - 1] - XF; starts.append(off); tr = "slideleft" if k % 2 else "slideup"
        fc += f"[{last}][{k}:v]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{k}];"; last = f"x{k}"
    total = off + durs[-1]
    wf = whoosh(wd); vin = sum([["-i", f] for f in files], []); mus = music_for(ep, wd, starts, total); nv = len(parts)
    afc = "".join(f"[{nv + k}:a]adelay={int((starts[k] + (0.35 if k else 0.25)) * 1000)}|{int((starts[k] + (0.35 if k else 0.25)) * 1000)},volume=1.0[a{k}];" for k in range(len(files)))
    afc += "".join(f"[a{k}]" for k in range(len(files))) + f"amix=inputs={len(files)}:normalize=0[vo];"
    nw = nv + len(files) + 1
    afc += "".join(f"[{nw}:a]adelay={int((starts[k] - 0.15) * 1000)}|{int((starts[k] - 0.15) * 1000)}[w{k}];" for k in range(1, len(starts)))
    afc += "".join(f"[w{k}]" for k in range(1, len(starts))) + f"amix=inputs={len(starts) - 1}:normalize=0[wh];"
    afc += f"[{nv + len(files)}:a]volume={ep.get('music_volume', 0.16)},afade=t=in:d=0.6,afade=t=out:st={total - 1.5:.2f}:d=1.5[mu];[vo][mu][wh]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + vin + ["-stream_loop", "-1", "-i", mus, "-i", wf, "-filter_complex", fc + afc, "-map", f"[{last}]", "-map", "[au]",
                    "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", out], check=True)
    print("OK", out, round(total, 1), "s")

def music_for(ep, wd, starts, total):
    """music "action_hits" = original track made for THIS cut, with an impact on every app change (tools/action_music.py)."""
    if ep.get("music") == "action_hits":
        f = os.path.join(wd, "action_hits.wav")
        subprocess.run([sys.executable, os.path.join(AUTO, "tools", "action_music.py"), f, f"{total:.3f}", ",".join(f"{t:.3f}" for t in starts[1:])], check=True)
        return f
    return os.path.join(AUTO, "assets", "music", ep.get("music", "rise") + ".mp3")

def audio_only(js, out):
    """Rebuild only the sound of an already rendered promo (same voice files, same cut times): new music, voice ducking."""
    ep = json.load(open(js, encoding="utf-8")); L = ep["lines"]; wd = os.path.join(AUTO, "cache", ep["id"])
    files = [os.path.join(wd, f"v{k}.mp3") for k in range(len(L))]
    durs = [max(dur(files[k]) + (1.6 if s.get("kind") == "outro" else 0.75), 3.6) for k, s in enumerate(L)]
    starts, off = [0.0], 0.0
    for k in range(1, len(L)): off += durs[k - 1] - XF; starts.append(off)
    total = off + durs[-1]; mus = music_for(ep, wd, starts, total); wf = whoosh(wd); nf = len(files)
    vin = sum([["-i", f] for f in files], [])
    afc = "".join(f"[{1 + k}:a]adelay={int((starts[k] + (0.35 if k else 0.25)) * 1000)}|{int((starts[k] + (0.35 if k else 0.25)) * 1000)}[a{k}];" for k in range(nf))
    afc += "".join(f"[a{k}]" for k in range(nf)) + f"amix=inputs={nf}:normalize=0,asplit=2[vo][vk];"
    nw = 2 + nf
    afc += "".join(f"[{nw}:a]adelay={int((starts[k] - 0.15) * 1000)}|{int((starts[k] - 0.15) * 1000)}[w{k}];" for k in range(1, len(starts)))
    afc += "".join(f"[w{k}]" for k in range(1, len(starts))) + f"amix=inputs={len(starts) - 1}:normalize=0[wh];"
    afc += (f"[{1 + nf}:a]volume={ep.get('music_volume', 0.16)},afade=t=in:d=0.4,afade=t=out:st={total - 1.5:.2f}:d=1.5[m0];"
            f"[m0][vk]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[mu];[vo][mu][wh]amix=inputs=3:normalize=0,alimiter=limit=0.95[au]")
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out] + vin + ["-i", mus, "-i", wf, "-filter_complex", afc, "-map", "0:v", "-map", "[au]",
                    "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out); print("OK audio", out, round(total, 1), "s")

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "--audio-only": audio_only(sys.argv[1], sys.argv[2])
    else: main(sys.argv[1], sys.argv[2])
