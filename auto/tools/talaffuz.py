"""TALAFFUZ ENGINE (user 2026-12-28: "talaffuz ka koi engine lagao ke bilkul check kar ke tareeqe se daale").

Laksh (ElevenLabs) reads Urdu script badly (heard: हेरा for हीरा, कलास, खलरेती for Clarity, ज़ुडी for ज़रूरी).
So every voiced line is given to the voice as a Devanagari "bol" written for URDU sounds (nukta: ख़ ग़ ज़ फ़ क़),
and after the voice is made, this engine LISTENS to the take (Whisper small, then medium for doubtful lines, in
Hindi) and matches every word against the bol. A wrong word = the line is made again (up to 3 takes), best take kept.

Run with the whisper venv:  <ov-venv>/bin/python -I auto/tools/talaffuz.py <jobs.json> <result.json>
jobs.json = [{"mp3": path, "bol": "देवनागरी लाइन", "key": ["हीरा", ...]}]
The dict's global 'key' list is merged into every job's key list. Every line with सबक is also heard in Urdu (SABAQ WRONG unless
the listener hears سبق / سبک; user 2027-01-02).
"""
import sys, json, re, subprocess, difflib, os

NUKTA = "\u093c"
MAP = {"ँ": "ं", "ॉ": "ो", "ऑ": "ओ", "ी": "ि", "ू": "ु", "ई": "इ", "ऊ": "उ", "ौ": "ो", "ै": "े", "ऐ": "ए", "औ": "ओ",
       "ण": "न", "ष": "श", "ढ": "ड", "्": "", "ऋ": "रि", "ृ": "रि"}
LETTERS = {"A": "ए", "B": "बी", "C": "सी", "D": "डी", "E": "ई", "F": "एफ", "G": "जी", "H": "एच", "I": "आई", "J": "जे", "K": "के",
           "L": "एल", "M": "एम", "N": "एन", "O": "ओ", "P": "पी", "Q": "क्यू", "R": "आर", "S": "एस", "T": "टी", "U": "यू", "V": "वी",
           "W": "डब्ल्यू", "X": "एक्स", "Y": "वाई", "Z": "ज़ेड"}
DEVA = re.compile(r"[\u0900-\u097F]+")

def norm(w):
    w = w.replace(NUKTA, "")
    w = "".join(MAP.get(ch, ch) for ch in w)
    return "".join(DEVA.findall(w))

# Whisper often writes numbers as digits and English words in Latin letters ("100 points"): read them back as Devanagari
NUM = {"0": "ज़ीरो", "1": "एक", "2": "दो", "3": "तीन", "4": "चार", "5": "पाँच", "6": "छे", "7": "सात", "8": "आठ", "9": "नौ", "10": "दस",
       "11": "ग्यारह", "12": "बारह", "13": "तेरह", "14": "चौदह", "15": "पंद्रह", "16": "सोलह", "17": "सत्रह", "18": "अठारह", "19": "उन्नीस",
       "20": "बीस", "25": "पच्चीस", "30": "तीस", "40": "चालीस", "50": "पचास", "60": "साठ", "70": "सत्तर", "75": "पचहत्तर", "80": "अस्सी",
       "90": "नब्बे", "100": "सौ", "200": "दो सौ", "300": "तीन सौ", "500": "पाँच सौ", "1000": "हज़ार", "6.5": "साढ़े छे", "0.2": "ज़ीरो पॉइंट दो"}
EN = {"points": "पॉइंट्स", "point": "पॉइंट", "carat": "कैरेट", "carats": "कैरेट", "carrot": "कैरेट", "karat": "कैरेट", "decimal": "डेसिमल",
      "decimals": "डेसिमल", "class": "क्लास", "clarity": "क्लेरिटी", "colour": "कलर", "color": "कलर", "cut": "कट", "lab": "लैब",
      "report": "रिपोर्ट", "comment": "कमेंट", "series": "सीरीज़", "whatsapp": "व्हाट्सऐप", "milligram": "मिलीग्राम", "millimeter": "मिलीमीटर",
      "millimetre": "मिलीमीटर", "mm": "मिलीमीटर", "gram": "ग्राम", "diamond": "डायमंड", "gems": "जेम्स", "jeweller": "ज्वेलर",
      "dot": "डॉट", "com": "कॉम", "visit": "विज़िट", "of": "ऑफ़", "one": "वन", "excellent": "एक्सीलेंट", "loupe": "लूप"}
try:
    _d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "talaffuz_dict.json"), encoding="utf-8"))
    EN.update({k.lower(): v for k, v in _d.get("heard_latin", {}).items()})
except Exception:
    _d = {}
GLOBAL_KEY = _d.get("key", [])  # merged into EVERY job's key list: these words are always checked strictly (80%)
SABAQ_OK = _d.get("sabaq", {}).get("heard_ok", ["سبق", "سبک"])

def sabaq_count(bol):
    """how many times the line says sabaq (सबक / सबक़, not सबका)"""
    return sum(1 for w in words_of(bol) if w == "सबक")

def sabaq_heard(models, mp3):
    """SABAQ CHECK (user 2027-01-02: "sabaq ko sabka bolta hai"): the Hindi listener writes सबक even for a "sabka" take, so the
    line is heard again in URDU: a right take is heard سبق / سبک, a wrong one سبکا, سب کا, سبکہ, سب بگز, سپکان ..."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = models.transcribe(a, language="ur", beam_size=5, vad_filter=False)
    h = " ".join(s.text.strip() for s in segs)
    return h, sum(1 for w in re.split(r"[\s,،۔?!:;\"'()\-–—…]+", h) if w in SABAQ_OK)

# any whole number Whisper writes as digits (years like 2005, 1,200): Hindustani words (user 2026-12-29, Money Files)
_N99 = ("एक दो तीन चार पाँच छे सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस "
        "छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस "
        "चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ "
        "तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी "
        "इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे "
        "अट्ठानवे निन्यानवे").split()
assert len(_N99) == 99
def num_words(n):
    if n == 0: return "ज़ीरो"
    out = []
    for size, name in ((10**7, "करोड़"), (10**5, "लाख"), (1000, "हज़ार"), (100, "सौ")):
        if n >= size:
            q, n = divmod(n, size); out += [num_words(q), name]
    if n: out.append(_N99[n - 1])
    return " ".join(out)

def words_of(text):
    out = []
    for tok in re.split(r"[\s,،।?!:;\"'()\-–—…]+", text):
        tok = tok.strip(".")
        if not tok: continue
        if tok in NUM:
            out += [norm(x) for x in NUM[tok].split()]; continue
        if re.fullmatch(r"\d{1,3}(,\d{2,3})+|\d{1,9}", tok):
            out += [norm(x) for x in num_words(int(tok.replace(",", ""))).split()]; continue
        if tok.lower() in EN:
            out += [norm(x) for x in EN[tok.lower()].split()]; continue
        if re.fullmatch(r"[A-Z]{2,5}", tok):  # GIA -> जी आई ए
            out += [norm(LETTERS[c]) for c in tok]; continue
        n = norm(tok)
        if n: out.append(n)
    return out

def sim(e, h):
    if not h: return 0.0
    best = difflib.SequenceMatcher(None, e, h).ratio()
    if len(h) > len(e) + 1:  # two words heard as one (अच्छी तराश -> अच्छित्राश)
        for L in (len(e) - 1, len(e), len(e) + 1):
            for s in range(0, len(h) - L + 1):
                best = max(best, difflib.SequenceMatcher(None, e, h[s:s + L]).ratio())
    return best

def score(bol, heard, key=()):
    E, H = words_of(bol), words_of(heard)
    keyn = {norm(k) for k in key}
    res = []
    for i, e in enumerate(E):
        c = int(round(i / max(1, len(E)) * len(H)))
        cands = []
        for j in range(max(0, c - 5), min(len(H), c + 6)):
            cands.append(H[j])
            if j + 1 < len(H): cands.append(H[j] + H[j + 1])
        s = max([sim(e, h) for h in cands] or [0.0])
        lim = 0.8 if e in keyn else 0.55
        res.append({"word": e, "sim": round(s, 2), "bad": len(e) >= 2 and s < lim})
    tot = sum(r["sim"] for r in res) / max(1, len(res))
    return round(tot, 3), [r for r in res if r["bad"]]

def listen(models, mp3):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = models.transcribe(a, language="hi", beam_size=5, vad_filter=False)
    return " ".join(s.text.strip() for s in segs)

def main(jobsf, outf):
    from faster_whisper import WhisperModel
    jobs = json.load(open(jobsf, encoding="utf-8"))
    small = WhisperModel("small", device="cpu", compute_type="int8"); med = None
    out = []
    for j in jobs:
        j["key"] = list(dict.fromkeys(list(j.get("key", [])) + GLOBAL_KEY))
        heard = listen(small, j["mp3"]); sc, bad = score(j["bol"], heard, j.get("key", []))
        r = {"mp3": j["mp3"], "heard": heard, "score": sc, "bad": bad, "listener": "small"}
        if bad or sc < 0.8:  # second, stronger listener before calling it a real fault
            med = med or WhisperModel("medium", device="cpu", compute_type="int8")
            h2 = listen(med, j["mp3"]); s2, b2 = score(j["bol"], h2, j.get("key", []))
            badw = {b["word"] for b in bad} & {b["word"] for b in b2}  # wrong only if BOTH listeners heard it wrong
            r.update(heard2=h2, score=max(sc, s2), bad=[b for b in b2 if b["word"] in badw], listener="small+medium")
        need = sabaq_count(j["bol"])
        if need:  # SABAQ WRONG = not heard as sa-bak by the small AND the medium Urdu listener -> the take is remade
            hu, got = sabaq_heard(small, j["mp3"])
            if got < need:
                med = med or WhisperModel("medium", device="cpu", compute_type="int8"); hu2, got2 = sabaq_heard(med, j["mp3"])
                hu, got = (hu2, got2) if got2 >= got else (hu, got)
            r["heard_ur"] = hu
            if got < need:
                r["bad"] = [b for b in r["bad"] if b["word"] != "सबक"] + [{"word": "सबक", "sim": 0.0, "bad": True, "why": "SABAQ WRONG"}]
                print(f"SABAQ WRONG {os.path.basename(j['mp3'])}: heard '{hu[:60]}'", flush=True)
        r["ok"] = not r["bad"] and r["score"] >= 0.8
        out.append(r); print(("OK  " if r["ok"] else "BAD ") + f"{r['score']:.2f} {os.path.basename(j['mp3'])} " +
                             " ".join(f"{b['word']}={b['sim']}" for b in r["bad"]), flush=True)
    json.dump(out, open(outf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
