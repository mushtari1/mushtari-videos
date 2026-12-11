#!/usr/bin/env python3
"""Join scene clips + narration + music into a 1080x1920 30fps Short. Falls back to a slow zoom on the still
for any scene without a generated clip. Usage: python3 compose.py OUT.mp4"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).parent; W = HERE / "work"
EP = json.loads((HERE / "episode.json").read_text())
OUT = Path(sys.argv[1])
FPS, GAP, TAIL = 30, 0.45, 3.2
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]
URDU = "/usr/local/share/fonts/NotoNastaliqUrdu-700.ttf"
LATIN = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
if not Path(LATIN).exists():
    LATIN = subprocess.check_output(["fc-match", "-f", "%{file}", "sans:bold"]).decode()

def run(a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                   "-of", "csv=p=0", str(p)]).decode())

def handle_png():
    p = W / "handle.png"
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(LATIN, 40)
    d.text((1080 - 40, 1920 - 150), EP["handle"], font=f, anchor="rs", fill=(255, 255, 255, 215),
           stroke_width=3, stroke_fill=(0, 0, 0, 150))
    im.save(p); return p

def end_png():
    p = W / "endtext.png"
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.rectangle((0, 1180, 1080, 1560), fill=(0, 0, 0, 150)); glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.alpha_composite(glow); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(URDU, 76, layout_engine=ImageFont.Layout.RAQM)
    a, b = "یا اللہ، ہماری توبہ قبول فرما...", "آمین"
    assert EP["end_text"] == f"{a} {b}"
    fl = ImageFont.truetype("/usr/local/share/fonts/NotoNastaliqUrdu-Latin-700.ttf", 76)
    kw = dict(fill=(255, 236, 190, 255), stroke_width=3, stroke_fill=(40, 20, 0, 200))
    ur = dict(font=f, direction="rtl", language="ur")
    main, dots = a.rstrip("."), "..."                        # the Urdu subset has no "." so dots use the Latin subset
    wm, wd = d.textlength(main, **ur), d.textlength(dots, font=fl)
    x0 = 540 - (wm + wd) / 2                                 # RTL line: dots sit at the left end
    d.text((x0 + wd, 1290), main, anchor="lm", **ur, **kw)
    d.text((x0, 1290 + 18), dots, font=fl, anchor="lm", **kw)
    d.text((540, 1440), b, anchor="mm", **ur, **kw)
    im.save(p); return p

def scene(i, s, length, last, hp, ep):
    clip, img, out = W / f"vid_{s['id']}.mp4", W / f"img_{s['id']}.png", W / f"scene_{s['id']}.mp4"
    tmp = out.with_suffix(".tmp.mp4")
    cover = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
    if clip.exists():
        cl = dur(clip); k = max(1.0, length / cl)          # stretch a short clip gently, never speed up
        src = ["-i", str(clip)]
        base = f"[0:v]{cover},setpts={k:.4f}*PTS,fps={FPS},trim=duration={length:.3f}"
    else:                                                    # fallback: slow Ken Burns on the still
        n = int(length * FPS) + 1
        src = ["-framerate", str(FPS), "-i", str(img)]
        base = (f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,loop={n}:1:0,"
                f"zoompan=z='1+0.10*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps={FPS},"
                f"trim=duration={length:.3f}")
    fx = f"{base},setpts=PTS-STARTPTS,format=yuv420p,fade=t=in:st=0:d=0.35[b]"
    ins = src + ["-framerate", "1", "-loop", "1", "-i", str(hp)]
    fx += ";[1:v]format=rgba[h];[b][h]overlay=0:0:shortest=1[c]"
    last_lbl = "[c]"
    if last:
        ins += ["-loop", "1", "-i", str(ep)]
        fx += (f";[2:v]format=rgba,fade=t=in:st={length - TAIL - 0.6:.2f}:d=1.0:alpha=1[e];"
               f"[c][e]overlay=0:0:shortest=1,fade=t=out:st={length - 0.8:.2f}:d=0.8[d]")
        last_lbl = "[d]"
    run(["ffmpeg", "-y", *ins, "-filter_complex", fx, "-map", last_lbl, "-t", f"{length:.3f}", *ENC, "-an", str(tmp)])
    tmp.rename(out); return out

def main():
    hp, ep = handle_png(), end_png()
    scenes, starts, t = [], [], 0.0
    for i, s in enumerate(EP["scenes"]):
        last = i == len(EP["scenes"]) - 1
        vo = dur(W / f"vo_{s['id']}.mp3")
        length = 0.35 + vo + (TAIL if last else GAP)
        starts.append(t + 0.35); t += length
        scenes.append(scene(i, s, length, last, hp, ep)); print("scene", s["id"], round(length, 2))
    lst = W / "list.txt"; lst.write_text("".join(f"file '{p.name}'\n" for p in scenes))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(W / "video_only.mp4")])
    # narration: each line placed at its scene start; music underneath
    ins, fx = [], []
    for i, s in enumerate(EP["scenes"]):
        ins += ["-i", str(W / f"vo_{s['id']}.mp3")]
        ms = int(starts[i] * 1000); fx.append(f"[{i}:a]aresample=44100,adelay={ms}|{ms}[v{i}]")
    n = len(EP["scenes"])
    mix = "".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[vo]"
    music = W / "music.mp3"
    if music.exists():
        ins += ["-stream_loop", "-1", "-i", str(music)]
        fx.append(f"[{n}:a]aresample=44100,atrim=duration={t:.3f},volume=0.13,afade=t=in:d=1.5,"
                  f"afade=t=out:st={t - 2.5:.2f}:d=2.5[m]")
        fx.append(mix); fx.append("[vo][m]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
    else:
        fx.append(mix.replace("[vo]", "[a]"))
    run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fx), "-map", "[a]", "-t", f"{t:.3f}",
         "-c:a", "aac", "-b:a", "192k", str(W / "audio.m4a")])
    tmp = OUT.with_suffix(".tmp.mp4")
    run(["ffmpeg", "-y", "-i", str(W / "video_only.mp4"), "-i", str(W / "audio.m4a"), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest", str(tmp)])
    tmp.rename(OUT); print("done", OUT, round(dur(OUT), 2), "s")

if __name__ == "__main__":
    main()
