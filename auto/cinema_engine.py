"""Cinematic story-Short engine for Mushtari Neki (style since 2026-12-12).

Look: photoreal, warm golden film light, a moving shot in every scene, dramatic Urdu
narrator, background score + sound effects, NO subtitle boxes (like the reference the
user sent: story videos where characters move).

Usage:  python3 cinema_engine.py episodes/<id>-<slug>.json ../islamic/<id>-<slug>.mp4

Credit saving (user's rule): images come from the Gemini key (no ElevenLabs credits);
only scenes with "veo" get a real AI video clip (ElevenLabs Veo 3.1 Fast, 720p, no audio,
max 3 per episode); every other scene gets free motion (camera move + particles).
Music and sound effects are made once and reused from auto/assets/music and auto/assets/sfx.
Character reference images are kept in auto/assets/chars so a person looks the same in
every scene and every episode.

HARD RULE: never depict prophets, angels, Maryam (AS) or prophets' family, not even from
behind or with a hidden/glowing face. Show their presence only through objects, light,
nature, or other people's reactions. Every image prompt gets GUARD appended.

Episode JSON (see AUTOMATION.md for the full spec):
{
 "id": "053", "series": "قصص الانبیاء", "title": "حضرت موسیٰ", "subtitle": "علیہ السلام",
 "part": "پارٹ 5", "source": "ماخذ: قرآن مجید، سورۃ الاعراف", "handle": "@mushtarieneki",
 "voice": "kamran", "music": "suspense",
 "characters": {"firaun": "a proud ancient Egyptian king, ..."},
 "scenes": [
   {"text": "<Urdu line>", "img": "<English image prompt>", "chars": ["firaun"],
    "move": "in", "fx": "dust", "sfx": "crowd murmuring in a stone hall",
    "veo": "<English motion prompt, only on 2-3 key scenes>"}
 ],
 "outro": {"text": "...", "big1": "...", "big2": "...", "line": "پارٹ 6 جلد آ رہا ہے"}
}
"""
import base64, hashlib, json, math, os, random, re, subprocess, sys, time, urllib.request, urllib.error
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import library  # reuse of images and sound effects already paid for

AUTO = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, GAP = 1080, 1920, 30, 0.35
MAX_VEO = int(os.environ.get("MAX_VEO", "1"))  # user 2026-12-22 "kam credit kharch ho": 1 Veo clip per video (was 3); a one-off "full live" video may raise it
VEO_GROUPS = tuple(os.environ.get("VEO_GROUPS", "seerat,qasas").split(","))  # Veo only on Neki (first priority); others get free motion
VEO_SECS = int(os.environ.get("VEO_SECS", "4"))  # 4 s clip (606 credits/s) slowed to fit the scene
SFX_REUSE = 0.3  # 2026-12-22 credit saving (was 0.5); word overlap at which an existing sound effect is reused instead of making a new one
GOLD = (232, 190, 92)
FONT_DIR = "/usr/share/fonts/truetype/noto"
NAS, NASR = f"{FONT_DIR}/NotoNastaliqUrdu-Bold.ttf", f"{FONT_DIR}/NotoNastaliqUrdu-Regular.ttf"
DEJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
XI = "https://api.elevenlabs.io"
GEM = "https://generativelanguage.googleapis.com/v1beta/models"
VOICES = {  # ElevenLabs shared Urdu narrators
    "khair": "xAaocai1XIj9cSNrfd96",    # Khair Muhammad - mature, emotional storyteller (was default 2026-12-12)
    "kamran": "GnmcdQ5D9NktfEwK2h3j",   # Kamran M - dramatic & suspenseful
    "amjid": "vH5LP38dcYJ3CIbC2rKX",    # Amjid - Urdu documentary narrator: DEFAULT on ALL pages since 2026-12-12 (user's reference video, 10/10 match)
    "farooq": "EOVWRw7W6a4APRVJCVFC",   # Farooq Naeem - calm, deep (Mushtari Wafa shayari)
    "ahmad": "3T5Zbv3ekfwIvj6wyRNC",    # Ahmad - warm & professional (Mushtari Trader)
    "saira": "hA0RyxVmITMttngSpcOF",    # Saira - poetic female storyteller
}
LOOK = ("Photorealistic cinematic film still, vertical 9:16, warm golden-hour film lighting, rich saturated "
        "colours, epic historical drama look, deep atmosphere, highly detailed, shot on a cinema camera. "
        "One single full-frame upright image: level camera, sky at the top, ground at the bottom, never rotated "
        "or sideways, no collage, no split screen, no panels, no borders.")
GUARD = ("No text, no letters, no calligraphy, no watermark, no logos. Do not show any prophet, angel, winged "
         "being, glowing-faced holy figure or halo, nor the Prophet's family or companions.")
# User's decision 2026-12-13: a scene with "shadow": true may show a PROPHET (never Prophet Muhammad, his family or
# companions, never an angel or Maryam) ONLY as a pure black, featureless shadow. No face, no glow, no Veo motion.
GUARD_SHADOW = ("No text, no letters, no calligraphy, no watermark, no logos. No angel, winged being, halo or glow. "
                "The one central man is shown ONLY as a completely black, flat, featureless shadow silhouette (like a "
                "shadow cut out of black paper or a dark shape against bright light): no face, no eyes, no facial "
                "features, no skin, no beard detail, no clothing detail, no light falling on him, no halo, no glow.")
MUSIC = {  # one-time library prompts (instrumental, no percussion-heavy beats)
    "nasheed": "Soft Islamic nasheed-style background: a single warm male voice humming a slow, peaceful, spiritual "
               "wordless melody (only 'hmm' and 'aah', no words, no lyrics), gentle soft reverb, very calm, NO musical "
               "instruments at all, no drums, no percussion, no synths, a cappella voice only.",
    "suspense": "Cinematic dark suspense underscore for a historical story: low string drones, soft deep choir hum, "
                "slow tension build, mysterious, no drums, no melody lead, instrumental.",
    "calm": "Gentle spiritual cinematic underscore: warm soft strings and airy choir pad, peaceful, hopeful, "
            "slow, no drums, instrumental.",
    "epic": "Epic emotional cinematic underscore for an ancient story: rising strings, deep choir, big swelling "
            "climax then calm ending, minimal percussion, instrumental.",
    "rise": "Original epic motivational trailer music for a success story: dark heroic mood, slow heavy cinematic "
            "taiko drum hits, deep brass stabs, low male choir chant, rising strings that build to a powerful triumphant "
            "climax, gritty and intense, instrumental, no vocals lyrics.",
    "mass": "Original dark mass-hero swagger theme: very slow heavy stomping war drums and huge low taiko hits, "
            "distorted deep bass, aggressive low brass blasts, ominous deep male choir chant (wordless), metallic "
            "anvil clangs, menacing gangster attitude that builds to an explosive powerful climax, gritty, intense, "
            "instrumental, no lyrics.",
    "sad": "Sorrowful reflective cinematic underscore: slow solo cello and soft strings, quiet choir hum, "
           "emotional, no drums, instrumental.",
}
CREDITS_LOG = []
MUST_SPEND = False  # True only while making a picture the video cannot be made without (library.GEMINI_HARD_USD)


# ---------------------------------------------------------------- helpers
def log(*a): print(*a, flush=True)

def http(method, url, body=None, headers=None, timeout=600):
    if url.startswith(GEM) and ":generateContent" in url:  # daily Gemini cap (user 2026-12-20: max ~$1.5 a day)
        model = url.split("/models/")[-1].split(":")[0]; kind = "image" if "image" in model else "text"
        if not library.gemini_can_spend(kind, must=MUST_SPEND):
            log(f"  gemini skipped: daily budget ${library.gemini_spent_today():.2f} of ${library.GEMINI_DAILY_USD:.2f} used")
            return 429, b'{"error": "daily Gemini budget reached"}', {}
        s, b, hd = _http(method, url, body, headers, timeout)
        if s == 200:
            try: library.gemini_record(model, json.loads(b).get("usageMetadata"), search=bool((body or {}).get("tools")))
            except Exception as e: log("  gemini ledger", e)
        return s, b, hd
    return _http(method, url, body, headers, timeout)

def _http(method, url, body=None, headers=None, timeout=600):
    h = {"Content-Type": "application/json"}; h.update(headers or {})
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None, headers=h)
    for attempt in range(4):  # retry dropped connections (reset / timeout), not HTTP errors
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r: return r.status, r.read(), dict(r.headers)
        except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers)
        except (ConnectionError, TimeoutError, urllib.error.URLError, __import__("http.client").client.HTTPException) as e:
            if attempt == 3: raise
            log("  network error, retry", type(e).__name__); time.sleep(10 * (attempt + 1))

def xi(method, path, body=None):
    if library.FREE_MODE and method == "POST" and not (library.PAID_VOICE and path.startswith("/v1/text-to-speech/")):
        # FREE MODE (user 2026-12-25): no ElevenLabs credits except the voice itself (PAID_VOICE)
        log("  free mode: ElevenLabs call blocked", path.split("?")[0]); return 402, b'{"detail": "free mode: no ElevenLabs credits"}'
    # key from env ELEVENLABS_API_KEY (scheduled tasks: Default environment); otherwise the proxy injects it
    s, b, hd = http(method, XI + path, body, {"xi-api-key": os.environ.get("ELEVENLABS_API_KEY") or "proxy-injected"})
    hl = {k.lower(): v for k, v in hd.items()}; cost = hl.get("character-cost")
    if method == "POST":
        p = path.split("?")[0]; CREDITS_LOG.append((p, s, cost))
        if s == 200:  # daily ledger (auto/credits_ledger.json): exact cost when ElevenLabs reports it, else an estimate
            est = len((body or {}).get("text", "")) if "text-to-speech" in p else \
                  606 * int((body or {}).get("duration_secs", 8)) if p == "/v1/flows/video" else library.EST.get(p, 300)
            try: library.record(p, int(float(cost)) if cost else est)
            except Exception as e: log("  ledger", e)
    return s, b

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] + "-" + hashlib.md5(s.encode()).hexdigest()[:6]

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

def ensure_fonts():
    os.makedirs(FONT_DIR, exist_ok=True)
    for w, f in (("Bold", NAS), ("Regular", NASR)):
        if not os.path.exists(f):
            urllib.request.urlretrieve("https://raw.githubusercontent.com/notofonts/notofonts.github.io/main/fonts/"
                                       f"NotoNastaliqUrdu/hinted/ttf/NotoNastaliqUrdu-{w}.ttf", f)

def F(size, bold=True): return ImageFont.truetype(NAS if bold else NASR, size, layout_engine=ImageFont.Layout.RAQM)

def ctext(img, y, text, font, fill=(255, 255, 255), stroke=4):
    d = ImageDraw.Draw(img); tw = d.textlength(text, font=font, direction="rtl", language="ur")
    d.text(((W - tw) / 2, y), text, font=font, fill=fill, direction="rtl", language="ur",
           stroke_width=stroke, stroke_fill=(0, 0, 0))


# ---------------------------------------------------------------- generation
IMAGE_MODELS = ("gemini-3.1-flash-image", "gemini-3-pro-image")  # cheap model first (user's prepaid budget, 2026-12-17)

def gemini_image(prompt, out, refs=(), size="2K", aspect="9:16"):
    parts = [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(open(r, "rb").read()).decode()}} for r in refs]
    parts.append({"text": prompt})
    for model in IMAGE_MODELS:
        body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"],
                "imageConfig": {"aspectRatio": aspect, "imageSize": size}}}
        gk = os.environ.get("GEMINI_API_KEY")  # scheduled tasks: Default environment; otherwise proxy secret
        s, b, _ = http("POST", f"{GEM}/{model}:generateContent", body, {"x-goog-api-key": gk} if gk else None)
        if s == 200:
            for p in json.loads(b)["candidates"][0]["content"].get("parts", []):
                if "inlineData" in p:
                    Image.open(__import__("io").BytesIO(base64.b64decode(p["inlineData"]["data"]))).convert("RGB").save(out); return True
        log("  gemini", model, s, b[:200])
    return False

def xi_image(prompt, out, refs=(), aspect="9:16"):
    if os.environ.get("XI_IMAGES") != "1":  # user 2026-12-20 (fixed monthly budget): saved pictures before paid ElevenLabs images
        log("  xi image off (set XI_IMAGES=1 to allow) -> saved pictures are used"); return False
    if not library.can_spend(library.EST["/v1/flows/image"]):  # Gemini down -> ElevenLabs image costs ~612 credits each
        log(f"  xi image skipped: daily ElevenLabs budget ({library.spent_today()} of {library.DAILY_BUDGET} spent)"); return False
    """Fallback: ElevenLabs image (costs credits)."""
    imgs = [{"type": "inline_base64", "content_base64": base64.b64encode(open(r, "rb").read()).decode(), "mime_type": "image/png"} for r in refs]
    body = {"model_id": "gemini-3.1-flash-image", "prompt": prompt, "aspect_ratio": aspect, "resolution": "2K"}
    if imgs: body["images"] = imgs
    s, b = xi("POST", "/v1/flows/image", body)
    if s != 200: log("  xi image", s, b[:200]); return False
    j = wait_flow("image", json.loads(b)["id"])
    if j.get("status") != "completed": return False
    urllib.request.urlretrieve(j["content_url"], out); Image.open(out).convert("RGB").save(out); return True

def wait_flow(kind, gid, limit=900):
    t0 = time.time()
    while time.time() - t0 < limit:
        s, b = xi("GET", f"/v1/flows/{kind}/{gid}"); j = json.loads(b)
        if j.get("status") in ("completed", "failed"): return j
        time.sleep(8)
    return {"status": "timeout"}

def image_ok(path, shadow=False):
    """Gemini check: the image is upright and one single picture (no sideways frame, no collage)."""
    im = Image.open(path).convert("RGB"); im.thumbnail((512, 512)); buf = __import__("io").BytesIO(); im.save(buf, "JPEG")
    a = np.asarray(im.convert("L"), dtype=float); band = max(4, a.shape[0] // 12)
    flat = [x.std() < 2.5 for x in (a[:band], a[-band:], a[:, :band], a[:, -band:])]
    if (flat[0] and flat[1]) or (flat[2] and flat[3]): return False  # baked-in bars (letterbox / pillarbox)
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}},
            {"text": "Answer with JSON only: {\"upright\": true/false, \"single\": true/false}. upright = the scene is "
                     "shown the right way up (sky/ceiling at top, ground at bottom, people standing vertically), not rotated "
                     "90 or 180 degrees. single = one single continuous picture, not a collage, split screen or stacked panels."
                     + (" Also add \"faceless\": true/false. faceless = every dark silhouette figure is a pure black shape "
                        "with NO visible face, eyes, facial features, skin or glow." if shadow else "")}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    gk = os.environ.get("GEMINI_API_KEY")
    s, b, _ = http("POST", f"{GEM}/gemini-3.5-flash:generateContent", body, {"x-goog-api-key": gk} if gk else None)
    if s != 200:  # checker unavailable: do not block a normal render, but never pass an unchecked shadow (prophet) picture
        if shadow: raise SystemExit(f"shadow picture could not be face-checked (Gemini {s}): {path} - render again when Gemini works")
        return True
    try:
        j = json.loads(json.loads(b)["candidates"][0]["content"]["parts"][0]["text"])
        return bool(j.get("upright", True)) and bool(j.get("single", True)) and (not shadow or bool(j.get("faceless", False)))
    except Exception: return True

def make_image(prompt, out, refs=(), aspect="9:16", check=False, shadow=False):
    if os.path.exists(out): return
    for attempt in range(3):
        if not (gemini_image(prompt, out, refs, aspect=aspect) or xi_image(prompt, out, refs, aspect=aspect)
                or (library.FREE_MODE and not shadow and free_image(prompt, out, aspect))):
            raise SystemExit(f"image failed: {out}")
        if library.FREE_MODE: break  # no Gemini check in free mode (only places/objects are drawn free)
        if not check or image_ok(out, shadow): break
        log("  image rejected (sideways, collage, bars or a visible face on a shadow), retry", os.path.basename(out))
    else:
        if shadow: os.remove(out); raise SystemExit(f"shadow image kept showing a face: {out} - change the prompt")
    log("  image", os.path.basename(out))

def pick_similar(desc, cands):
    """Gemini looks at the saved candidates and says if one already shows this scene (cheap text+vision call,
    no image is generated). Returns the chosen file or None. Any error -> None (a new picture is made)."""
    if not cands: return None
    parts = [{"text": "NEW SCENE we need a picture for:\n" + desc + "\n\nSaved pictures follow (numbered). Can one of them be "
              "used INSTEAD of making a new one? Say yes only if it clearly shows the same main subject and setting: the same "
              "kind of objects (e.g. the same gemstone type and colour, the same product, the same animal), the same place type, "
              "time of day and mood, and nothing in it contradicts the new scene (wrong era, wrong items, extra people, text). "
              "Each picture comes with the description it was made from: the MAIN SUBJECT words must be the same thing "
              "(ruby is NOT agate, storm clouds are NOT mountains, a mosque is NOT a palace, gold bars are NOT coins). "
              "A picture that only shares the mood or colours is NOT usable. If unsure, answer null. "
              "JSON only: {\"pick\": <number or null>, \"why\": \"<5 words>\"}"}]
    for i, (f, d) in enumerate(cands, 1):
        im = Image.open(f).convert("RGB"); im.thumbnail((384, 384)); buf = __import__("io").BytesIO(); im.save(buf, "JPEG", quality=80)
        parts += [{"text": f"Picture {i} (made from: {d})"}, {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}}]
    gk = os.environ.get("GEMINI_API_KEY")
    try:
        s, b, _ = http("POST", f"{GEM}/gemini-3.5-flash:generateContent", {"contents": [{"parts": parts}],
                       "generationConfig": {"responseMimeType": "application/json"}}, {"x-goog-api-key": gk} if gk else None)
        if s != 200: return None
        n = json.loads(json.loads(b)["candidates"][0]["content"]["parts"][0]["text"]).get("pick")
        return cands[int(n) - 1][0] if n and 1 <= int(n) <= len(cands) else None
    except Exception: return None

def character_refs(ep):
    """One reference portrait per named character, reused across episodes."""
    refs = {}
    d = os.path.join(AUTO, "assets", "chars"); os.makedirs(d, exist_ok=True)
    for name, desc in ep.get("characters", {}).items():
        if desc.startswith("file:"):  # a real photo the user gave of HIMSELF, or (user 2026-12-24) of his own family for his drama series only
            refs[name] = os.path.join(AUTO, desc[5:]); continue
        f = os.path.join(d, f"{slug(name)}.png")
        make_image(f"Character reference sheet: full-body and clear face portrait of {desc}. Plain neutral "
                   f"background, even soft light. {LOOK} {GUARD}", f)
        refs[name] = f
    return refs

def fit_voices(files, max_total, gap=0.0, extra=0.0):
    """Khair's narration speed varies a lot between calls. If the voice lines would make the video
    longer than max_total, shorten long pauses and speed them up evenly (pitch kept, max 1.25x).
    Returns the list of files to use (originals are kept, fitted copies end in .fit.mp3)."""
    speech = sum(dur(f) for f in files); budget = max_total - gap * len(files) - extra
    if speech <= budget: return list(files)
    # User rule: NEVER speed up the voice. Only long pauses are shortened; if it is still too long,
    # the video simply runs longer (shorten the script instead).
    out = []
    for f in files:
        g = f[:-4] + ".fit.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f, "-af",
                        "silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-40dB:stop_silence=0.3",
                        "-c:a", "libmp3lame", "-b:a", "160k", g], check=True)
        out.append(g)
    log(f"voice fitted (pauses only, no speed-up): {speech:.1f}s -> {sum(dur(g) for g in out):.1f}s; target was {max_total}s")
    return out

# Pronunciation (user 2026-12-17: "jo padhne mein aata hai wo alag hai, bolne mein pronunciation sahi rakho").
# The voice reads s["say"] when given, else s["text"] with English loanwords written in English letters, because
# Urdu-script spellings of English words (واٹس ایپ ...) are read wrongly by the TTS. The screen text is not changed.
SAY = {"واٹس ایپ": "WhatsApp", "وٹس ایپ": "WhatsApp", "واٹس اپ": "WhatsApp", "انسٹاگرام": "Instagram", "یوٹیوب": "YouTube",
       "فیس بک": "Facebook", "ڈی ایم": "DM", "فالو": "follow", "سبسکرائب": "subscribe", "ویب سائٹ": "website",
       "پرفیوم": "perfume", "ٹریڈر": "trader", "ٹریڈنگ": "trading", "چارٹ": "chart", "لائک": "like", "شیئر": "share",
       "rickshaw": "رکشہ", "Rickshaw": "رکشہ"}  # user 2026-12-21: say "rickshaa", never "rikshaw"

SAY.update({"لیپ ٹاپ": "laptop", "ٹینشن": "tension", "اسپرے": "spray", "سپرے": "spray", "موڈ": "mood", "لاس": "loss",
            "ٹیک پرافٹ": "take profit", "اسٹاپ لاس": "stop loss", "مارکیٹ": "market", "گولڈ": "gold", "بٹ کوائن": "Bitcoin",
            "موبائل": "mobile", "جیم جیولر": "Gem Jeweller", "ڈاٹ کام": "dot com", "آفس": "office", "ٹارگٹ": "target", "پرافٹ": "profit"})

# Namaz words (user 2026-12-18, after hearing samples B and C: "Sample C sahi hai"): Latin letters split into parts,
# because the voice said "Qaada" as "Qauda" and "Tashahhud" as "Tashahad" from Urdu script. Used on every channel.
SAY.update({"رکوع": "Ru-koo", "رُکوع": "Ru-koo", "رُکُوع": "Ru-koo", "قومہ": "Qau-mah", "قَوْمَہ": "Qau-mah",
            "سجدہ": "Saj-dah", "سجدے": "Saj-day", "جلسہ": "Jal-sah", "قعدہ": "Qa-dah", "قاعدہ": "Qa-dah",
            "تشہد": "Ta-shah-hud", "تشہّد": "Ta-shah-hud"})

# Urdu letters and diacritics only: punctuation (۔ ، ؟) after a word must still count as a word end.
_UL = r"[\u0621-\u063A\u0641-\u065F\u0670-\u06D3\u06D5\u06EE-\u06FF]"

def spoken(s):
    """Text the voice reads. Whole-word replacement only (e.g. لاس must not change کلاس)."""
    if library.FREE_MODE and not library.PAID_VOICE: return s["text"]  # the free voice reads Urdu script best (Devanagari 'bag' came out as 'baag')
    t = s.get("say") or s["text"]
    for a, b in sorted(SAY.items(), key=lambda kv: -len(kv[0])):
        t = re.sub(rf"(?<!{_UL}){re.escape(a)}(?!{_UL})", b, t)
    return t

try:  # Devanagari spellings the voice gets wrong -> the spelling that tested right (talaffuz_dict.json "voice_fix", e.g. सबक़ -> सबक)
    VOICE_FIX = json.load(open(os.path.join(AUTO, "talaffuz_dict.json"), encoding="utf-8")).get("voice_fix", {})
except Exception:
    VOICE_FIX = {"सबक़": "सबक"}

LOCKED_VOICE = "X0Kc6dUd5Kws5uwEyOnL"  # Laksh: the ONLY voice on all channels (user 2026-12-17)
# DRAMA CAST (user 2026-12-24, for the Afroz Merchant 8 PM drama series "Mitti Ka Wada" ONLY: "har kirdaar ki alag awaaz").
# A scene "voice": "cast_<name>" uses that character's voice; everything else stays on LOCKED_VOICE (Laksh).
CAST = {
    "cast_afroz": "X0Kc6dUd5Kws5uwEyOnL",    # Afroz (lead, the user himself) = Laksh
    "cast_biwi": "qdco8xGXiMJZ4OMhnmh8",     # wife - Hina, young Pakistani Urdu female
    "cast_behen": "vS4crih74vZSDabYRsKh",    # sister - Mahnoor, fresh young female
    "cast_ammi": "o85TqPN3F4P7dWae2paA",     # Ammi - Reva, soft soothing (user 2026-12-24: dadi ki awaaz halki karo; was Dulari Didi)
    "cast_abbu": "loam69dWMuO02Rk0RG3L",     # Abbu - Qaiser Nadeem, deep mature
    "cast_chaudhry": "vamP8SB8evZBLrSqB3oW", # Chaudhry (fictional) - Rehan, authoritative
    "cast_rauf": "GnmcdQ5D9NktfEwK2h3j",     # Munshi Rauf (fictional villain) - Kamran M
    # DIALOGUE FILMS (user 2026-12-26: Sabaq + Cartoons "voice over nahi… moving… kirdaar ek doosre se baat karein")
    "cast_bilal": "X0Kc6dUd5Kws5uwEyOnL",    # Sabaq Bilal (young man) = Laksh
    "cast_f_abbu": "k7nOSUCadIEwB6fdJmbw",   # Cartoons Abbu - Ahmed, clear deep natural
    "cast_f_ammi": "qdco8xGXiMJZ4OMhnmh8",   # Cartoons Ammi - Hina, young Pakistani Urdu female
    "cast_hamza": "2pg8v7TIQjDTP7apefCe",    # Cartoons Hamza (13) - Hassan, pitched up by tools/still_film.py
    "cast_sara": "vS4crih74vZSDabYRsKh",     # Cartoons Sara (7) - Mahnoor, pitched up by tools/still_film.py
    "cast_dost": "3T5Zbv3ekfwIvj6wyRNC",     # Cartoons school friend - Ahmad, pitched up
    "cast_dada": "VJLzaEMetiY2qW89X7GM",     # Cartoons Dada - Naqi, deep mature
    "cast_ali": "2pg8v7TIQjDTP7apefCe",      # Ali (Ali aur Dada 2D cartoon, about 7) - Hassan, pitched up
    "cast_guest": "3T5Zbv3ekfwIvj6wyRNC",    # 2D cartoon guest child (Hamid / Usman) - Ahmad, pitched up
    # AAKHRI CALL dialogue film (user 2027-01-01 "Ye kahani mein abhi voice over hai, ye aapas mein kyun nahi baat kar rahe?" ->
    # "Haan dialogue banao"): stock ElevenLabs library voices, never pitched; narrator lines stay on Laksh.
    "cast_fahad": "EZGefJ82s36V84gGBOAm",    # Aakhri Call Fahad (28) - Zain, warm relatable Urdu male (user 2027-01-01: Ahmad "sahi nahi"; NOT pitched)
    "cast_saad": "X0Kc6dUd5Kws5uwEyOnL",     # Aakhri Call Saad (22) = Laksh
    "cast_bilal_ac": "2pg8v7TIQjDTP7apefCe", # Aakhri Call Bilal (Saad ka dost) - Hassan, friendly young Urdu male (NOT pitched)
    "cast_bilal_ac2": "Rn9nI8V19M6iLI1Cb1KX", # Aakhri Call Bilal - Uzair, friendly young Urdu male (user 2027-01-01: Hassan "sahi nahi"; NOT pitched)
    "cast_ammi_ac": "zrZlxsY1nfEVjan39rYm",  # Aakhri Call Ammi - Elaaf, warm expressive middle-aged Urdu female (user 2027-01-01: Reva "mazedaar nahi")
}
# child voices: the adult ElevenLabs voice sped up in pitch, tempo kept (ffmpeg, free). Applied once per file (marker .pitched).
CAST_PITCH = {"cast_hamza": 1.13, "cast_sara": 1.22, "cast_dost": 1.1, "cast_ali": 1.22, "cast_guest": 1.18}

def pitch_voice(mp3, vname):
    r = CAST_PITCH.get(vname)
    if not r or not os.path.exists(mp3) or os.path.exists(mp3 + ".pitched"): return
    tmp = mp3[:-4] + ".pt.mp3"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af", f"asetrate=44100*{r},aresample=44100,atempo={1 / r:.4f}",
                    "-b:a", "128k", tmp], check=True)
    os.replace(tmp, mp3); open(mp3 + ".pitched", "w").write(str(r))

FREE_PY = os.environ.get("FREE_PY", "/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/python")  # venv with OmniVoice + sd-turbo
FREE_VOICES = {"cast_afroz": "narrator", "cast_ammi": "mkw_ammi", "cast_behen": "mkw_zoya", "cast_chaudhry": "mkw_chaudhry",
               "cast_rauf": "mkw_rauf", "cast_abbu": "abbu", "cast_biwi": "biwi", "dukandar": "dukandar", "amjid": "amjid"}  # anything else = narrator (Laksh's place)
FREE_DESIGN = {"abbu": "male, elderly, low pitch", "biwi": "female, young adult, moderate pitch", "dukandar": "male, middle-aged, low pitch", "amjid": "male, middle-aged, very low pitch"}

_FREE_SRV = None

def free_voice(text, out, vname):
    """FREE MODE voice: OmniVoice on the CPU with a fixed reference per character (auto/assets/voices/free)."""
    name = FREE_VOICES.get(vname, "narrator"); kf = out + ".key"; key = f"free:{name}|{text}"
    if os.path.exists(out) and os.path.exists(kf) and open(kf, encoding="utf-8").read() == key: return
    if not os.path.exists(FREE_PY):
        raise SystemExit(f"free voice: {FREE_PY} missing - install it (see FREE_MODE.md), never fall back to a paid voice")
    global _FREE_SRV
    wav = os.path.abspath(out[:-4] + ".free.wav")
    if _FREE_SRV is None or _FREE_SRV.poll() is not None:  # start the free voice once per render (model stays loaded)
        _FREE_SRV = subprocess.Popen([FREE_PY, "-I", os.path.join(AUTO, "tools", "free_voice.py"), "--serve"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        while (l := _FREE_SRV.stdout.readline()) and not l.startswith("READY"): pass  # skip any library chatter
        if not l: raise SystemExit("free voice could not start")
    _FREE_SRV.stdin.write(json.dumps({"text": text, "out": wav, "voice": name, "instruct": FREE_DESIGN.get(name, "male, low pitch")},
                                     ensure_ascii=False) + "\n"); _FREE_SRV.stdin.flush()
    while (r := _FREE_SRV.stdout.readline()) and not r.startswith(("OK", "ERR")): pass
    if not r.startswith("OK") or not os.path.exists(wav): raise SystemExit("free voice failed: " + r[:300])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-ar", "44100", "-ac", "1", "-b:a", "128k", out], check=True)
    os.remove(wav); open(kf, "w", encoding="utf-8").write(key); log("  free voice", name, text[:40])

def free_stt(path):
    """FREE MODE speech check: faster-whisper on the CPU (auto/tools/stt_check.py). Returns the heard Urdu text."""
    r = subprocess.run([FREE_PY, "-I", os.path.join(AUTO, "tools", "stt_check.py"), os.path.abspath(path)], capture_output=True, text=True)
    if r.returncode != 0: raise SystemExit("free speech check failed: " + (r.stderr or "")[-300:])
    return r.stdout.split(":", 1)[-1].strip()

def free_image(prompt, out, aspect="9:16"):
    """FREE MODE picture: sd-turbo on the CPU (places and objects; it cannot keep a real face)."""
    if not os.path.exists(FREE_PY): return False
    r = subprocess.run([FREE_PY, "-I", os.path.join(AUTO, "tools", "free_image.py"), prompt, os.path.abspath(out), aspect],
                       capture_output=True, text=True)
    ok = r.returncode == 0 and os.path.exists(out); log("  free image" if ok else "  free image failed", os.path.basename(out)); return ok

def voice(text, out, vname, speed=1.0, stability=0.45, style=0.35):
    """ElevenLabs Urdu voice (real human-like); edge-tts only if ElevenLabs fails."""
    # VOICE LOCK (user 2026-12-17, final, after hearing samples): "B, Perfume P002 wali awaaz aur yahi talaffuz, saare channels
    # ki sab videos mein, baar baar nahi bolunga" = Laksh X0Kc6dUd5Kws5uwEyOnL. Every engine (cinema, kahani, trader, wafa,
    # seerat) goes through here, so any other voice in a script (Amjid, Kamran, Saira, character voices ...) is replaced.
    # Change ONLY if the user himself asks.
    # TALAFFUZ FIXES for EVERY video (user 2026-12-29: "Free ka talaffuz sahi karo ... sab mein ye talaffuz sahi rakhna"):
    # with the nukta (फ़्री / फ़्रि) Laksh says "phari"; without it (फ्री) he says a clean "free".
    text = text.replace("फ़्री", "फ्री").replace("फ़्रि", "फ्रि").replace("फ़्री", "फ्री")
    # SABAQ (user 2027-01-02: "sabaq ko sabka bolta hai"): with the nukta (सबक़: / सबक़ के लिए) Laksh says "sabka" / "sab-baks";
    # सबक without the nukta comes out "sa-bak" in every test take. The words are in talaffuz_dict.json "voice_fix" (all voices).
    for a, b in VOICE_FIX.items(): text = text.replace(a, b)
    vid = CAST.get(vname, LOCKED_VOICE)
    if library.FREE_MODE and not library.PAID_VOICE: return free_voice(text, out, vname)
    key = f"{vid}|{speed}|{text}"; kf = out + ".key"  # a cached line is reused only for the same voice, speed and text
    if os.path.exists(out) and (not os.path.exists(kf) or open(kf, encoding="utf-8").read() == key): return
    for old in (out, out[:-4] + ".fit.mp3", out + ".pitched"):
        if os.path.exists(old): os.remove(old)
    open(kf, "w", encoding="utf-8").write(key)
    s, b = xi("POST", f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", {"text": text, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": stability, "similarity_boost": 0.8, "style": style, "speed": speed}})
    if s == 200: open(out, "wb").write(b); return
    if b"quota_exceeded" in b[:400]:  # VOICE LOCK: never swap in another voice because credits ran out (2026-12-24)
        for f in (out, kf):
            if os.path.exists(f): os.remove(f)
        raise SystemExit("voice failed: ElevenLabs credits finished (quota_exceeded) - no other voice is used; top up and re-run")
    log("  voice failed", s, b[:200], "-> edge-tts fallback")
    import asyncio, certifi
    if os.path.exists("/root/.ccr/ca-bundle.crt"): certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
    import edge_tts
    job = lambda: asyncio.run(edge_tts.Communicate(text, "ur-PK-AsadNeural", rate="+8%", proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(out))
    import threading; th = threading.Thread(target=job); th.start(); th.join()  # works even inside a running event loop
    if not os.path.exists(out): raise RuntimeError("edge-tts fallback failed")

VOCAL = {"nasheed"}  # voice-only tracks (no instruments)

def music(name, total):
    d = os.path.join(AUTO, "assets", "music"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{name}.mp3")
    if not os.path.exists(f):
        if not library.can_spend(library.EST["/v1/music"]):
            have = sorted(x for x in os.listdir(d) if x.endswith(".mp3") and x[:-4] not in VOCAL)
            if have: log("  music: daily budget reached, reusing", have[0]); return os.path.join(d, have[0])
        s, b = xi("POST", "/v1/music?output_format=mp3_44100_128", {"prompt": MUSIC.get(name, name), "music_length_ms": 100000,
                  "force_instrumental": name not in VOCAL})
        if s != 200: log("  music failed", s, b[:200]); return None
        open(f, "wb").write(b); log("  music generated", name)
    return f

EARSHOT = os.environ.get("EARSHOT_BIN", "/tmp/claude-0/s/466858583335/scratchpad/es-venv/bin/earshot")

def earshot_sfx(prompt):
    """Free sound effect made on the CPU by Earshot (github.com/Leonxlnx/earshot, MIT; user OK 2026-12-25).
    Returns None when Earshot is missing or only guesses (then the old ways are tried)."""
    if not os.path.exists(EARSHOT): return None
    d = os.path.join(AUTO, "assets", "sfx", "earshot"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{slug(prompt)}.mp3")
    if os.path.exists(f): return f
    try:
        r = subprocess.run([EARSHOT, "make", prompt, "-o", f], capture_output=True, text=True, timeout=300)
    except Exception as e:
        log("  earshot failed", e); return None
    if r.returncode != 0 or "the pick is a guess" in r.stdout or not os.path.exists(f):
        if os.path.exists(f): os.remove(f)
        log("  earshot has no good match:", prompt[:50]); return None
    log("  sfx earshot (free):", r.stdout.splitlines()[0][:90] if r.stdout else prompt[:40]); return f

def sfx(prompt, seconds):
    d = os.path.join(AUTO, "assets", "sfx"); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{slug(prompt)}.mp3")
    if not os.path.exists(f):
        e = earshot_sfx(prompt)
        if e: return e
        if os.environ.get("SFX_NO_XI") == "1":  # free sounds only: reuse the nearest old one, never pay
            sc, near = library.best_sfx(prompt)
            return near if near and sc >= 0.2 else None
        sc, near = library.best_sfx(prompt)  # a sound with nearly the same meaning is reused, not made again
        if near and sc >= SFX_REUSE: log(f"  sfx reused ({sc:.2f})", os.path.basename(near)); return near
        if not library.can_spend(library.EST["/v1/sound-generation"]):
            log("  sfx: daily ElevenLabs budget reached", f"-> nearest ({sc:.2f})" if near and sc >= 0.2 else "-> none")
            return near if near and sc >= 0.2 else None
        s, b = xi("POST", "/v1/sound-generation", {"text": prompt, "duration_seconds": min(30, max(4, round(seconds))),
                  "prompt_influence": 0.5})
        if s != 200:
            log("  sfx failed", s, b[:200])
            if near and sc >= 0.2: log(f"  sfx nearest used ({sc:.2f})", os.path.basename(near)); return near
            return None
        open(f, "wb").write(b); library.remember_sfx(prompt, f); log("  sfx generated", prompt[:40])
    return f

def veo(img, prompt, out, seconds):
    if os.path.exists(out): return True
    if library.CURRENT_GROUP not in VEO_GROUPS:
        log(f"  veo off for {library.CURRENT_GROUP} (credit saving 2026-12-22, VEO_GROUPS={','.join(VEO_GROUPS)}) -> free motion"); return False
    secs = min(VEO_SECS, 4 if seconds <= 4.6 else 6 if seconds <= 6.6 else 8)
    if not library.can_spend(606 * secs):
        log(f"  veo skipped: daily ElevenLabs budget ({library.spent_today()} of {library.DAILY_BUDGET} spent) -> free motion"); return False
    jpg = out[:-4] + "_start.jpg"; Image.open(img).convert("RGB").save(jpg, quality=92)
    s, b = xi("POST", "/v1/flows/video", {"model_id": "veo-3.1-fast-generate-001",
              "prompt": prompt + " Photorealistic, cinematic, natural subtle movement, smooth.",
              "negative_prompt": "text, watermark, prophet, angel, wings, halo, glowing face, distorted faces, extra limbs",
              "duration_secs": secs, "aspect_ratio": "9:16", "resolution": "720p", "generate_audio": False,
              "start_frame": {"type": "inline_base64", "content_base64": base64.b64encode(open(jpg, "rb").read()).decode(), "mime_type": "image/jpeg"}})
    if s != 200: log("  veo failed", s, b[:200]); return False
    return json.loads(b)["id"]


# ---------------------------------------------------------------- visuals
rng = random.Random(11)
PARTS = [(rng.random(), rng.random(), rng.uniform(1.5, 4.5), rng.uniform(0, 6.28), rng.uniform(.4, 1.4)) for _ in range(140)]
VIGNETTE = None

def vignette():
    global VIGNETTE
    if VIGNETTE is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
        a = np.clip((r - .55) * 1.3, 0, 1) ** 1.6 * 200
        v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a.astype(np.uint8); VIGNETTE = Image.fromarray(v, "RGBA")
    return VIGNETTE

def fx_layer(kind, t):
    if kind in (None, "none"): return None
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, ph, sp in PARTS:
        if kind == "dust":
            xx = (x * W + 25 * math.sin(t * .5 + ph)) % W; yy = (y * H - 18 * sp * t) % H
            a = int(110 * (.5 + .5 * math.sin(t * 1.5 + ph))); d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 225, 170, a))
        elif kind == "embers":
            xx = (x * W + 40 * math.sin(t + ph)) % W; yy = (y * H - 120 * sp * t) % H
            a = int(200 * (.4 + .6 * math.sin(t * 3 + ph) ** 2)); d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 140 + int(60 * sp) % 100, 40, a))
        elif kind == "sand":
            xx = (x * W + 260 * sp * t) % W; yy = (y * H + 10 * math.sin(t * 2 + ph)) % H
            d.line((xx, yy, xx + 18 * sp, yy + 2), fill=(240, 205, 150, 90), width=2)
        elif kind == "rain":
            xx = (x * W - 60 * t) % W; yy = (y * H + 1400 * sp * t) % H
            d.line((xx, yy, xx - 6, yy + 40), fill=(210, 220, 235, 120), width=2)
        elif kind == "stars" and y < .5:
            a = int(220 * (.3 + .7 * (.5 + .5 * math.sin(t * 2.5 + ph * 3)))); rr = r * .6
            d.ellipse((x * W - rr, y * H - rr, x * W + rr, y * H + rr), fill=(255, 250, 230, a))
    if kind == "light":
        a = int(70 + 40 * math.sin(t * 1.7) + 20 * math.sin(t * 5.3))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((W * .1, H * .05, W * .9, H * .55), fill=(255, 210, 140, a))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))
    return lay

def ease(p): return p * p * (3 - 2 * p)

def still_frames(img_path, n, move):
    im = Image.open(img_path).convert("RGB"); iw, ih = im.size
    s = max(W / iw, H / ih) * 1.18; base = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS); bw, bh = base.size
    k0 = min(bw / W, bh / H) / 1.18  # window scale at zoom 1
    for k in range(n):
        p = ease(k / max(1, n - 1)); z = {"in": 1 + .14 * p, "out": 1.14 - .14 * p}.get(move, 1.06)
        cw, ch = W * k0 / z, H * k0 / z
        cx, cy = bw / 2, bh / 2; mx, my = (bw - cw) / 2 * .9, (bh - ch) / 2 * .9
        if move == "left": cx += mx * (1 - 2 * p)
        elif move == "right": cx -= mx * (1 - 2 * p)
        elif move == "up": cy += my * (1 - 2 * p)
        elif move == "down": cy -= my * (1 - 2 * p)
        yield base.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

def video_frames(clip, n, scene_dur):
    cd = dur(clip); speed = min(1.6, max(1.0, scene_dur / max(.1, cd)))  # stretch at most 60% (4 s Veo clips), then hold
    p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-i", clip, "-vf",
                          f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setpts={speed:.4f}*PTS,fps={FPS}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last, held = Image.new("RGB", (W, H)), 0
    for k in range(n):
        raw = p.stdout.read(W * H * 3) if not held else b""
        if len(raw) == W * H * 3: last = Image.frombuffer("RGB", (W, H), raw).copy(); yield last; continue
        held += 1; z = 1 + .0025 * held  # held last frame keeps a slow push-in so it never looks frozen
        cw, ch = W / z, H / z; yield last.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    p.kill(); p.stdout.close(); p.wait()

def sticker(kind, t):
    """Small animated FOLLOW / LIKE pill (pop in, hold, fade)."""
    if t < 0 or t > 2.6: return None
    sc = min(1, t / .25) * (1 + .12 * math.sin(min(1, t / .25) * math.pi)); a = 1 if t < 2.2 else max(0, (2.6 - t) / .4)
    w0, h0 = 300, 96; w1, h1 = int(w0 * sc), int(h0 * sc)
    if w1 < 4: return None
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.new("RGBA", (w0, h0), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle((0, 0, w0 - 1, h0 - 1), 48, fill=(220, 30, 45, 235), outline=(255, 255, 255, 230), width=4)
    f = ImageFont.truetype(DEJ, 44); txt = "FOLLOW" if kind == "follow" else "LIKE"
    d.text(((w0 - d.textlength(txt, font=f)) / 2, 20), txt, font=f, fill=(255, 255, 255))
    g = g.resize((w1, h1), Image.BILINEAR)
    if a < 1: arr = np.array(g); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); g = Image.fromarray(arr)
    lay.alpha_composite(g, ((W - w1) // 2, int(H * .62) - h1 // 2)); return lay

def fitF(text, size, maxw=1000):
    """Largest font size <= size at which text fits in maxw px (long outro names were cut at the edges)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while size > 48 and d.textlength(text, font=F(size)) > maxw: size -= 4
    return F(size)

def static_overlay(ep, kind, sc):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    fe = ImageFont.truetype(DEJ, 30); t = ep.get("handle", "@mushtarieneki")
    d.text(((W - d.textlength(t, font=fe)) / 2, H - 120), t, font=fe, fill=(255, 255, 255, 150))
    if kind == "outro":
        dark = Image.new("RGBA", (W, H), (0, 0, 0, 120)); lay = Image.alpha_composite(dark, lay)
        ctext(lay, 560, sc.get("big1", ""), F(96), fill=(255, 235, 200)); ctext(lay, 740, sc.get("big2", ""), fitF(sc.get("big2", ""), 104), fill=(255, 160, 70))
        ctext(lay, 1060, sc.get("line", ""), F(56), fill=GOLD); ctext(lay, 1160, "فالو ضرور کریں", F(50))
    return lay

def title_overlay(ep, t):
    """Small title in the top area during the hook scene, fades out by 4 s."""
    a = min(1, t / .5) * (1 if t < 3.5 else max(0, (4.2 - t) / .7))
    if a <= 0 or not ep.get("title"): return None
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ctext(lay, 150, f"{ep['title']} {ep.get('subtitle', '')}".strip(), F(74), fill=GOLD)
    ctext(lay, 290, f"{ep.get('series', 'قصص الانبیاء')} · {ep.get('part', '')}", F(46), fill=(255, 245, 225))
    arr = np.array(lay); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); return Image.fromarray(arr)

def sub_chunks(text, n=5):
    w = text.split(); out = [" ".join(w[i:i + n]) for i in range(0, len(w), n)]
    if len(out) > 1 and len(out[-1].split()) <= 2 and len(out[-2]) + len(out[-1]) <= 34: last = out.pop(); out[-1] += " " + last
    return out

def subtitle_layer(sc, t, d):
    """Roman Urdu subtitle (optional, ep "subs": true): ~5-word chunks timed by word count over the line."""
    txt = sc.get("roman", "").replace("ﷺ", "(SAW)")  # the Latin subtitle font has no ﷺ glyph
    if not txt: return None
    ch = sub_chunks(txt); words = [len(c.split()) for c in ch]; talk = max(.5, d - GAP); acc = 0
    for c, wn in zip(ch, words):
        acc += wn / sum(words) * talk
        if t <= acc: break
    hl = {h.lower() for h in sc.get("hl", [])}
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    size = 62
    while size > 36:
        f = ImageFont.truetype(DEJ, size)
        if dd.textlength(c, font=f) <= 980: break
        size -= 2
    x = (W - dd.textlength(c, font=f)) / 2; y = int(H * .70)
    for wd_ in c.split(" "):
        key = re.sub(r"[^a-z0-9]", "", wd_.lower())
        col = (255, 214, 64) if key and key in hl else (255, 255, 255)
        dd.text((x, y), wd_, font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
        x += dd.textlength(wd_ + " ", font=f)
    return lay

def render_scene(job):
    ep, i, kind, sc, src, is_clip, d, out = job
    n = int(round(d * FPS)); frames = video_frames(src, n, d) if is_clip else still_frames(src, n, sc.get("move", "in"))
    stat = static_overlay(ep, kind, sc); vig = vignette()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    st = sc.get("sticker")
    for k, fr in enumerate(frames):
        t = k / FPS; img = fr.convert("RGBA")
        fx = fx_layer(sc.get("fx", "dust"), t)
        if fx: img.alpha_composite(fx)
        img.alpha_composite(vig)
        if i == 0:
            to = title_overlay(ep, t)
            if to: img.alpha_composite(to)
        if st:
            s = sticker(st, t - .6)
            if s: img.alpha_composite(s)
        if ep.get("subs"):
            sl = subtitle_layer(sc, t, d)
            if sl: img.alpha_composite(sl)
        img.alpha_composite(stat)
        fade = min(1, t / .25, (d - t) / .25) if i else min(1, (d - t) / .25)
        if fade < 1: img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, max(0, fade))
        ff.stdin.write(img.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait(); return out


# ---------------------------------------------------------------- main
def main(epf, outf):
    ensure_fonts()
    ep = json.load(open(epf, encoding="utf-8"))
    library.CURRENT_GROUP = library.group_of(epf, ep)  # Neki-first Gemini budget (user 2026-12-21)
    eid = ep.get("id") or os.path.basename(epf).split("-")[0]
    wd = os.path.join(AUTO, "cache", eid); os.makedirs(wd, exist_ok=True)
    items = [("scene", s) for s in ep["scenes"]] + [("outro", ep["outro"])]
    veo_scenes = [k for k, s in enumerate(ep["scenes"]) if s.get("veo") and not s.get("shadow")][:MAX_VEO]  # never animate a shadow scene
    if len([s for s in ep["scenes"] if s.get("veo")]) > MAX_VEO: log(f"NOTE: only the first {MAX_VEO} 'veo' scenes are animated (credit rule)")

    # 1. voice (drives timing)
    for k, (_, s) in enumerate(items):  # a scene may have its own "voice" (dialogue of an ordinary character, never a prophet)
        if not s.get("text"):  # music-only scene (lifestyle edits): silence for "dur" seconds
            vf = os.path.join(wd, f"v{k}.mp3")
            if not os.path.exists(vf):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(s.get("dur", 3.0) - GAP),
                                "-c:a", "libmp3lame", "-b:a", "128k", vf], check=True)
            continue
        voice(spoken(s), os.path.join(wd, f"v{k}.mp3"), s.get("voice", ep.get("voice", "amjid")), speed=ep.get("voice_speed", 1.15))
    lo, hi = ep.get("length", [80, 88])  # viral reels use a shorter range, e.g. [35, 50]
    vfiles = fit_voices([os.path.join(wd, f"v{k}.mp3") for k in range(len(items))], hi - 1.5, GAP)
    durs = [dur(f) + GAP for f in vfiles]
    total = sum(durs); log(f"narration {total:.1f}s")

    # 2. images (Gemini key, character refs for consistency)
    refs = character_refs(ep); grp = library.group_of(epf, ep)
    used = set(); priv = bool(ep.get("private"))  # "private": true = family faces: never take from or add to the shared picture library
    for k, s in enumerate(ep["scenes"]):
        r = [refs[c] for c in s.get("chars", []) if c in refs]
        keep = " Keep each person's face, clothes and look exactly as in the reference image(s)." if r else ""
        sh = bool(s.get("shadow")); out = os.path.join(wd, f"i{k}.png"); fresh = not os.path.exists(out)
        if fresh and not priv:  # reuse a picture already paid for (same scene, or "reuse_img") before making a new one
            src = library.find_image(s, grp)
            if not src:  # user 2026-12-18: reuse any saved picture that fits, on every page ("reuse": false forces a new one)
                src = pick_similar(s["img"], library.similar_candidates(s, grp, used))
                if src: log("  similar picture reused (checked by Gemini)", os.path.basename(src))
            if src: library.restore(src, out); fresh = False; used.add(os.path.basename(src)); log("  image reused", os.path.basename(src))
        try: make_image(f"{s['img']}{keep} {ep.get('look', LOOK)} {GUARD_SHADOW if sh else GUARD}", out, r, check=True, shadow=sh)
        except SystemExit as e:  # user 2026-12-20 ("jo tasveerein hain unse banao"): Gemini credit empty -> build from saved pictures
            if priv or not fresh or not str(e).startswith("image failed"): raise
            c = library.similar_candidates(s, grp, used, k=1, floor=0.1)
            if not c and not library.gemini_can_spend("image"):  # user 2026-12-21: no video stops for the budget
                global MUST_SPEND
                MUST_SPEND = True; log(f"  budget over, but scene {k} needs its own picture: making it anyway (hard cap ${library.GEMINI_HARD_USD:.2f})")
                try: make_image(f"{s['img']}{keep} {ep.get('look', LOOK)} {GUARD_SHADOW if sh else GUARD}", out, r, check=True, shadow=sh)
                except SystemExit: pass
                finally: MUST_SPEND = False
                if os.path.exists(out): library.add_image(out, s["img"], grp, sh, s.get("chars"), f"{eid}/i{k}"); continue
            if not c: raise SystemExit(f"{e} - Gemini is down and no saved picture fits scene {k} (characters/shadow scenes are never "
                                       f"guessed): pick one by eye with \"reuse_img\" (python3 auto/library.py img <words>)")
            library.restore(c[0][0], out); fresh = False; used.add(os.path.basename(c[0][0]))
            log("  OFFLINE reuse (Gemini down), check this frame:", k, os.path.basename(c[0][0]))
        if fresh and not priv: library.add_image(out, s["img"], grp, sh, s.get("chars"), f"{eid}/i{k}")
    outro_src = ep["outro"].get("img_from_scene", len(ep["scenes"]) - 1)

    # 3. Veo clips for the key scenes (in parallel on ElevenLabs)
    pend = {}
    for k in veo_scenes:
        c = os.path.join(wd, f"c{k}.mp4")
        if os.path.exists(c): continue
        g = veo(os.path.join(wd, f"i{k}.png"), ep["scenes"][k]["veo"], c, durs[k])
        if g and g is not True: pend[k] = g
    for k, g in pend.items():
        j = wait_flow("video", g)
        if j.get("status") == "completed": urllib.request.urlretrieve(j["content_url"], os.path.join(wd, f"c{k}.mp4")); log("  veo", k, "ok")
        else: log("  veo", k, "FAILED -> free motion", j.get("status"))

    # 4. render scenes
    jobs = []
    for k, (kind, s) in enumerate(items):
        ci = k if kind == "scene" else outro_src
        clip = os.path.join(wd, f"c{ci}.mp4"); is_clip = kind == "scene" and os.path.exists(clip)
        if kind == "outro": s = dict(s, fx=s.get("fx", "dust"), move="out")
        jobs.append((ep, k, kind, s, clip if is_clip else os.path.join(wd, f"i{ci}.png"), is_clip, durs[k], os.path.join(wd, f"p{k}.mp4")))
    with Pool(min(4, os.cpu_count() or 2)) as pool: parts = pool.map(render_scene, jobs)
    lst = os.path.join(wd, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(wd, "v.mp4")], check=True)

    # 5. audio: voice + ducked music + scene sound effects
    ins, fl, starts, t0 = [], [], [], 0.0
    for k, d in enumerate(durs):
        ins += ["-i", vfiles[k]]
        fl.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d:.4f},asetpts=PTS-STARTPTS[a{k}]")
        starts.append(t0); t0 += d
    n = len(durs)
    fl.append("".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,asplit=2[voice][key]")
    mix = ["[voice]"]
    mf = music(ep.get("music", "suspense"), total)
    idx = n
    if mf:
        ins += ["-stream_loop", "-1", "-i", mf]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={ep.get('music_volume', 0.15)},"
                  f"afade=t=in:d=1.5,afade=t=out:st={total - 2.5:.3f}:d=2.5[mus];"
                  f"[mus][key]sidechaincompress=threshold=0.015:ratio={ep.get('duck_ratio', 12)}:attack=15:release=600[duck]")
        mix.append("[duck]"); idx += 1
    else: fl.append("[key]anullsink")
    for k, (kind, s) in enumerate(items):
        if not s.get("sfx"): continue
        f = sfx(s["sfx"], durs[k] + 1)
        if not f: continue
        ins += ["-i", f]; d = durs[k]
        fl.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d:.3f},volume={ep.get('sfx_volume', 0.3)},"
                  f"afade=t=in:d=0.4,afade=t=out:st={max(0, d - 0.6):.3f}:d=0.6,adelay={int(starts[k] * 1000)}|{int(starts[k] * 1000)}[s{k}]")
        mix.append(f"[s{k}]"); idx += 1
    fl.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[a]",
                    "-c:a", "aac", "-b:a", "160k", os.path.join(wd, "a.m4a")], check=True)
    os.makedirs(os.path.dirname(os.path.abspath(outf)), exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(wd, "v.mp4"), "-i", os.path.join(wd, "a.m4a"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M", "-c:a", "copy", "-shortest", "-movflags", "+faststart", outf], check=True)
    L = dur(outf)
    log(f"OK {outf} {L:.1f}s  veo_scenes={veo_scenes}  {'LENGTH OK' if lo <= L <= hi else f'LENGTH OUTSIDE {lo}-{hi} s: add/trim a line'}")
    if CREDITS_LOG:
        log("ElevenLabs calls:", ", ".join(f"{p}:{s}" + (f"({c})" if c else "") for p, s, c in CREDITS_LOG if s))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
