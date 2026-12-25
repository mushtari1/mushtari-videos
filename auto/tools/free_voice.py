"""Free Urdu voice on the CPU: OmniVoice (k2-fsa/OmniVoice, from VoiceStudio). User OK 2026-12-25:
"Haan muft awaaz lagao Sabaq aur picture wali videos mein".
Run with the OmniVoice venv python:  <venv>/bin/python -I auto/tools/free_voice.py jobs.json
jobs.json = [{"text": "...", "out": "/abs/v0.wav", "voice": "narrator"}, ...]
Each "voice" is a fixed reference in auto/assets/voices/free/<voice>.wav + .txt, so every line keeps the same voice.
A voice that has no reference yet is designed once from "instruct" and saved as its reference."""
import json, os, sys
os.environ.setdefault("HF_HUB_OFFLINE", "1"); os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import soundfile as sf, torch
from omnivoice.models.omnivoice import OmniVoice
VD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "voices", "free")
torch.set_num_threads(os.cpu_count() or 4)
m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float16)

def run(j):
    name = j.get("voice", "narrator"); ref = os.path.join(VD, name + ".wav"); reft = os.path.join(VD, name + ".txt")
    kw = dict(text=j["text"], language=j.get("language", "ur"), speed=j.get("speed", 1.0))
    if os.path.exists(ref): kw.update(ref_audio=ref, ref_text=open(reft, encoding="utf-8").read())
    else: kw.update(instruct=j.get("instruct", "male, low pitch"))
    a = m.generate(**kw)[0]; sf.write(j["out"], a, m.sampling_rate)
    if not os.path.exists(ref): sf.write(ref, a, m.sampling_rate); open(reft, "w", encoding="utf-8").write(j["text"])
    print("OK", name, j["out"], flush=True)

if sys.argv[1] == "--serve":  # one job (JSON) per stdin line; the model stays loaded (used by cinema_engine.free_voice)
    print("READY", flush=True)
    for line in sys.stdin:
        try: run(json.loads(line))
        except Exception as e: print("ERR", repr(e)[:300], flush=True)
else:
    for j in json.load(open(sys.argv[1], encoding="utf-8")): run(j)
