"""Mushtari Gems collection reel from ONE real clip of the user's own stones (user's request 2026-12-19).

usage: python3 auto/tools/gems_collection.py GC01 [GC02 ...]   (or "all")
Reads auto/gems_collection_plan.json, writes gems/collection/<id>-<slug>.mp4 + <id>-story.jpg, sets status "rendered".
Real footage only: no AI pictures, no voice, no prices; names describe only colour and cut (no guessed stone names).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLAN = os.path.join(ROOT, "auto/gems_collection_plan.json")
W, H, FPS, XF, END = 1080, 1920, 30, 0.4, 3.4
GOLD, WHITE, GREEN = (232, 196, 104), (255, 255, 255), (8, 40, 24)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
A = os.path.join(ROOT, "auto/assets")
MUSIC = f"{A}/music/calm.mp3"
SWITCH = f"{A}/sfx/a-single-crisp-light-switch-click-in-a-q-fca796.mp3"
SHIM = f"{A}/sfx/magical-sparkle-shimmer-chime-bright-gli-c9977a.mp3"
WHOOSH = f"{A}/sfx/fast-cinematic-whoosh-swoosh-transition-302283.mp3"
LOGO = os.path.join(ROOT, "branding/assets/gems-logo.png")


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-1500:])


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def font(sz):
    return ImageFont.truetype(FB, sz)


def ctext(d, t, y, sz, col, sw=4, maxw=W - 100):
    f = font(sz)
    while d.textlength(t, font=f) > maxw and f.size > 20:
        f = font(f.size - 2)
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col, stroke_width=sw, stroke_fill=(0, 0, 0))
    return f.size


def wrap(d, t, sz, maxw):
    lines, cur = [], ""
    for w in t.split():
        if cur and d.textlength(cur + " " + w, font=font(sz)) > maxw:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def grad(lay, top, bot):
    g = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(g)
    for y in range(top):
        gd.line([(0, y), (W, y)], fill=int(170 * (1 - y / top)))
    for y in range(H - bot, H):
        gd.line([(0, y), (W, y)], fill=int(210 * (y - H + bot) / bot))
    lay.paste((0, 0, 0, 255), (0, 0), g)


def overlay_hook(path, hook):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grad(lay, 760, 10); d = ImageDraw.Draw(lay)
    ctext(d, "MUSHTARI GEMS", 110, 48, GOLD, 3)
    ls = wrap(d, hook, 84, W - 120)
    for i, ln in enumerate(ls[:3]):
        ctext(d, ln, 260 + i * 104, 84, WHITE, 6)
    lay.save(path)


def overlay_name(path, name):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); grad(lay, 260, 560); d = ImageDraw.Draw(lay)
    ctext(d, "MUSHTARI GEMS", 110, 48, GOLD, 3)
    ls = wrap(d, name.upper(), 72, W - 140)
    y = H - 470 - 86 * (len(ls) - 1)
    for ln in ls:
        ctext(d, ln, y, 72, GOLD, 5); y += 86
    ctext(d, "WhatsApp 0325-1556666", H - 330, 50, WHITE, 4)
    lay.save(path)


def endcard(path, bgframe):
    bg = Image.open(bgframe).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.blend(Image.new("RGB", (W, H), GREEN), bg, 0.3).convert("RGBA"); d = ImageDraw.Draw(bg)
    lg = Image.open(LOGO).convert("RGB").resize((460, 460)); m = Image.new("L", (460, 460), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 460, 460), fill=255); bg.paste(lg, ((W - 460) // 2, 230), m)
    ctext(d, "MUSHTARI", 760, 118, GOLD, 5); ctext(d, "GEMS", 890, 94, GOLD, 5)
    ctext(d, "Qudrat ke rang, aap ke haath mein", 1015, 50, WHITE)
    d.rounded_rectangle((80, 1130, W - 80, 1560), 40, fill=(0, 0, 0, 190), outline=GOLD + (255,), width=4)
    ctext(d, "PRICE: DM / WHATSAPP KAREIN", 1170, 44, GOLD, 3)
    ctext(d, "0325-1556666", 1240, 92, WHITE, 4)
    ctext(d, "Apna pathar janiye:", 1380, 42, WHITE, 3)
    ctext(d, "mushtarigemjewller.com", 1440, 60, GOLD, 4)
    ctext(d, "Follow karein, roz naya pathar", 1660, 50, WHITE, 4)
    bg.convert("RGB").save(path)


def render(ep, idx):
    wd = f"/tmp/gems_build/{ep['id']}"; os.makedirs(wd, exist_ok=True)
    src = os.path.join(ROOT, ep["clip"])
    sd = dur(src); ss = float(ep.get("start", 0.0)); sd -= ss
    body = min(sd, float(ep.get("max", 18.0)))
    pp = body < 4.0                       # very short clip: forward + reverse (ping-pong)
    base = body * (2 if pp else 1)
    sp = min(1.6, max(1.0, 7.0 / base))   # gentle slow motion up to 1.6x for short clips
    D = round(base * sp, 2)
    land = ep.get("landscape", False)
    if land:
        geo = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
               f"[b]scale=-2:1050,crop='min(iw,{W})':ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else:
        geo = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    pre = f"[0:v]trim=0:{body:.3f},setpts=PTS-STARTPTS"
    if pp:
        pre += f",split[f][r];[r]reverse[rv];[f][rv]concat=n=2:v=1"
    vf = f"{pre},setpts={sp:.4f}*PTS,fps={FPS},{geo},format=rgba[v0]"
    hk, nm, ec = f"{wd}/hook.png", f"{wd}/name.png", f"{wd}/end.png"
    overlay_hook(hk, ep["hook"]); overlay_name(nm, ep["name"])
    mid = f"{wd}/mid.jpg"
    run(["ffmpeg", "-y", "-ss", f"{ss + body / 2:.2f}", "-i", src, "-frames:v", "1", mid])
    endcard(ec, mid)
    HK = 2.6
    fc = (f"{vf};[v0][1:v]overlay=0:0:enable='lt(t,{HK})'[v1];[v1][2:v]overlay=0:0:enable='gte(t,{HK})',"
          f"trim=0:{D:.2f},setpts=PTS-STARTPTS,format=yuv420p[m];"
          f"[3:v]scale={W}:{H},zoompan=z='1+0.0008*on':d=1:s={W}x{H}:fps={FPS},trim=0:{END + XF:.2f},setpts=PTS-STARTPTS,format=yuv420p[e];"
          f"[m][e]xfade=transition=fade:duration={XF}:offset={D - XF:.2f}[v]")
    vid = f"{wd}/video.mp4"
    run(["ffmpeg", "-y", "-ss", f"{ss:.2f}", "-i", src, "-i", hk, "-i", nm, "-loop", "1", "-framerate", str(FPS), "-t", f"{END + XF + 0.5}", "-i", ec,
         "-filter_complex", fc, "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", vid])
    total = D + END
    moff = (idx * 13) % 70
    fa = (f"[0:a]atrim={moff}:{moff + total:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={total - 1.6:.2f}:d=1.6,volume=0.8[mus];"
          f"[1:a]atrim=0:0.7,volume=0[sw];[2:a]volume=0.35,adelay={int(HK*1000)}|{int(HK*1000)}[sh];"
          f"[3:a]volume=0.3,adelay={int((D - XF - 0.1)*1000)}|{int((D - XF - 0.1)*1000)}[wh];"
          f"[mus][sw][sh][wh]amix=inputs=4:normalize=0,alimiter=limit=0.95[a]")
    aud = f"{wd}/audio.m4a"
    run(["ffmpeg", "-y", "-i", MUSIC, "-i", SWITCH, "-i", SHIM, "-i", WHOOSH, "-filter_complex", fa, "-map", "[a]",
         "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "160k", aud])
    out = os.path.join(ROOT, f"gems/collection/{ep['id']}-{ep['slug']}.mp4"); os.makedirs(os.path.dirname(out), exist_ok=True)
    run(["ffmpeg", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", "-movflags", "+faststart", out])
    story = os.path.join(ROOT, f"gems/collection/{ep['id']}-story.jpg")
    run(["ffmpeg", "-y", "-ss", f"{HK + 1.0:.2f}", "-i", out, "-frames:v", "1", "-q:v", "3", story])
    return out, story, round(dur(out), 1)


if __name__ == "__main__":
    plan = json.load(open(PLAN))
    want = sys.argv[1:]
    for i, ep in enumerate(plan["episodes"]):
        if want != ["all"] and ep["id"] not in want:
            continue
        out, story, L = render(ep, i)
        ep.update(status="rendered" if ep.get("status") != "posted" else "posted", file=os.path.relpath(out, ROOT),
                  story_image=os.path.relpath(story, ROOT), duration=L)
        print("OK", ep["id"], L, out, flush=True)
        json.dump(plan, open(PLAN, "w"), ensure_ascii=False, indent=2)
