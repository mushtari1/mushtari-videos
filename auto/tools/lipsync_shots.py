#!/usr/bin/env python3
"""Lip-sync talking shots for a dialogue film (user 2027-01-01: "Kahin se bhi film lag hi nahi rahi hai, voice over hi
lag raha hai ... professional tareeke se bana ke do" -> approved lip-sync cost).

For each line in SPEC: a clean still of the speaker is cut from the scene's own keyframe / clip frame (same face,
clothes, place, light; 9:16 crop, no text), and ElevenLabs creatify-aurora-2 (via motivation_engine.api) turns
still + the line's EXISTING cast voice take (cache t{k}.wav, unchanged) into a talking clip
clips/<id>/lip/L{k}.mp4. The dialogue engine then uses it as a shot whose start is locked to the line start.

  FREE_MODE=0 python3 tools/lipsync_shots.py film/aakhri-call/ep1v2/AC01v2d.json src  29     # stills only (free)
  FREE_MODE=0 python3 tools/lipsync_shots.py film/aakhri-call/ep1v2/AC01v2d.json run 29 1 2  # lip-sync jobs
"""
import base64, json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cv2
import motivation_engine as M

# k: (source shot, clip time in s or None for the 1080p keyframe, centre x, centre y, crop width as part of image width)
SPEC = {
    1: ("S03", 3.4, 0.45, 0.38, 0.80),   # Abbu at the counter, shop
    2: ("S04", None, 0.62, 0.36, 0.62),   # Abbu at the shutter
    3: ("S06", None, 0.50, 0.40, 0.80),   # Fahad at the counter
    4: ("S05", None, 0.62, 0.34, 0.62),   # Ammi in the kitchen (three-quarter, looking up)
    5: ("S07", None, 0.40, 0.42, 0.75),   # Saad on the roof
    6: ("S08", None, 0.72, 0.42, 0.55),   # Bilal at the chai stall
    7: ("S09", None, 0.24, 0.40, 0.46),   # Saad at the gate
    8: ("S09", None, 0.76, 0.40, 0.50),   # Fahad at the gate
    9: ("S12", 0.2, 0.42, 0.42, 0.85),    # Ammi at dinner
    10: ("S12", None, 0.45, 0.42, 0.85),  # Ammi at dinner
    11: ("S13", None, 0.50, 0.45, 1.00),  # Fahad at dinner (close)
    12: ("S14", None, 0.50, 0.52, 0.46),  # Saad at dinner
    13: ("S12", 3.6, 0.45, 0.42, 0.85),   # Ammi at dinner
    15: ("S17", None, 0.72, 0.38, 0.58),  # Fahad in Saad's room
    16: ("S18", None, 0.40, 0.42, 0.75),  # Saad on his bed
    17: ("S17", 4.5, 0.74, 0.36, 0.58),   # Fahad in Saad's room
    19: ("S22", None, 0.50, 0.40, 0.90),  # Saad in bed, phone at ear
    21: ("S24", 5.6, 0.50, 0.40, 0.90),   # Saad on the bed edge, phone at ear
    22: ("S24", None, 0.50, 0.40, 0.90),  # Saad looking at the dead phone
    26: ("S29", None, 0.50, 0.38, 0.85),  # Ammi on the phone, living room
    27: ("S30", None, 0.32, 0.38, 0.62),  # Saad with Bilal
    28: ("S30", None, 0.78, 0.40, 0.50),  # Bilal with Saad
    29: ("S29", 3.8, 0.50, 0.36, 0.80),   # Ammi, phone lowered, living room
    30: ("S32", None, 0.56, 0.40, 0.80),  # Saad in the veranda doorway (Ammi soft behind)
    31: ("S33", None, 0.55, 0.40, 0.80),  # Abbu on the veranda
}

# hair rule (women's hair always covered): Ammi's scene stills showed a strip of hair under the dupatta at the forehead, so her
# talking shots use stills edited once (dupatta pulled forward, nothing else changed; clips/<id>/lip/still{k}.jpg)
FIXED = {4: 4, 9: 10, 10: 10, 13: 10, 26: 26, 29: 29}

def still(ep, k, wd):
    shot, t, cx, cy, w = SPEC[k]; keep = os.path.join("clips", ep.get("clips_from", ep["id"]))
    if k in FIXED and os.path.exists(os.path.join(keep, "lip", f"still{FIXED[k]}.jpg")):
        return os.path.join(keep, "lip", f"still{FIXED[k]}.jpg")
    out = os.path.join(wd, f"src{k}.jpg")
    if t is None:
        img = cv2.imread(os.path.join(keep, shot + ".jpg"))
    else:
        c = cv2.VideoCapture(os.path.join(keep, shot + ".mp4")); c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, img = c.read()
        assert ok, (shot, t)
    H, W = img.shape[:2]; cw = int(W * w); ch = int(cw * 16 / 9)
    if ch > H: ch = H; cw = int(ch * 9 / 16)
    x0 = int(min(max(0, cx * W - cw / 2), W - cw)); y0 = int(min(max(0, cy * H - ch / 2), H - ch))
    crop = cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(out, crop, [cv2.IMWRITE_JPEG_QUALITY, 93])
    return out

def job(ep, k, wd, dest):
    src = still(ep, k, wd); out = os.path.join(dest, f"L{k}.mp4")
    if os.path.exists(out): return k, "exists", out
    mp3 = os.path.join(wd, f"a{k}.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join("cache", ep["id"], f"t{k}.wav"), "-c:a", "libmp3lame", "-b:a", "192k", mp3], check=True)
    hist = M._hist(cv2.imread(src)); b64 = base64.b64encode(open(src, "rb").read()).decode()
    for attempt in range(2):
        tmp = out + ".part.mp4"
        try:
            ok = M.lipsync(b64, mp3, tmp, hist)
        except Exception as e:
            msg = str(e)
            if "quota" in msg.lower(): return k, "QUOTA " + msg[:200], None
            print(f"  L{k} try {attempt + 1}: {msg[:200]}", flush=True); ok = False
        if os.path.exists(tmp):
            os.replace(tmp, out); return k, "ok" if ok else "made (histogram check flagged - frame-check it)", out
    return k, "FAILED", None

def main():
    ep = json.load(open(sys.argv[1], encoding="utf-8")); mode = sys.argv[2]; ks = [int(x) for x in sys.argv[3:]] or sorted(SPEC)
    wd = os.path.join("cache", ep["id"], "lip"); dest = os.path.join("clips", ep.get("clips_from", ep["id"]), "lip")
    os.makedirs(wd, exist_ok=True); os.makedirs(dest, exist_ok=True)
    if mode == "src":
        for k in ks: print(still(ep, k, wd))
        return
    os.environ["EL_NOTE"] = os.environ.get("EL_NOTE", "user approved 2027-01-01 lip-sync professional version")
    with ThreadPoolExecutor(int(os.environ.get("LIP_PAR", "5"))) as ex:
        for k, st, out in ex.map(lambda k: job(ep, k, wd, dest), ks):
            print(f"L{k}: {st} {out or ''}", flush=True)

if __name__ == "__main__":
    main()
