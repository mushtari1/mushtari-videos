#!/usr/bin/env python3
"""Neki sample pipeline (ElevenLabs). Stages are cached in ./work so reruns never re-spend credits.
Usage: python3 make.py credits|voices|tts|images|video ID|videos|music|compose|all
"""
import json, os, subprocess, sys, time, requests
from pathlib import Path
from elevenlabs import (ElevenLabs, ImageGenerationRequest_Gemini3ProImage,
                        VideoGenerationRequest_Veo31FastGenerate001, ImageReference_Generation)

HERE = Path(__file__).parent
W = HERE / "work"; W.mkdir(exist_ok=True)
EP = json.loads((HERE / "episode.json").read_text())
KEY = os.environ["ELEVENLABS_API_KEY"]
H = {"xi-api-key": KEY}
API = "https://api.elevenlabs.io"
el = ElevenLabs(api_key=KEY)
STATE = W / "state.json"
st = json.loads(STATE.read_text()) if STATE.exists() else {}
def save(): STATE.write_text(json.dumps(st, indent=1, ensure_ascii=False))

def credits(tag=None):
    s = requests.get(f"{API}/v1/user/subscription", headers=H).json()
    out = {k: s.get(k) for k in ("tier", "character_count", "character_limit", "next_character_count_reset_unix")}
    if tag: st.setdefault("credits", {})[tag] = out; save()
    print(json.dumps(out)); return out

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).decode())

# ---------- voice ----------
def voices():
    cands = []
    for lang in ("ur", "hi"):
        r = requests.get(f"{API}/v1/shared-voices", headers=H, params={
            "gender": "male", "age": "old", "language": lang, "page_size": 40,
            "sort": "cloned_by_count"}).json()
        for v in r.get("voices", []):
            v["_lang"] = lang; cands.append(v)
    for v in cands:
        print(f'{v["_lang"]} | {v["name"][:40]:40} | {v.get("use_case")} | {v.get("descriptive")} | '
              f'{v.get("accent")} | clones={v.get("cloned_by_count")} | {v["voice_id"]} | {v["public_owner_id"]}')
    (W / "voice_candidates.json").write_text(json.dumps(cands, indent=1, ensure_ascii=False))

def add_voice(public_owner_id, voice_id, name):
    r = requests.post(f"{API}/v1/voices/add/{public_owner_id}/{voice_id}", headers=H, json={"new_name": name})
    print(r.status_code, r.text[:300]); r.raise_for_status()
    st["voice"] = {"voice_id": r.json()["voice_id"], "name": name}; save()

# ---------- narration ----------
def tts(model=None):
    vid = st["voice"]["voice_id"]; model = model or st.get("tts_model", "eleven_v3")
    texts = [s["text"] for s in EP["scenes"]]
    for i, s in enumerate(EP["scenes"]):
        out = W / f"vo_{s['id']}.mp3"
        if out.exists(): continue
        kw = dict(voice_id=vid, text=s["text"], model_id=model, output_format="mp3_44100_128")
        if model == "eleven_v3": kw["language_code"] = "ur"
        else:
            kw["previous_text"] = texts[i - 1] if i else None
            kw["next_text"] = texts[i + 1] if i + 1 < len(texts) else None
            kw["voice_settings"] = {"stability": 0.55, "similarity_boost": 0.8, "style": 0.2, "speed": 0.95}
        audio = b"".join(el.text_to_speech.convert(**kw))
        out.write_bytes(audio); print("vo", s["id"], round(dur(out), 2))
    st["tts_model"] = model; save()

# ---------- images / video ----------
def wait(kind, gid, every):
    g = el.flows.image if kind == "image" else el.flows.video
    while True:
        r = g.get(gid)
        if r.status in ("completed", "failed"): return r
        time.sleep(every)

def images():
    style = EP["style"]
    for s in EP["scenes"]:
        out = W / f"img_{s['id']}.png"
        if out.exists(): continue
        sty = style if s["ref"] != "moral" else style.replace(
            "Absolutely no people, no faces, no figures, no silhouettes, no angels, no creatures,",
            "Only this one ordinary man seen from behind, face never visible, no other people, no angels,")
        gen = el.flows.image.create(request=ImageGenerationRequest_Gemini3ProImage(
            prompt=f'{s["image"]} {sty}', aspect_ratio="9:16", resolution="2K"))
        st.setdefault("img_gen", {})[str(s["id"])] = gen.id; save()
        r = wait("image", gen.id, 3)
        if r.status != "completed": print("IMG FAIL", s["id"], r); continue
        out.write_bytes(requests.get(r.content_url).content); print("img", s["id"], "ok")

def video(sid):
    s = next(x for x in EP["scenes"] if x["id"] == sid)
    out = W / f"vid_{sid}.mp4"
    if out.exists(): return
    need = dur(W / f"vo_{sid}.mp3") + 0.6 if (W / f"vo_{sid}.mp3").exists() else 8
    d = 4 if need <= 4 else 6 if need <= 6 else 8
    gen = el.flows.video.create(request=VideoGenerationRequest_Veo31FastGenerate001(
        prompt=s["motion"] + " Photorealistic, cinematic, warm film light, no text.",
        negative_prompt="text, letters, watermark, faces, people, angels, distorted",
        start_frame=ImageReference_Generation(generation_id=st["img_gen"][str(sid)]),
        duration_secs=d, aspect_ratio="9:16", resolution="1080p", generate_audio=False))
    st.setdefault("vid_gen", {})[str(sid)] = gen.id; save()
    r = wait("video", gen.id, 12)
    if r.status != "completed": print("VID FAIL", sid, getattr(r, "failure_reason", ""), getattr(r, "error_message", "")); return
    out.write_bytes(requests.get(r.content_url).content); print("vid", sid, d, "s ok")

# ---------- music ----------
def music(total_ms):
    out = W / "music.mp3"
    if out.exists(): return
    audio = b"".join(el.music.compose(
        prompt="Very soft, slow, reverent ambient pad, warm and hopeful, gentle sustained strings and airy drone, "
               "no drums, no percussion, no vocals, calm spiritual atmosphere for a quiet storytelling background",
        music_length_ms=int(total_ms), force_instrumental=True))
    out.write_bytes(audio); print("music", round(dur(out), 1))

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "credits": credits(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "voices": voices()
    elif cmd == "addvoice": add_voice(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "tts": tts(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == "images": images()
    elif cmd == "video": video(int(sys.argv[2]))
    elif cmd == "videos":
        for s in EP["scenes"]: video(s["id"])
    elif cmd == "music": music(float(sys.argv[2]))
