"""Build a FREE film episode of Mitti Ka Wada (FREE MODE, user 2026-12-25): dialogue only, saved moving clips with variants, voices pooled by text.
Usage (from auto/): python3 tools/free_film.py <lines.json> <ID> <slug> <N> "<outro big2>" "<outro line>" [music]
lines.json = [[voice or "", Urdu text or "", Episode-1 clip index 0-20, sfx or "", silent seconds (0 for a spoken line), variant], ...]
variant = "" | flip | zoom | flipzoom | rev | slow. Then run voices:  <ov-venv>/bin/python -I tools/free_voice.py <FILM>/jobs_<ID>.json
and this builder again (it picks the new voices up), then cinema_engine.py drama/<ID>-<slug>.json ../personal/<ID>-<slug>.mp4"""
import hashlib, json, os, shutil, subprocess, sys
sys.path.insert(0, '/home/user/mushtari-videos/auto'); os.chdir('/home/user/mushtari-videos/auto')
import cinema_engine as C
FILM = '/tmp/claude-0/s/466858583335/scratchpad/film'; POOL = f'{FILM}/pool'; os.makedirs(POOL, exist_ok=True)
for j in (json.load(open(f'{FILM}/jobs.json')) if os.path.exists(f'{FILM}/jobs.json') else []):  # keep every voice made so far, keyed by voice+text
    if os.path.exists(j['out']):
        shutil.copy(j['out'], f"{POOL}/{hashlib.md5((j['voice'] + '|' + j['text']).encode()).hexdigest()}.wav")
VF = {"": [], "flip": ["hflip"], "zoom": ["crop=iw*0.72:ih*0.72", "scale=720:1280"], "rev": ["reverse"], "slow": ["setpts=1.5*PTS"],
      "flipzoom": ["hflip", "crop=iw*0.72:ih*0.72:iw*0.14:ih*0.10", "scale=720:1280"]}
def build(script, eid, slug, part, big2, line, length, music):
    e1 = json.load(open('drama/MKW01-mitti-ka-wada-1.json')); S = json.load(open(script)); wd = f'cache/{eid}'
    if os.path.exists(wd): shutil.rmtree(wd)
    os.makedirs(wd)
    ep = {k: v for k, v in e1.items() if k not in ('scenes', 'outro')}
    ep.update(id=eid, slug=slug, part=part, length=length, music=music, music_volume=0.24, duck_ratio=3, sfx_volume=0.3,
              yt_title=f"Mitti Ka Wada | {part.replace('ایپیسوڈ', 'Episode')} | Pakistani Drama | Afroz Merchant",
              note="FREE FILM 2026-12-25 (user: 'puri film ki tarah… voice over mujhe nahi chahiye… peeche music… sab muft'; "
                   "'pehla episode 4 minute ka… 5 episode mein khatam'): dialogue only, free OmniVoice voices, Earshot effects, "
                   "Episode 1 moving clips (mirrored/zoomed), 0 credits.")
    scenes, jobs = [], []
    for k, (v, t, c, sfx, d, var) in enumerate(S):
        s = {"voice": v, "text": t} if v else {"dur": d}
        src = e1['scenes'][c]; s.update(img=src['img'], chars=src.get('chars', []), veo="reused Episode 1 clip", from_ep1=c, variant=var)
        if sfx: s["sfx"] = sfx
        im = C.Image.open(f'cache/MKW01/i{c}.png').convert('RGB')
        if 'flip' in var: im = im.transpose(C.Image.FLIP_LEFT_RIGHT)
        im.save(f'{wd}/i{k}.png')
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"cache/MKW01/c{c}.mp4", "-vf", ",".join(VF[var] + ["eq=saturation=1.05:contrast=1.03"]),
                        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", f"{wd}/c{k}.mp4"], check=True)
        scenes.append(s)
        if v:
            name = C.FREE_VOICES.get(v, "narrator"); pf = f"{POOL}/{hashlib.md5((name + '|' + t).encode()).hexdigest()}.wav"
            mp3 = f"{wd}/v{k}.mp3"
            if os.path.exists(pf):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pf, "-ar", "44100", "-ac", "1", "-b:a", "128k", mp3], check=True)
                open(mp3 + ".key", "w", encoding="utf-8").write(f"free:{name}|{t}")
            else:
                jobs.append({"text": t, "out": pf, "voice": name, "instruct": C.FREE_DESIGN.get(name, "male, low pitch")})
    ep["scenes"] = scenes
    ep["outro"] = {"dur": 5.0, "big1": "مٹی کا وعدہ", "big2": big2, "line": line, "img_from_scene": len(scenes) - 1}
    json.dump(ep, open(f'drama/{eid}-{slug}.json', 'w'), ensure_ascii=False, indent=1)
    return jobs
a = sys.argv[1:]
j = build(a[0], a[1], a[2], f"ایپیسوڈ {a[3]}", a[4], a[5], [200, 300], a[6] if len(a) > 6 else "suspense")
json.dump(j, open(f'{FILM}/jobs_{a[1]}.json', 'w'), ensure_ascii=False); print("new voice lines:", len(j))
