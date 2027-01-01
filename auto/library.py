#!/usr/bin/env python3
"""Reuse library: images and sound effects that were already paid for.

The render cache (auto/cache/) is not in git, so every new session would make the same
pictures and sounds again. Scene images are copied here (auto/assets/img/, in git) and
looked up before any new image is generated. Sound effects in auto/assets/sfx are matched
by meaning (word overlap) instead of only by the exact prompt.

Rules kept by the engine (cinema_engine.py):
- an image is reused automatically only for the same scene description, same group,
  same shadow flag and same characters;
- "reuse_img" in a scene picks a library image by name (see `python3 library.py img <words>`);
- a Seerat episode only takes Seerat images (no people there, ever);
- a shadow image is only used on a shadow scene, and a shadow scene only takes a shadow image.

CLI:
  python3 library.py img  <words>    search images (name, group, description)
  python3 library.py sfx  <words>    search sound effects
  python3 library.py backfill        copy every cached scene image into the library
  python3 library.py budget          ElevenLabs credits spent today (Pakistan date)
"""
import json, os, re, sys, hashlib
from PIL import Image

AUTO = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AUTO, "assets", "img")
SFX = os.path.join(AUTO, "assets", "sfx")
IMG_INDEX = os.path.join(IMG, "index.json")
SFX_INDEX = os.path.join(SFX, "index.json")
STOP = set("a an the of in on at with and or to from into by for its it is over under soft softly gentle "
           "distant light single then very slow slowly".split())

def _load(p):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return {}

def _save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)

def norm(t): return re.sub(r"\s+", " ", (t or "").strip().lower())

def words(t):
    out = set()
    for w in re.findall(r"[a-z]+", (t or "").lower()):
        if len(w) < 3 or w in STOP: continue
        out.add(w[:-1] if w.endswith("s") and len(w) > 4 else w)
    return out

def group_of(epf, ep):
    """qasas, seerat, legends, kahani, viral, gems, perfume or neki: images are only shared inside one group."""
    p = os.path.abspath(epf).replace("\\", "/")
    for g in ("seerat", "legends", "kahani", "viral", "gems", "perfume"):
        if f"/{g}/" in p: return g
    if "قصص" in ep.get("series", "") or re.search(r"/episodes/\d", p): return "qasas"
    return "neki"

# ------------------------------------------------------------------ images
def _key(desc, grp, shadow, chars): return f"{grp}|{int(bool(shadow))}|{','.join(sorted(chars or []))}|{norm(desc)}"

def find_image(scene, grp):
    """Library file for this scene, or None. Explicit reuse_img first, then an exact match."""
    idx = _load(IMG_INDEX); sh = bool(scene.get("shadow"))
    name = scene.get("reuse_img")
    if name:
        name = os.path.splitext(os.path.basename(name))[0] + ".jpg"
        e = idx.get(name)
        if not e or not os.path.exists(os.path.join(IMG, name)): raise SystemExit(f"reuse_img not in library: {name}")
        if grp == "seerat" and e["group"] != "seerat": raise SystemExit(f"Seerat may only reuse Seerat images: {name}")
        if bool(e["shadow"]) != sh: raise SystemExit(f"shadow mismatch for reuse_img {name}")
        return os.path.join(IMG, name)
    want = _key(scene.get("img"), grp, sh, scene.get("chars"))
    for name, e in sorted(idx.items()):
        if _key(e["desc"], e["group"], e["shadow"], e.get("chars")) == want and os.path.exists(os.path.join(IMG, name)):
            return os.path.join(IMG, name)
    return None

BOILER = re.compile(r"(no (logos?|brand names?|readable text|text|people|person|wristwatch|jewellery|perfume bottles?|stamps)[^.]*\.)"
                    r"|(an invented person[^.]*\.)|(any screens show[^.]*\.)", re.I)

ISLAMIC = ("seerat", "qasas", "neki")
SHARE_WITH_NEKI = ("viral", "legends", "kahani")
HOLY = re.compile(r"kaaba|ka'ba|mosque|masjid|minaret|mihrab|quran|qur'an|prayer|hajr|black stone|makkah|mecca|madinah|medina", re.I)

def similar_candidates(scene, grp, used=(), k=4, floor=0.2):
    """Library pictures that MAY show the same thing (user 2026-12-18: reuse whatever can be reused, on every page).
    Word overlap only ranks them; cinema_engine asks Gemini to look before one is used. Never for scenes with
    characters or shadows, never a picture with characters, Seerat only from Seerat, never twice in one video."""
    if scene.get("chars") or scene.get("shadow") or scene.get("real") or scene.get("reuse") is False: return []
    w = words(BOILER.sub(" ", scene.get("img", "")))
    if len(w) < 4: return []
    out = []
    for name, e in _load(IMG_INDEX).items():
        if name in used or e.get("chars") or e.get("shadow"): continue
        if grp == "seerat" and e["group"] != "seerat": continue
        if grp not in ISLAMIC and e["group"] in ISLAMIC:
            # User 2026-12-21: general Neki pictures (sky, desert, city, lamp, book ...) may also serve the Viral and
            # Kamyabi/motivation videos; never holy places, and never on Wafa/Trader/brands.
            if grp not in SHARE_WITH_NEKI or HOLY.search(e["desc"]): continue
        if not os.path.exists(os.path.join(IMG, name)): continue
        w2 = words(BOILER.sub(" ", e["desc"])); sc = len(w & w2) / max(1, len(w | w2))
        if sc >= floor: out.append((sc, name, e["desc"]))
    return [(os.path.join(IMG, n), d) for sc, n, d in sorted(out, reverse=True)[:k]]

def restore(src, out):
    Image.open(src).convert("RGB").save(out)

def add_image(path, desc, grp, shadow, chars, src):
    """Keep a copy of a freshly made (already checked) scene image."""
    idx = _load(IMG_INDEX)
    key = _key(desc, grp, shadow, chars)
    if any(_key(e["desc"], e["group"], e["shadow"], e.get("chars")) == key for e in idx.values()): return None
    base = re.sub(r"[^a-z0-9]+", "-", " ".join(norm(desc).split()[:6])).strip("-")[:40]
    name = f"{grp}-{base}-{hashlib.md5(key.encode()).hexdigest()[:6]}.jpg"
    os.makedirs(IMG, exist_ok=True)
    im = Image.open(path).convert("RGB")
    if im.width > 1152: im = im.resize((1152, round(im.height * 1152 / im.width)), Image.LANCZOS)
    im.save(os.path.join(IMG, name), "JPEG", quality=88)
    idx[name] = {"desc": desc, "group": grp, "shadow": bool(shadow), "chars": list(chars or []), "from": src}
    _save(IMG_INDEX, idx); return name

# ------------------------------------------------------------------ sound effects
def remember_sfx(prompt, path):
    idx = _load(SFX_INDEX); idx[os.path.basename(path)] = prompt; _save(SFX_INDEX, idx)

def best_sfx(prompt):
    """(score 0..1, file) of the closest existing sound effect."""
    idx = _load(SFX_INDEX); want = words(prompt); best = (0.0, None)
    if not want: return best
    for f in sorted(os.listdir(SFX)) if os.path.isdir(SFX) else []:
        if not f.endswith(".mp3"): continue
        have = words(idx.get(f) or re.sub(r"-[0-9a-f]{6}\.mp3$", "", f).replace("-", " "))
        if not have: continue
        sc = len(want & have) / len(want | have)
        if sc > best[0]: best = (sc, os.path.join(SFX, f))
    return best

# ------------------------------------------------------------------ daily ElevenLabs budget
# User's rule (2026-12-16): about 20,000 ElevenLabs credits a day for ALL videos together.
# Voice is essential and always made; Veo clips, new sound effects and new music are extras that
# are only made while the day's budget allows (otherwise free motion / nearest saved sound).
LEDGER = os.path.join(AUTO, "credits_ledger.json")
# User 2026-12-20: he pays ElevenLabs $100/month (about 500,000 credits) and it must last the whole month
# (at least 20 days) -> 16,000 a day. Extras (Veo, new sfx, ElevenLabs images) stop at 16,000 - 5,000 = 11,000.
DAILY_BUDGET = int(os.environ.get("EL_DAILY_BUDGET", "16000"))
VOICE_RESERVE = 5000  # kept free for the day's narrations (Neki, Wafa, Trader, Seerat, Legends, Family)
EST = {"/v1/flows/image": 612, "/v1/sound-generation": 120, "/v1/music": 3000}

def today():
    import datetime
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)).strftime("%Y-%m-%d")  # Pakistan date

def spent_today(): return int(_load(LEDGER).get(today(), {}).get("spent", 0))

def record(path, cost):
    d = _load(LEDGER); t = today(); e = d.setdefault(t, {"spent": 0, "calls": {}})
    e["spent"] = int(e["spent"]) + int(cost); e["calls"][path] = int(e["calls"].get(path, 0)) + int(cost)
    note = os.environ.get("EL_NOTE")  # an approved one-off spend names the user's approval in the ledger
    if note:
        n = e.setdefault("notes", {}); n[note] = int(n.get(note, 0)) + int(cost)
    for old in sorted(d)[:-40]: d.pop(old)
    _save(LEDGER, d)

# FREE MODE (user 2026-12-25: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana"):
# while on, nothing may spend ElevenLabs credits or Gemini money. Voices = OmniVoice (auto/tools/free_voice.py), sound
# effects = Earshot, pictures = saved ones or the free sd-turbo model (auto/tools/free_image.py), motion = free camera
# motion / saved clips, music = saved tracks. Turn off only if the user himself asks: FREE_MODE=0.
FREE_MODE = os.environ.get("FREE_MODE", "1") != "0"
# PAID VOICE (user 2026-12-25, final): "saari videos ki awaazein 11 Lab se le lo (Laksh / pehle wali cast), baaki sab free".
# With FREE_MODE on, ONLY ElevenLabs text-to-speech is paid; pictures, video, music, SFX, Gemini and speech checks stay free.
PAID_VOICE = os.environ.get("PAID_VOICE", "1") != "0"

def can_spend(cost, essential=False):
    if FREE_MODE: return False
    room = DAILY_BUDGET - (0 if essential else VOICE_RESERVE) - spent_today()
    return cost <= room

# ------------------------------------------------------------------ daily Gemini budget (USD)
# User 2026-12-20: Gemini is prepaid ($100) and must not cut more than $1-1.5 a day -> hard cap $1.50.
# Every Gemini call goes through cinema_engine.http, which asks gemini_can_spend() first and records the
# real cost from the response's usageMetadata. When the cap is reached, new pictures are not made: the
# engines build from saved pictures (offline reuse) and text checks are skipped.
GEMINI_DAILY_USD = float(os.environ.get("GEMINI_DAILY_USD", "1.5"))
GEM_PRICE = {  # USD per 1M tokens (input, output); image models bill the picture as output tokens
    "gemini-3.1-pro-preview": (2.0, 12.0), "gemini-3.5-flash": (0.5, 3.0), "gemini-2.5-flash": (0.3, 2.5),
    "gemini-3.1-flash-image": (0.5, 60.0), "gemini-3-pro-image": (2.0, 120.0)}
GEM_EST = {"image": 0.10, "text": 0.01}  # checked before a call

def gemini_spent_today(): return float(_load(LEDGER).get(today(), {}).get("gemini_usd", 0.0))

# User 2026-12-21: "Neki meri first priority hai". Neki (Seerat, Qasas, other Neki) may use the whole daily cap;
# every other video together (viral, legends/Kamyabi, family, gems, perfume, trader, wafa ...) only GEMINI_OTHER_USD,
# so Neki always finds money left. Engines set CURRENT_GROUP (library.group_of) before their first Gemini call.
NEKI_GROUPS = ("seerat", "qasas", "neki")
GEMINI_OTHER_USD = float(os.environ.get("GEMINI_OTHER_USD", "0.30"))
CURRENT_GROUP = None

def gemini_other_spent_today(): return float(_load(LEDGER).get(today(), {}).get("gemini_other_usd", 0.0))

# User 2026-12-21: "budget thoda upar neeche ho jaye, video koi bhi nahi rukni chahiye". $1.50 stays the daily
# target, but a picture a video cannot be made without (characters/shadow scene, no saved picture fits) may still be
# made past it (must=True), up to GEMINI_HARD_USD. No render waits for the next day because of the budget.
GEMINI_HARD_USD = float(os.environ.get("GEMINI_HARD_USD", "3.0"))

def gemini_can_spend(kind="text", must=False):
    if FREE_MODE: return False
    est = GEM_EST.get(kind, 0.01)
    if CURRENT_GROUP in NEKI_GROUPS:
        # 2026-12-22: Neki keeps its OWN daily share, so other videos (or a one-off overspend) can never starve
        # it ("Neki meri first priority hai"; "video koi bhi nahi rukni chahiye").
        neki = gemini_spent_today() - gemini_other_spent_today()
        return neki + est <= (GEMINI_HARD_USD if must else GEMINI_DAILY_USD)
    if must: return gemini_spent_today() + est <= GEMINI_HARD_USD
    if gemini_spent_today() + est > GEMINI_DAILY_USD: return False
    if CURRENT_GROUP not in NEKI_GROUPS and gemini_other_spent_today() + est > GEMINI_OTHER_USD: return False
    return True

def gemini_record(model, usage, search=False):
    pi, po = GEM_PRICE.get(model, (2.0, 12.0)); u = usage or {}
    usd = (u.get("promptTokenCount", 0) * pi + (u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)) * po) / 1e6
    if not u: usd = GEM_EST["image"] if "image" in model else GEM_EST["text"]
    if search: usd += 0.014  # Google Search grounding
    d = _load(LEDGER); e = d.setdefault(today(), {"spent": 0, "calls": {}})
    e["gemini_usd"] = round(float(e.get("gemini_usd", 0.0)) + usd, 4)
    if CURRENT_GROUP not in NEKI_GROUPS: e["gemini_other_usd"] = round(float(e.get("gemini_other_usd", 0.0)) + usd, 4)
    g = e.setdefault("gemini_calls", {}); g[model] = int(g.get(model, 0)) + 1
    _save(LEDGER, d); return usd

# ------------------------------------------------------------------ CLI
def _backfill():
    import glob
    n = 0
    for epf in sorted(sum((glob.glob(os.path.join(AUTO, d, "*.json")) for d in ("episodes", "episodes/specials", "seerat", "legends")), [])):
        try: ep = json.load(open(epf, encoding="utf-8"))
        except Exception: continue
        if not isinstance(ep, dict) or not ep.get("scenes") or not isinstance(ep["scenes"][0], dict) or "img" not in ep["scenes"][0]: continue
        eid = ep.get("id") or os.path.basename(epf).split("-")[0]
        grp = group_of(epf, ep)
        for k, s in enumerate(ep["scenes"]):
            p = os.path.join(AUTO, "cache", eid, f"i{k}.png")
            if os.path.exists(p) and add_image(p, s["img"], grp, s.get("shadow"), s.get("chars"), f"{eid}/i{k}"): n += 1
        for s in ep["scenes"] + [ep.get("outro") or {}]:
            if s.get("sfx"):
                f = os.path.join(SFX, re.sub(r"[^a-z0-9]+", "-", s["sfx"].lower()).strip("-")[:40] + "-" + hashlib.md5(s["sfx"].encode()).hexdigest()[:6] + ".mp3")
                if os.path.exists(f): remember_sfx(s["sfx"], f)
    print("images added:", n, "| library:", len(_load(IMG_INDEX)), "| sfx indexed:", len(_load(SFX_INDEX)))

if __name__ == "__main__":
    cmd, q = (sys.argv[1] if len(sys.argv) > 1 else ""), " ".join(sys.argv[2:])
    if cmd == "backfill": _backfill()
    elif cmd == "budget": print(f"{today()}: spent {spent_today()} of {DAILY_BUDGET} ElevenLabs credits (extras stop at {DAILY_BUDGET - VOICE_RESERVE}); Gemini ${gemini_spent_today():.2f} of ${GEMINI_DAILY_USD:.2f}")
    elif cmd == "img":
        w = words(q)
        for name, e in sorted(_load(IMG_INDEX).items(), key=lambda x: -len(w & words(x[1]["desc"] + " " + x[1]["group"]))):
            if w and not (w & words(e["desc"] + " " + e["group"])): break
            print(f"{name}  [{e['group']}{' shadow' if e['shadow'] else ''}{' chars=' + ','.join(e['chars']) if e.get('chars') else ''}]  {e['desc'][:110]}")
    elif cmd == "sfx":
        idx = _load(SFX_INDEX); w = words(q)
        for f in sorted(os.listdir(SFX)):
            if f.endswith(".mp3") and (not w or w & words(idx.get(f) or f.replace("-", " "))): print(f, "|", idx.get(f, ""))
    else: print(__doc__)
