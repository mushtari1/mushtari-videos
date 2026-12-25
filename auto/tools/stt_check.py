"""FREE speech check (no ElevenLabs credits): faster-whisper on the CPU (FREE MODE, user 2026-12-25).
Run with the OmniVoice venv python:  <venv>/bin/python -I auto/tools/stt_check.py file1.mp3 [file2 ...]
Prints what each file says (Urdu), so misread lines can be reworded before posting."""
import os, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get("STT_MODEL", "small"), device="cpu", compute_type="int8")
import librosa  # decode here (the installed PyAV is newer than faster-whisper expects)
for f in sys.argv[1:]:
    segs, _ = m.transcribe(librosa.load(f, sr=16000, mono=True)[0], language="ur", beam_size=3)
    print(os.path.basename(f) + ":", " ".join(s.text.strip() for s in segs), flush=True)
