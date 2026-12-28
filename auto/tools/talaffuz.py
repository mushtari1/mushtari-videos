"""TALAFFUZ ENGINE (user 2026-12-28: "talaffuz ka koi engine lagao ke bilkul check kar ke tareeqe se daale").

Laksh (ElevenLabs) reads Urdu script badly (heard: हेरा for हीरा, कलास, खलरेती for Clarity, ज़ुडी for ज़रूरी).
So every voiced line is given to the voice as a Devanagari "bol" written for URDU sounds (nukta: ख़ ग़ ज़ फ़ क़),
and after the voice is made, this engine LISTENS to the take (Whisper small, then medium for doubtful lines, in
Hindi) and matches every word against the bol. A wrong word = the line is made again (up to 3 takes), best take kept.

Run with the whisper venv:  <ov-venv>/bin/python -I auto/tools/talaffuz.py <jobs.json> <result.json>
jobs.json = [{"mp3": path, "bol": "देवनागरी लाइन", "key": ["हीरा", ...]}]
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

def words_of(text):
    out = []
    for tok in re.split(r"[\s,،.।?!:;\"'()\-–—…]+", text):
        if not tok: continue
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
        heard = listen(small, j["mp3"]); sc, bad = score(j["bol"], heard, j.get("key", []))
        r = {"mp3": j["mp3"], "heard": heard, "score": sc, "bad": bad, "listener": "small"}
        if bad or sc < 0.8:  # second, stronger listener before calling it a real fault
            med = med or WhisperModel("medium", device="cpu", compute_type="int8")
            h2 = listen(med, j["mp3"]); s2, b2 = score(j["bol"], h2, j.get("key", []))
            badw = {b["word"] for b in bad} & {b["word"] for b in b2}  # wrong only if BOTH listeners heard it wrong
            r.update(heard2=h2, score=max(sc, s2), bad=[b for b in b2 if b["word"] in badw], listener="small+medium")
        r["ok"] = not r["bad"] and r["score"] >= 0.8
        out.append(r); print(("OK  " if r["ok"] else "BAD ") + f"{r['score']:.2f} {os.path.basename(j['mp3'])} " +
                             " ".join(f"{b['word']}={b['sim']}" for b in r["bad"]), flush=True)
    json.dump(out, open(outf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
