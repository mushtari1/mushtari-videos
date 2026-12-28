# FREE MODE (since 2026-12-25)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User: "Haan sab muft banao", "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana",
"puri film ki tarah… voice over mujhe nahi chahiye… peeche thoda music ho achhe tarike se".

**While FREE MODE is on (default, `FREE_MODE` env not "0"), no video may spend ElevenLabs credits or Gemini money.**
The code enforces it (`auto/library.py` FREE_MODE, `cinema_engine.xi` blocks every paid ElevenLabs POST, Gemini budget = 0).
Turn it off only if the user himself asks (`FREE_MODE=0`).

| Part | Free tool |
|---|---|
| Voices | OmniVoice (from VoiceStudio), `auto/tools/free_voice.py`; one fixed reference per character in `auto/assets/voices/free/` (narrator = Laksh's place) |
| Sound effects | Earshot, `cinema_engine.earshot_sfx` (paid sound effects are blocked; no match = nearest saved sound) |
| Music | saved tracks in `auto/assets/music/` only |
| Pictures | saved pictures first (`same`, library reuse); new places/objects by sd-turbo `auto/tools/free_image.py`. It cannot keep a real face: character scenes reuse saved pictures. Shadow (prophet) pictures are never drawn free: reuse saved ones only. |
| Motion | saved moving clips (e.g. `auto/cache/MKW01/c*.mp4`, mirrored/reversed for variety) and the engine's free camera motion. No Veo. |
| Speech check | `auto/tools/stt_check.py` (faster-whisper), NOT ElevenLabs scribe |

## PAID VOICE (user 2026-12-25, final)
"Saari videos ki awaazein 11 Lab se le lo (Laksh, jo pehle thi), baaki sab free."
- `PAID_VOICE` is on by default (env PAID_VOICE=0 turns it off). With FREE_MODE on, the ONLY paid call allowed is ElevenLabs
  text-to-speech: Laksh on every channel, and the drama cast voices (CAST in cinema_engine.py) for Mitti Ka Wada.
- Everything else stays free: pictures (saved / sd-turbo), no Veo, saved music, Earshot SFX, no Gemini, free speech check (whisper).
- A voice line already paid for (same voice, speed and text) is reused from cache, never bought twice.

## Install (if the scratchpad was cleared)
```
python3 -m venv /tmp/claude-0/s/466858583335/scratchpad/ov-venv
/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/pip install -q omnivoice diffusers faster-whisper librosa
python3 -m venv /tmp/claude-0/s/466858583335/scratchpad/es-venv
/tmp/claude-0/s/466858583335/scratchpad/es-venv/bin/pip install -q "earshot @ git+https://github.com/Leonxlnx/earshot"
```
Models download from huggingface.co on first use (set `HF_HUB_DISABLE_XET=1`).

## Drama "Mitti Ka Wada" (film style)
Dialogue only: every line is spoken by the character on screen, in the moment. No narration / voice over, no
"main ne…/us raat…" storytelling lines, no spoken CTA (the outro is a silent title card with music). Silent
music+sfx shots between lines are good. Music "suspense" at music_volume 0.2 under the dialogue.
Voices: cast_afroz → narrator, cast_ammi → mkw_ammi, cast_behen (Zoya) → mkw_zoya, cast_chaudhry → mkw_chaudhry,
cast_rauf → mkw_rauf; a new side character gets its own name in `FREE_VOICES`/`FREE_DESIGN` (cinema_engine).
