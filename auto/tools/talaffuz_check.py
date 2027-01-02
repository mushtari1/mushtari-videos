"""TALAFFUZ CHECK before every upload (user 2026-12-25: "koi video upload karne se pehle talaffuz check karna ke sahi bol raha hai ke nahi").
Free (faster-whisper on the CPU). Compares what each voice line SAYS with the script text and flags the doubtful ones.
Run with the OmniVoice venv python:
  <venv>/bin/python -I auto/tools/talaffuz_check.py <script.json> <cache dir with v<k>.mp3>
  <venv>/bin/python -I auto/tools/talaffuz_check.py <script.json> <final video.mp4>   (engines with no saved lines: Trader, Wafa)
Exit code 1 if a line scores under the limit (default 0.55, env TALAFFUZ_MIN): listen to it, reword (or add a "say" spelling) and re-render.
Whisper itself mishears some words, so a low score means "listen to this line", not always "wrong"."""
import difflib, json, os, re, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel
import librosa
ep = json.load(open(sys.argv[1], encoding="utf-8")); wd = sys.argv[2]; lim = float(os.environ.get("TALAFFUZ_MIN", "0.55"))
items = (ep.get("scenes") or ep.get("lines") or []) + ([ep["outro"]] if isinstance(ep.get("outro"), dict) else [])
FOLD = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ه": "ہ", "ة": "ہ", "ۃ": "ہ", "أ": "ا", "إ": "ا", "آ": "ا", "ٹ": "ت", "ڈ": "د", "ڑ": "ر",
                      "ص": "س", "ث": "س", "ذ": "ز", "ض": "ز", "ظ": "ز", "ط": "ت", "ح": "ہ", "ھ": "", "ں": "ن", "ۓ": "ے", "ئ": "ی", "ؤ": "و"})
def norm(t): return re.sub(r"\s+", " ", re.sub(r"[^\w\s]|[\u064B-\u0652\u0670]", " ", t.translate(FOLD))).strip()
m = WhisperModel(os.environ.get("STT_MODEL", "small"), device="cpu", compute_type="int8"); bad = 0
# SABAQ CHECK (user 2027-01-02: "kaafi videos mein sabaq ko sabka bolta hai ... talaffuz baar baar check kiya karo"): a script
# with سبق / सबक must be heard سبق or سبک as often; سبکا / سب کا / no sabaq at all = "SABAQ WRONG" and exit 1.
SAB_S = re.compile(r"(?<![\w\u0600-\u06FF])سبق(?![\w\u0600-\u06FF])|सबक़?(?![\u0900-\u097F])")
SAB_OK = ("سبق", "سبک")
def sabaq_wrong(script, heard, tag=""):
    need = len(SAB_S.findall(script))
    if not need: return False
    toks = re.split(r"[\s,،۔?!:;\"'()\-–—…]+", heard); got = sum(1 for w in toks if w in SAB_OK)
    if got >= need: return False
    print(f"SABAQ WRONG {tag}: script says sabaq {need}x, heard right {got}x | heard: {heard[:90]}", flush=True); return True
if wd.endswith(".mp4"):  # whole video: the script's lines in order against everything heard
    texts = [t for s in items + ep.get("ashaar", []) if isinstance(s, dict) for t in (s.get("text") or s.get("say"), s.get("m1"), s.get("m2")) if t]
    import subprocess, tempfile; wav = tempfile.mktemp(suffix=".wav")  # take the sound out of the video first
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wd, "-vn", "-ac", "1", "-ar", "16000", wav], check=True)
    segs, _ = m.transcribe(librosa.load(wav, sr=16000, mono=True)[0], language="ur", beam_size=3); os.remove(wav)
    heard = " ".join(x.text.strip() for x in segs); a, b = norm(" ".join(texts)), norm(heard)
    r = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    print(f"script: {' / '.join(texts)}\nheard:  {heard}\nscore {r:.2f}")
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).get_opcodes():
        if op != "equal": print(f"  {op:7s} script: {' '.join(a.split()[i1:i2])} | heard: {' '.join(b.split()[j1:j2])}")
    sw = sabaq_wrong(" ".join(texts), heard, "whole video")
    ok = r >= lim and not sw; print("TALAFFUZ: whole video ok" if ok else "TALAFFUZ: listen to the differences above"); sys.exit(0 if ok else 1)
for k, s in enumerate(items):
    text = (s.get("text") or s.get("say")) if isinstance(s, dict) else None
    f = os.path.join(wd, f"v{k}.mp3")
    if not text or not os.path.exists(f): continue
    segs, _ = m.transcribe(librosa.load(f, sr=16000, mono=True)[0], language="ur", beam_size=3)
    heard = " ".join(x.text.strip() for x in segs)
    r = difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio()
    flag = sabaq_wrong(text, heard, f"line {k}") or r < lim; bad += flag
    print(f"{'CHECK' if flag else 'ok   '} {k:2d} {r:.2f} | script: {text[:70]} | heard: {heard[:70]}", flush=True)
print(f"TALAFFUZ: {bad} line(s) to listen to" if bad else "TALAFFUZ: all lines ok"); sys.exit(1 if bad else 0)
