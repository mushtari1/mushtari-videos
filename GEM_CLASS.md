# Mushtari Gems: PATHAR CLASS series (user 2026-12-28)

User: "aisi diamond ki class start karo, 10 kiston tak le jao, farq kis tarike se maloom karein … phir Ruby, phir Feroza, phir Yellow Sapphire, phir Emerald … har 2 din baad ek post … daily wali chalegi … Urdu mein honi chahiye … talaffuz sahi, Laksh ki awaaz mein. Pehle ek diamond class ka sample do, OK karun to phir har 2 din baad upload."

- Inspiration only (user's 4 sample reels from another jeweller): original look, script, drawings. Never copy their text, logos or layout.
- Engine: `cd auto && python3 gem_class.py gem_class/<id>.json ../gems/class/<id>.mp4` (all pictures drawn, 0 picture credits; Laksh voice; saved "calm" music).
- Every class: 35-70 s, Urdu screen text (English terms in Latin), one idea, ends with a question; the next class opens with its answer.
- Facts from GIA / IGI and 2+ sources (list them in "sources"). No prices, no fate/health/money claims.
- RECHECK: `python3 auto/tools/upload_gate.py gems/class/<id>.mp4 auto/gem_class/<id>.json` must say GATE: OK.
- Posting (only after the user approves the sample, auto/gem_class_plan.json "approved": true): every 2nd day on Gems Instagram 17841415252777362 + Gems YouTube 222732 (made_for_kids false, category 26). It does not count for the daily "Aaj ka Pathar" guard.

## 3D heera + TALAFFUZ ENGINE (user 2026-12-28: "heere ki picture 3D look, realistic" + "talaffuz ka engine lagao")
- Diamond pictures are REAL 3D renders (original, our own): `auto/tools/diamond3d.py` (Blender bpy, Cycles CPU, free) makes a
  57-facet round brilliant (IOR 2.417, real dispersion/fire, studio lights). Frames in gems/class/assets/diamond3d/*.webp:
  top_000..047 (turntable loop), top_inc_* (with inclusions for the loupe), side_000 (profile). Colour D..M = 2D grade (`yellow()`).
  For a new stone (ruby, feroza, pukhraj, emerald) add a variant to diamond3d.py (colour/absorption, cut) and render its frames.
  bpy venv: `python3 -m venv <scratch>/bpy-venv && <scratch>/bpy-venv/bin/pip install bpy`.
- Every scene needs `bol`: the line in DEVANAGARI written for Urdu sounds (nukta ख़ ग़ ज़ फ़ क़), Laksh reads it far better than Urdu
  script (Urdu script gave हेरा, कलास, खलरेती). `say` stays Urdu (screen + gate). Words of auto/talaffuz_dict.json must be in bol.
- After the voice, `auto/tools/talaffuz.py` LISTENS to every line (Whisper small, then medium) and matches each word with the bol;
  key words (हीरा, क्लास, कैरेट ...) need 80%. Wrong line = new take, max 3, best kept; still wrong = render BLOCKED (fix the bol
  spelling, e.g. क्लैरिटी -> क्लेरिटी). Report: auto/talaffuz/<id>.json. Voice is never sped up for length (length limit 80 s).
