"""DIALOGUE FILM from saved still pictures (user 2026-12-26: Sabaq Kahani + Mushtari Cartoons "voice over nahi… moving wala…
kirdaar ek doosre se baat karein… kirdaar wahi rakho"). No narrator: every line is said by a character in the shot.
Free except the ElevenLabs cast voices: saved pictures, ffmpeg motion, Wav2Lip lip sync on the speaker's face, saved music.

Usage (from auto/):
  python3 tools/still_film.py build <lines.json>     -> dialogue/<ID>-<slug>.json + cache/<ID>/i<k>.png, c<k>.mp4 (motion clips)
  python3 /tmp/claude-0/s/466858583335/scratchpad/paid_voices.py dialogue/<ID>-<slug>.json   (ElevenLabs cast voices)
  python3 tools/still_film.py pitch dialogue/<ID>-<slug>.json                                 (child voices pitched up, once)
  python3 cinema_engine.py dialogue/<ID>-<slug>.json <out.mp4>   -> face sheet -> lip sync batch -> render again
lines.json = {"meta": {id, slug, title, handle, music, yt_title, outro: {big1, big2, line}, ...},
              "lines": [[voice or "", Urdu text or "", picture path (from auto/), sfx or "", silent secs, crop x 0-1, move], ...]}
move = in | out | left | right (slow camera move on the still). Never rerun build after the voices are made (it clears the cache).
"""
import json, os, shutil, subprocess, sys
AUTO = '/home/user/mushtari-videos/auto'; sys.path.insert(0, AUTO); os.chdir(AUTO)
FPS, SEC = 24, 10

def clip(src, cx, move, out_png, out_mp4):
    from PIL import Image
    im = Image.open(src).convert('RGB'); w, h = im.size
    cw = min(w, int(h * 9 / 16)); ch = int(cw * 16 / 9)
    x0 = int(min(max(cx * w - cw / 2, 0), w - cw)); y0 = max(0, (h - ch) // 2)
    im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((1440, 2560), Image.LANCZOS); im.save(out_png)
    n = FPS * SEC; z = {"in": f"1+0.07*on/{n}", "out": f"1.07-0.07*on/{n}"}.get(move, "1.07")
    x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(move, "iw/2-(iw/zoom/2)")
    y = "ih/2-(ih/zoom/2)"
    if move.startswith("close"):  # close@<face x>,<face y>: a close shot of one person (shot / reverse shot), slow push in
        fx, fy = (float(v) for v in move.split("@")[1].split(","))
        z = f"1.45+0.06*on/{n}"
        x = f"max(0,min(iw-iw/zoom,{fx}*iw-iw/zoom/2))"; y = f"max(0,min(ih-ih/zoom,{fy}*ih-ih/zoom*0.4))"
    vf = f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=720x1280:fps={FPS},eq=saturation=1.04:contrast=1.03,format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", out_png, "-vf", vf, "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", out_mp4], check=True)

def build(path):
    L = json.load(open(path, encoding='utf-8')); m = L["meta"]; eid = m["id"]; wd = f'cache/{eid}'
    if os.path.exists(wd): shutil.rmtree(wd)
    os.makedirs(wd); os.makedirs('dialogue', exist_ok=True)
    ep = {"private": True, "voice": "cast_bilal", "voice_speed": 1.0, "music_volume": 0.22, "duck_ratio": 3, "sfx_volume": 0.3,
          "length": [90, 180], "look": "saved 2D cartoon pictures (no new pictures)",
          "note": "DIALOGUE FILM 2026-12-26 (user: 'voice over nahi… moving… kirdaar ek doosre se baat karein'): "
                  "saved pictures + ffmpeg motion + Wav2Lip lip sync, ElevenLabs cast voices only."}
    ep.update({k: v for k, v in m.items()}); scenes = []
    for k, (v, t, img, sfx, d, cx, move) in enumerate(L["lines"]):
        s = {"voice": v, "text": t} if v else {"dur": d}
        s.update(img=f"saved picture {img}", chars=[], veo="saved still + free motion", src=img, cx=cx, move_still=move)
        if sfx: s["sfx"] = sfx
        clip(img, cx, move, f'{wd}/i{k}.png', f'{wd}/c{k}.mp4'); scenes.append(s)
    ep["scenes"] = scenes
    ep["outro"] = dict(m.get("outro", {}), dur=5.0, img_from_scene=len(scenes) - 1)
    out = f'dialogue/{eid}-{m["slug"]}.json'; json.dump(ep, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print("built", out, len(scenes), "scenes,", sum(1 for s in scenes if s.get("voice")), "spoken")

def pitch(path):
    import cinema_engine as C
    ep = json.load(open(path, encoding='utf-8')); wd = f'cache/{ep["id"]}'
    for k, s in enumerate(ep["scenes"]):
        if s.get("voice") in C.CAST_PITCH: C.pitch_voice(f'{wd}/v{k}.mp3', s["voice"]); print("pitched", k, s["voice"])

if __name__ == "__main__":
    {"build": build, "pitch": pitch}[sys.argv[1]](sys.argv[2])
