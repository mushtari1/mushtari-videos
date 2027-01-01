# HALF-MOTION story video (user 2026-12-26: "adhi motion"): only the scenes marked "motion": true become paid
# image-to-video clips (ElevenLabs flows, veo-3.1-fast, ~606 credits a second); every other scene is a saved
# picture with free camera movement ("move": in/out/left/right). Voice = Laksh through cinema_engine.
#
#   cd auto && python3 tools/motion_story.py <script.json> <out.mp4>
#
# Script = the AS007 format (auto/sabaq/AS007-padosi-ka-thaal.json) plus:
#   scene "src":   "AS001/i8" or "F003/i5"   -> cache/kahani/<id>/<i>.png (saved Sabaq / family pictures)
#                  "NEW/N1"                  -> a new picture of this episode (ep "new_pictures"), kept in auto/clips/<id>/
#                  "clips/AB001/N2.png" etc. -> any picture path under auto/
#   scene "motion": true + "veo2d": "<what moves>"  -> paid clip (PLAN B: 3-4 scenes, at most 20 s in all; none for Mushtari Cartoons)
#   ep "new_pictures": {"N1": {"prompt": "...", "refs": ["assets/chars/kahani/bilal.jpg", ...]}}  (~612 credits each)
#   ep "art": "2d" (Afroz Sabaq look, default) or "3d" (family / Mushtari Cartoons look)
import base64, json, os, shutil, subprocess, sys, time, urllib.request
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); sys.path.insert(0, HERE)
os.environ["FREE_MODE"] = "0"; os.environ["XI_IMAGES"] = "1"; os.environ["VEO_GROUPS"] = "none"
os.environ.setdefault("EL_DAILY_BUDGET", "80000")  # Plan B: about 35k a day in all
from PIL import Image
import cinema_engine as C

MAX_MOTION_S = int(os.environ.get("MAX_MOTION_S", "20"))  # art "real" (full-motion film the user approved): 200, see main()  # a full-motion video the user approves may raise it; PLAN B (user 2026-12-26): 3-4 moving shots, about 12,000 credits a video; ep "max_motion_s" can lower it
NEG = "photorealistic, live action, text, letters, watermark, logo, extra people, distorted face, extra limbs, morphing, flicker"
STY = {"2d": " Keep the exact hand-painted 2D illustrated cartoon art style of the start image, the same characters, faces and clothes."
             " Natural gentle character movement, smooth slow camera, cinematic. No new people, no text.",
       "3d": " Keep the exact 3D animated family-film art style of the start image, the same characters, faces, hair coverings and clothes."
             " Natural gentle character movement, smooth slow camera, cinematic. No new people, no text.",
       "film": " Keep the exact dark cinematic live-action film look of the start image: night, moody light, people only as"
               " silhouettes with faces hidden in shadow. Slow suspense camera, subtle natural movement. No new people, no text."}
PIC_STY = {"2d": "Hand-painted 2D illustrated cartoon film still, warm soft light, the same art style as the reference pictures.",
           "3d": "3D animated family film still (Pixar-like), warm cinematic light, the same art style as the reference pictures.",
           "film": "Dark cinematic film still at night, moody light, people only as silhouettes with faces in shadow."}

# art "real" (user 2026-12-31, Aakhri Call remake: "asli jaisi tasveerein ... har scene mein asli harkat"): photoreal live-action
# film; its style words come from the episode JSON (pic_style / motion_style / motion_negative), rendered by tools/real_film.py
REAL_DEFAULT = {"pic_style": "Photoreal cinematic film still from a live-action drama, natural skin texture, subtle film grain.",
                "motion_style": " Keep the exact photoreal live-action film look of the start image, the same people, faces and clothes."
                                " Natural realistic human movement, slow cinematic camera. No new people, no text.",
                "motion_negative": "cartoon, animation, illustration, text, letters, watermark, logo, extra people, distorted face,"
                                   " extra fingers, extra limbs, morphing, flicker"}

def styles(ep, art):
    """(motion style, picture style, negative prompt) for this episode's art."""
    if art == "real":
        g = lambda k: ep.get(k) or REAL_DEFAULT[k]
        return " " + g("motion_style").strip(), g("pic_style"), g("motion_negative")
    return STY[art], PIC_STY[art], NEG

def log(*a): print(*a, flush=True)

def main(js, out):
    ep = json.load(open(js, encoding="utf-8")); eid = ep["id"]; art = ep.get("art", "2d")
    sty, pic_sty, neg = styles(ep, art)
    if art == "real":  # full-motion film: every scene a clip, up to 200 s (ep "max_motion_s" / env MAX_MOTION_S may lower it)
        os.environ.setdefault("MAX_MOTION_S", str(min(200, int(ep.get("max_motion_s", 200)))))
        from tools import real_film
        return real_film.main(js, out, sty, neg)
    wd = os.path.join("cache", eid); keep = os.path.join("clips", eid); os.makedirs(wd, exist_ok=True); os.makedirs(keep, exist_ok=True)
    # 1. new pictures of this episode (kept in auto/clips/<id>/ so a later episode can reuse them)
    for n, p in ep.get("new_pictures", {}).items():
        dst = os.path.join(keep, n + ".png")
        if not os.path.exists(dst):
            ok = C.xi_image(f"{p['prompt']} {pic_sty} Full-frame vertical 9:16. No text, no letters, no logos, no watermark.",
                            dst, p.get("refs", []), aspect="9:16")
            log("new picture", n, ok)
            if not ok: raise SystemExit(f"new picture {n} failed (credits?) - stop")
    # 2. every scene picture -> cache/<id>/i<k>.png (9:16)
    for k, s in enumerate(ep["scenes"]):
        dst = os.path.join(wd, f"i{k}.png")
        if os.path.exists(dst): continue
        a = s["src"]
        if a.startswith("NEW/"): src = os.path.join(keep, a[4:] + ".png")
        elif a.endswith((".png", ".jpg")): src = a
        else: x, y = a.split("/"); src = os.path.join("cache", "kahani", x, y + ".png")
        im = Image.open(src).convert("RGB"); w, h = im.size
        if w / h > 1080 / 1920 + 0.01:
            cw = int(h * 1080 / 1920); x0 = int(min(max(s.get("cx", 0.5) * w - cw / 2, 0), w - cw)); im = im.crop((x0, 0, x0 + cw, h))
        im.resize((1080, 1920), Image.LANCZOS).save(dst)
    changed = False
    for s in ep["scenes"]:
        if "img" not in s: s["img"] = f"(saved picture {s['src']}) {s.get('veo2d', '')}"; changed = True
        if not s.get("motion") and "move" not in s: s["move"] = ("in", "out", "left", "right")[ep["scenes"].index(s) % 4]; changed = True
    if changed: json.dump(ep, open(js, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # 3. first pass: voices + timing (stills only)
    def render():
        r = subprocess.run([sys.executable, "cinema_engine.py", js, out], capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()[-6:]; log("\n".join(tail))
        if r.returncode != 0 or "voice failed" in (r.stdout + r.stderr): raise SystemExit("render failed: " + " | ".join(tail))
    render()
    if not any(s.get("motion") for s in ep["scenes"]): log("DONE (voice + stills only)", out); return
    if os.environ.get("MOTION_DRY") == "1": log("DRY RUN: voice + stills preview only, no paid clips", out); return
    # 4. paid clips for the motion scenes, length from the voice of that scene
    mot = [k for k, s in enumerate(ep["scenes"]) if s.get("motion")]
    secs = {}
    for k in mot:
        v = os.path.join(wd, f"v{k}.mp3"); d = C.dur(v) if os.path.exists(v) else 5
        secs[k] = 4 if d <= 4.3 else 6 if d <= 6.3 else 8
    cap = min(MAX_MOTION_S, ep.get("max_motion_s", MAX_MOTION_S))
    while sum(secs.values()) > cap:  # keep the budget: drop the longest-numbered extra clip
        drop = max(secs, key=lambda k: (secs[k], k)); log("budget: scene", drop, "stays a still"); secs.pop(drop)
    pend = {}
    for k, sec in secs.items():
        if os.path.exists(os.path.join(wd, f"c{k}.mp4")): continue
        jpg = os.path.join(wd, f"c{k}_start.jpg"); Image.open(os.path.join(wd, f"i{k}.png")).convert("RGB").resize((720, 1280), Image.LANCZOS).save(jpg, quality=92)
        st, b = C.xi("POST", "/v1/flows/video", {"model_id": "veo-3.1-fast-generate-001", "prompt": ep["scenes"][k]["veo2d"] + sty,
            "negative_prompt": neg, "duration_secs": sec, "aspect_ratio": "9:16", "resolution": "720p", "generate_audio": False,
            "start_frame": {"type": "inline_base64", "content_base64": base64.b64encode(open(jpg, "rb").read()).decode(), "mime_type": "image/jpeg"}})
        if st != 200: log("clip submit failed", k, st, b[:200]); continue
        pend[k] = json.loads(b)["id"]; log("clip submitted", k, sec, "s"); time.sleep(2)
    for k, g in pend.items():
        j = C.wait_flow("video", g, limit=1500)
        if j.get("status") == "completed": urllib.request.urlretrieve(j["content_url"], os.path.join(wd, f"c{k}.mp4")); log("clip ok", k)
        else: log("clip FAILED (stays a still)", k, j.get("status"))
    made = [k for k in secs if os.path.exists(os.path.join(wd, f"c{k}.mp4"))]
    log(f"MOTION clips {len(made)}/{len(mot)}, {sum(secs[k] for k in made)} s (~{606 * sum(secs[k] for k in made)} credits)")
    # 5. final render with the clips
    for f in os.listdir(wd):
        if f.startswith("p") and f.endswith(".mp4"): os.remove(os.path.join(wd, f))  # old scene pieces
    render()
    log("DONE", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
