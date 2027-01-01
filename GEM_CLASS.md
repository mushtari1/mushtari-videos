# Mushtari Gems: PATHAR CLASS series (user 2026-12-28)

User: "aisi diamond ki class start karo, 10 kiston tak le jao, farq kis tarike se maloom karein … phir Ruby, phir Feroza, phir Yellow Sapphire, phir Emerald … har 2 din baad ek post … daily wali chalegi … Urdu mein honi chahiye … talaffuz sahi, Laksh ki awaaz mein. Pehle ek diamond class ka sample do, OK karun to phir har 2 din baad upload."

- Inspiration only (user's 4 sample reels from another jeweller): original look, script, drawings. Never copy their text, logos or layout.
- Engine: `cd auto && python3 gem_class.py gem_class/<id>.json ../gems/class/<id>.mp4` (all pictures drawn, 0 picture credits; Laksh voice; saved "calm" music).
- Every class: 35-70 s, Urdu screen text (English terms in Latin), one idea, ends with a question; the next class opens with its answer.
- Facts from GIA / IGI and 2+ sources (list them in "sources"). No prices, no fate/health/money claims.
- RECHECK: `python3 auto/tools/upload_gate.py gems/class/<id>.mp4 auto/gem_class/<id>.json` must say GATE: OK.
- Posting (only after the user approves the sample, auto/gem_class_plan.json "approved": true): every 2nd day on Gems Instagram 17841415252777362 + Gems YouTube 222732 (made_for_kids false, category 26). It does not count for the daily "Aaj ka Pathar" guard.

## POSTING (APPROVED by the user 2026-12-29 PKT: "Ha theek hai, har 2 din baad lagao")
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series gems-class --title "<hook, 2-3 lines, *key line*>" --badge "Heera Class · <n>" --out covers/gems/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Scheduled task "Pathar Class" every day 10:47 PM PKT (it decides itself which day is a posting day):
- POSTING DAY = no class posted yesterday or today (PKT). Take the first `rendered` class: upload_gate GATE: OK, raw URL 200,
  get_action_history (IG 17841415252777362 + YT 222732, never twice), Instagram reel (share_to_feed true, user_tags afrozmerchant +
  mushtariperfume), caption: line 1 = the class hook/question (<= 10 words), "Heera Class <n>" + 3-4 short points of the class,
  the class question ("Jawab agli class mein, follow karein"), WhatsApp 0325-1556666, mushtarigemjewller.com, no prices, 5 hashtags
  (#HeeraClass #MushtariGems #diamond + 2 that fit). First comment = the class question only. Story: post_story.py <mp4> gems.
  YouTube: title "Heera Class <n>: <topic> | Diamond Urdu #shorts" (<= 100 chars), description = caption, public, made_for_kids false,
  category 26. Mark posted (posted_date, ig_media_id, ig_first_comment_id, ig_story_id, yt_video_id).
- HOLD: a class with "hold": true waits for the user's OK (shown to him first); never post it, skip to nothing (no other class jumps ahead).
- OFF DAY (a class was posted yesterday): if no class is `rendered`, write + render the next `todo` class (research GIA/IGI + 2 sources,
  answer the previous question first, Devanagari bol, talaffuz engine, gate OK), mark it `rendered`, commit + push. Never post on an off day.
- After HC10: Yaqoot (Ruby) class series, then Feroza, Pukhraj, Zamurrad (add 3D variants first).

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
