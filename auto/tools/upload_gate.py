"""UPLOAD GATE (user 2026-12-28: "video banne ke baad recheck ho ... phir upload ho").
Every task runs this BEFORE any upload/post of a video (Instagram, YouTube, Facebook, stories of a new video):
  python3 auto/tools/upload_gate.py <video.mp4> [<script.json>]
It looks for auto/recheck/<video>.json. If it is missing, or the mp4 changed since (sha256), it runs the RECHECK ENGINE
(auto/tools/recheck.py) now. Prints "GATE: OK" (exit 0, followed by one COVER reminder line) -> post; "GATE: BLOCKED ..." (exit 1) -> do NOT post,
fix and re-render, or tell the user what failed. Never post a video whose gate is BLOCKED."""
import glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from recheck import record_path, sha  # noqa: E402  (recheck imports faster_whisper only inside words_check)

def whisper_python():
    cands = [os.environ.get("RECHECK_PY", "")] + sorted(glob.glob("/tmp/claude-0/s/*/scratchpad/ov-venv/bin/python")) + [sys.executable]
    for p in cands:
        if p and os.path.exists(p) and subprocess.run([p, "-I", "-c", "import faster_whisper, librosa"], capture_output=True).returncode == 0:
            return p
    return None

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    mp4 = sys.argv[1]
    if not os.path.exists(mp4): print(f"GATE: BLOCKED (file nahi mili: {mp4})"); sys.exit(1)
    rp = record_path(mp4); rec = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else None
    if rec and rec.get("sha256") == sha(mp4):
        print(f"recheck record: {os.path.basename(rp)} ({rec.get('checked_at')})")
    else:
        py = whisper_python()
        if not py:
            print("GATE: BLOCKED (faster-whisper nahi mila: pip install faster-whisper librosa, ya RECHECK_PY set karein)"); sys.exit(1)
        print("recheck chal raha hai (pehli dafa ya video badli hai)...", flush=True)
        subprocess.run([py, "-I", os.path.join(HERE, "recheck.py")] + sys.argv[1:])
        rec = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else None
        if not rec or rec.get("sha256") != sha(mp4): print("GATE: BLOCKED (recheck pura nahi hua)"); sys.exit(1)
    if rec.get("pass"):
        print("GATE: OK" + (f" ({rec['note']})" if rec.get("note") else "") + (f", alfaaz {rec['word_score']:.0%} sahi" if "word_score" in rec else ""))
        print("COVER (mandatory): run auto/tools/reel_cover.py ... --badge auto --yt (retry once, then --fallback), pass cover_url, then youtube_update_video_thumbnail (see SCHEDULE.md COVER)"); sys.exit(0)
    print("GATE: BLOCKED: " + " | ".join(rec.get("problems", []))); sys.exit(1)

if __name__ == "__main__": main()
