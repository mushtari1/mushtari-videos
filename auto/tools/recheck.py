"""RECHECK ENGINE (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho").
Runs on the FINAL mp4 (what people will hear), free (faster-whisper on the CPU):
  1. Tech: video + audio streams, length, loudness, long silent gaps.
  2. Every word: the whole sound track is transcribed and lined up word by word with the script
     (scenes / lines / outro / ashaar "text"), so a missing, extra or misspoken word shows up with its line.
  3. Banned words (auto/recheck_rules.json "banned"), e.g. "qist" in a drama.
Result: auto/recheck/<video path>.json with the mp4's sha256 and pass true/false. auto/tools/upload_gate.py reads it.
Run with the OmniVoice venv python (or any python that has faster_whisper + librosa):
  <venv>/bin/python -I auto/tools/recheck.py <final.mp4> [<script.json>]
Exit 0 = PASS, 1 = FAIL (listen to the flagged lines, add a Devanagari "say" or reword, re-render, run again).
Whisper itself mishears some names: add those to recheck_rules.json "heard_ok" instead of lowering the limits."""
import difflib, hashlib, json, os, re, subprocess, sys, tempfile, time
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
RULES = json.load(open(os.path.join(REPO, "auto", "recheck_rules.json"), encoding="utf-8"))
LINE_MIN = float(os.environ.get("RECHECK_LINE_MIN", RULES.get("line_min", 0.75)))   # share of a line's words heard right
TOTAL_MIN = float(os.environ.get("RECHECK_TOTAL_MIN", RULES.get("total_min", 0.85)))  # share of all words heard right
WORD_NEAR = float(RULES.get("word_near", 0.6))  # spelling likeness that still counts as the same word
FOLD = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ه": "ہ", "ة": "ہ", "ۃ": "ہ", "أ": "ا", "إ": "ا", "آ": "ا", "ٹ": "ت", "ڈ": "د", "ڑ": "ر",
                      "ص": "س", "ث": "س", "ذ": "ز", "ض": "ز", "ظ": "ز", "ط": "ت", "ح": "ہ", "ھ": "", "ں": "ن", "ۓ": "ے", "ئ": "ی", "ؤ": "و",
                      "ع": "ا", "ق": "ک", "غ": "گ", "خ": "ک", "ے": "ی"})
def norm(t):
    t = re.sub(r"[\u064B-\u0652\u0670\u200c\u200d\u0640]", "", t.translate(FOLD))  # zer/zabar/pesh go away, the word stays whole
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]|_", " ", t)).strip()
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def record_path(mp4):
    rel = os.path.relpath(os.path.abspath(mp4), REPO)
    return os.path.join(REPO, "auto", "recheck", rel.replace(os.sep, "__") + ".json")

def find_script(mp4):
    """auto/**/<same name>.json, else the json whose id is the video's first part (AC01-... -> AC01.json)."""
    stem = os.path.splitext(os.path.basename(mp4))[0]; first = stem.split("-")[0]; hits = []
    for root, dirs, files in os.walk(os.path.join(REPO, "auto")):
        dirs[:] = [d for d in dirs if d not in ("cache", "clips", "recheck", "__pycache__")]
        for f in files:
            if f == stem + ".json": return os.path.join(root, f)
            if f.endswith(".json") and (f[:-5] == first or f.startswith(first + "-")): hits.append(os.path.join(root, f))
    return hits[0] if len(hits) == 1 else None

def lines_of(ep):
    items = (ep.get("scenes") or ep.get("lines") or []) + ([ep["outro"]] if isinstance(ep.get("outro"), dict) else [])
    out = []
    for s in items + ep.get("ashaar", []):
        if isinstance(s, dict):
            for t in (s.get("text") or s.get("say"), s.get("m1"), s.get("m2")):
                if t and not s.get("silent"): out.append(t)
    return out

def tech(mp4):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4], capture_output=True, text=True).stdout or "{}")
    kinds = [s.get("codec_type") for s in info.get("streams", [])]; dur = float(info.get("format", {}).get("duration", 0) or 0)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    r = {"duration": round(dur, 1), "video": "video" in kinds, "audio": "audio" in kinds, "size": f"{v.get('width')}x{v.get('height')}",
         "mb": round(os.path.getsize(mp4) / 1e6, 1), "problems": []}
    if not r["video"]: r["problems"].append("video stream nahi hai")
    if not r["audio"]: r["problems"].append("awaaz (audio stream) nahi hai"); return r
    if dur < 3: r["problems"].append(f"video sirf {dur:.1f} s ki hai")
    if r["mb"] > 100: r["problems"].append(f"file {r['mb']} MB hai (100 MB se zyada)")
    err = subprocess.run(["ffmpeg", "-v", "info", "-i", mp4, "-vn", "-af", "volumedetect,silencedetect=n=-45dB:d=4", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.search(r"mean_volume: (-?[\d.]+) dB", err); r["mean_db"] = float(m.group(1)) if m else None
    if r["mean_db"] is not None and r["mean_db"] < -40: r["problems"].append(f"awaaz bohat dheemi hai ({r['mean_db']} dB)")
    gaps = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", err)]
    r["silent_gaps"] = [f"{e - d:.1f}-{e:.1f}s" for e, d in gaps]
    long_gaps = [g for g, (e, d) in zip(r["silent_gaps"], gaps) if d >= float(RULES.get("max_silence", 6)) and e < dur - 1]
    if long_gaps: r["problems"].append("lambi khamoshi: " + ", ".join(long_gaps))
    return r

U99 = ("صفر ایک دو تین چار پانچ چھ سات آٹھ نو دس گیارہ بارہ تیرہ چودہ پندرہ سولہ سترہ اٹھارہ انیس بیس اکیس بائیس تئیس چوبیس پچیس "
       "چھبیس ستائیس اٹھائیس انتیس تیس اکتیس بتیس تینتیس چونتیس پینتیس چھتیس سینتیس اڑتیس انتالیس چالیس اکتالیس بیالیس تینتالیس چوالیس "
       "پینتالیس چھیالیس سینتالیس اڑتالیس انچاس پچاس اکیاون باون ترپن چون پچپن چھپن ستاون اٹھاون انسٹھ ساٹھ اکسٹھ باسٹھ تریسٹھ چونسٹھ "
       "پینسٹھ چھیاسٹھ سڑسٹھ اڑسٹھ انہتر ستر اکہتر بہتر تہتر چوہتر پچھتر چھہتر ستتر اٹھہتر اناسی اسی اکیاسی بیاسی تراسی چوراسی پچاسی "
       "چھیاسی ستاسی اٹھاسی نواسی نوے اکیانوے بانوے ترانوے چورانوے پچانوے چھیانوے ستانوے اٹھانوے ننانوے").split()
def num_words(n):
    """Urdu words for a number as a speaker says it (years 1100-1999 as 'انیس سو چوہتر')."""
    if n < 100: return U99[n]
    if 1100 <= n <= 1999 and n % 100: return f"{U99[n // 100]} سو {U99[n % 100]}"
    out = []
    for size, word in ((10**9, "ارب"), (10**7, "کروڑ"), (10**5, "لاکھ"), (1000, "ہزار"), (100, "سو")):
        if n >= size: out.append(f"{num_words(n // size)} {word}"); n %= size
    if n: out.append(U99[n])
    return " ".join(out)
def words_for_digits(text):
    text = re.sub(r"(?<=\d)[,،٬](?=\d{3})", "", text)
    text = text.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    return re.sub(r"\d+", lambda d: num_words(int(d.group(0))) if len(d.group(0)) < 13 else d.group(0), text)

def listen_sherpa(mp4, stt_model, mdir):
    """Same OpenAI Whisper model (small/medium), run by sherpa-onnx from its GitHub release, for sessions where
    huggingface.co is blocked. Set SHERPA_WHISPER_DIR to the folder holding sherpa-onnx-whisper-<model>/."""
    import sherpa_onnx, librosa, numpy as np
    d = os.path.join(mdir, f"sherpa-onnx-whisper-{stt_model}")
    if not os.path.isdir(d): raise RuntimeError(f"sherpa model missing: {d}")
    pick = lambda n: next(os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(n))
    rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=pick("encoder.int8.onnx"), decoder=pick("decoder.int8.onnx"),
                                                     tokens=pick("tokens.txt"), language=RULES.get("language", "ur"), task="transcribe", num_threads=os.cpu_count() or 2)
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    y = librosa.load(wav, sr=16000, mono=True)[0]; os.remove(wav)
    out, step = [], 16000 * 22  # pieces (cut at the quietest point near the edge) keep greedy Whisper from looping
    i = 0
    while i < len(y):
        j = min(len(y), i + step)
        if j < len(y):
            win = y[j - 16000 * 3:j]; e = np.convolve(win ** 2, np.ones(1600), "same"); j = j - 16000 * 3 + int(np.argmin(e))
        s = rec.create_stream()
        for k, v in (("max_tokens_per_second", "20"), ("max_context_tokens", "440")):
            s.set_option(k, v)
        s.accept_waveform(16000, y[i:j]); rec.decode_stream(s); out.append(s.result.text.strip()); i = j
    return words_for_digits(" ".join(out))

def listen(mp4, stt_model):
    if os.environ.get("SHERPA_WHISPER_DIR"): return listen_sherpa(mp4, stt_model, os.environ["SHERPA_WHISPER_DIR"])
    from faster_whisper import WhisperModel
    import librosa
    wav = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    m = WhisperModel(stt_model, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(librosa.load(wav, sr=16000, mono=True)[0], language=RULES.get("language", "ur"), beam_size=3, vad_filter=False)
    heard = " ".join(x.text.strip() for x in segs); os.remove(wav)
    return words_for_digits(heard)

def words_check(texts, heard_raw):
    ok_heard = {norm(w) for w in RULES.get("heard_ok", [])}
    sw, owner = [], []  # script words and the line each belongs to
    latin = {k.lower(): norm(v) for k, v in RULES.get("latin_urdu", {}).items()}  # English words written in Latin letters in the script: Whisper writes them in Urdu letters
    for i, t in enumerate(texts):
        for w in norm(t).split(): sw.append(latin.get(w.lower(), w)); owner.append(i)
    hw = norm(heard_raw).split()
    good = [0] * len(sw); issues = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, hw, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i1, i2): good[k] = 1
            continue
        a, b = sw[i1:i2], hw[j1:j2]; i = j = 0
        near = lambda x, y: x == y or x in ok_heard or y in ok_heard or difflib.SequenceMatcher(None, x, y).ratio() >= WORD_NEAR
        while i < len(a):  # walk the changed block: near spellings, two words heard as one, one word heard as two
            if j < len(b) and near(a[i], b[j]): good[i1 + i] = 1; i += 1; j += 1
            elif j < len(b) and i + 1 < len(a) and near(a[i] + a[i + 1], b[j]): good[i1 + i] = good[i1 + i + 1] = 1; i += 2; j += 1
            elif j + 1 < len(b) and near(a[i], b[j] + b[j + 1]): good[i1 + i] = 1; i += 1; j += 2
            elif a[i] in ok_heard: good[i1 + i] = 1; i += 1
            else:
                issues.append({"line": owner[i1 + i], "script": a[i], "heard": b[j] if j < len(b) else "(nahi suna)"}); i += 1
                if j < len(b) and len(b) - j >= len(a) - i + 1: j += 1
        extra = " ".join(x for x in b[j:] if x not in ok_heard)
        if extra and len(b) - j > 1: issues.append({"line": owner[min(i2, len(owner) - 1)] if owner else 0, "script": "(script mein nahi)", "heard": extra})
    per_line = []
    for i, t in enumerate(texts):
        idx = [k for k, o in enumerate(owner) if o == i]
        sc = sum(good[k] for k in idx) / len(idx) if idx else 1.0
        per_line.append({"line": i, "score": round(sc, 2), "text": t, "words": [f"{x['script']} -> {x['heard']}" for x in issues if x["line"] == i]})
    total = sum(good) / len(good) if good else 0.0
    return heard_raw, per_line, round(total, 3), issues

def main():
    mp4 = sys.argv[1]; script = sys.argv[2] if len(sys.argv) > 2 else find_script(mp4)
    t0 = time.time(); res = {"video": os.path.relpath(os.path.abspath(mp4), REPO), "sha256": sha(mp4), "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                             "script": os.path.relpath(script, REPO) if script else None, "problems": []}
    res["tech"] = tech(mp4); res["problems"] += res["tech"]["problems"]
    print(f"RECHECK {res['video']}  ({res['tech']['duration']} s, {res['tech']['size']}, {res['tech']['mb']} MB)")
    texts = lines_of(json.load(open(script, encoding="utf-8"))) if script else []
    all_text = " ".join(texts)
    for bad, why in RULES.get("banned", {}).items():
        if bad in all_text: res["problems"].append(f"mana lafz script mein: {bad} ({why})")
    if res["tech"]["audio"] and texts:
        models = [os.environ["STT_MODEL"]] if os.environ.get("STT_MODEL") else RULES.get("stt_models", ["small", "medium"])
        heard = listen(mp4, models[0]); _, per_line, total, _ = words_check(texts, heard); res["heard"] = {models[0]: heard}
        for extra_model in models[1:]:  # second listener only when the first one doubts something
            if all(l["score"] >= LINE_MIN for l in per_line) and total >= TOTAL_MIN: break
            print(f"doosra sunne wala ({extra_model}) bhi sun raha hai...", flush=True)
            h2 = listen(mp4, extra_model); res["heard"][extra_model] = h2; _, pl2, _, _ = words_check(texts, h2)
            per_line = [b if b["score"] > a["score"] else a for a, b in zip(per_line, pl2)]
        nw = [max(1, len(norm(t).split())) for t in texts]
        total = round(sum(l["score"] * n for l, n in zip(per_line, nw)) / sum(nw), 3) if nw else 0.0
        heard = " ".join(res["heard"].values()); res.update(word_score=total, lines=per_line)
        for bad, why in RULES.get("banned", {}).items():
            if norm(bad) and norm(bad) in norm(heard).split(): res["problems"].append(f"mana lafz awaaz mein suna: {bad} ({why})")
        weak = [l for l in per_line if l["score"] < LINE_MIN]
        for l in per_line:
            tag = "CHECK" if l["score"] < LINE_MIN else "ok   "
            print(f"{tag} {l['line']:2d} {l['score']:.2f} | {l['text'][:80]}" + (f"\n        alfaaz: {'; '.join(l['words'])}" if l["words"] else ""))
        print(f"words heard right: {total:.0%} (limit {TOTAL_MIN:.0%}), lines under {LINE_MIN:.0%}: {len(weak)}")
        if weak: res["problems"].append(f"{len(weak)} line(s) ka talaffuz ghalat ya lafz ghaib: " + ", ".join(str(l['line']) for l in weak))
        if total < TOTAL_MIN: res["problems"].append(f"sirf {total:.0%} alfaaz sahi sune gaye")
    elif not texts:
        res["note"] = "script nahi mili: sirf tech check hua, alfaaz check nahi hue"
        print("NOTE:", res["note"])
    res["pass"] = not res["problems"]; res["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(record_path(mp4)), exist_ok=True)
    json.dump(res, open(record_path(mp4), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for p in res["problems"]: print("  PROBLEM:", p)
    print("RECHECK: PASS" if res["pass"] else "RECHECK: FAIL (upload band)", f"-> {os.path.relpath(record_path(mp4), REPO)}")
    sys.exit(0 if res["pass"] else 1)

if __name__ == "__main__": main()
