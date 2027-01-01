# Family Mini Movies (Mushtari Cartoons)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


User's request, 2026-12-20: "1 bar bas shaam 7 baje".
One family mini movie a day, about 7 PM PKT, on all three Mushtari Cartoons accounts.

## What a movie is
- An original story about a Pakistani family. Ideas from the user:
  - Abbu's hard work.
  - Ammi's effort.
  - Respecting parents.
  - Staying away from bad deeds and bad company.
  - Honesty.
- Never copy another channel's story, design, naat or voice.
- Length 90–120 s (the user wants 1.5–2 min), about 20–23 scenes. Put `"max_len": 118, "min_len": 90` in the script, or the engine squeezes the voice to 87.5 s.
- Brand on the end card is Latin ("Mushtari Cartoons"): the engine now draws it in Poppins (F001's end card showed boxes).
- Style: 3D cartoon stills in `auto/kahani_engine.py`, the same as F001.
  - Copy the format of `auto/family/F001-abbu-ki-chappal.json`.
  - brand "Mushtari Cartoons", handle "@mushtaricartoon", follow "Family movies • follow karein".
- Characters: reuse `f_abbu`, `f_ammi`, `f_hamza`, `f_sara` and `f_dost` (kahani char library) so the family looks the same every day. New invented characters are fine.
- Every woman and girl has her hair fully covered by a dupatta. Write that into every img prompt where she appears.
- Voice: Laksh only (VOICE LOCK).
- Music: our own `nasheed`, music_volume about 0.32. Never someone else's naat or song.

## Truth rules
- The ending lesson is one Quran ayah with its exact reference, or a Sahih Bukhari/Muslim hadith.
  - Read the hadith text first. No invented hadith.
- Arabic is never voiced by TTS. Show it in the caption only; voice the Urdu meaning.
- Never depict prophets, Sahaba, angels or the Prophet's family. No real person's likeness, no logos.
- No "bell dabayein" / "notification on karein".

## Render (render-only task, ~4:09 PM PKT)
1. Plan: `auto/family_plan.json`.
   - If an episode is already `rendered`, stop.
   - Otherwise take the first `todo` and write `auto/family/<id>-<slug>.json`.
2. Budget check: run `python3 auto/library.py budget`.
   - One movie costs about 2,400 credits.
   - If the movie would push today's ElevenLabs spend above 16,000, stop and tell the user.
   - Above 11,000, no Veo and no new sfx. Gemini cap $1.50 a day: a movie needs ~20 new pictures (~$2), so reuse the family's saved cartoon frames from `auto/cache/kahani/F*/` where a scene fits (copy to the new i<k>.png before rendering).
3. Render:
   `python3 auto/kahani_engine.py auto/family/<id>-<slug>.json cartoons/family/<id>-<slug>.mp4`
   Wait until it finishes.
4. Check the result:
   - 8 frames: faces consistent, dupatta on, no text glitches.
   - STT-check a few voice lines.
   - Duration is 90–120 s.
5. Make the story JPEG `cartoons/family/<id>-story.jpg` (a strong frame).
6. Mark the episode `rendered`, then commit and push. Never post in this task.

## Post (~6:56 PM PKT)
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series ghar-ki-kahaniyan --title "<hook, 2-3 lines, *key line*>" --badge "Family Movie · <n>" --out covers/cartoons/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Check Windsor `get_action_history` first, so nothing is posted twice.
Public URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/cartoons/family/<id>-<slug>.mp4`

**YouTube 214801**
- upload_video: public, made_for_kids FALSE (user's choice for family movies), category 1.
- Title: `<Title> | Family Mini Movie #shorts`
- Description: short story line, lesson + reference, "Subscribe aur share karein".

**Facebook 1544190658774018**
- Video longer than 90 s: `facebook_organic_create_video_post`.
- 90 s or less: `facebook_organic_create_reel`.

**Instagram 17841467610315623**
1. `create_video_post` with share_to_feed true.
2. A first comment with a question for the family.
3. `create_story` with the story JPEG.

**If something goes wrong**
- If an IG call times out, verify with get_data (media_id, timestamp, media_caption) before any retry. Never repost.
- If one account fails, still post the others and tell the user.
- If the safety classifier blocks a call, do not work around it. Tell the user what is waiting for their OK.

**Afterwards**
- Mark the episode `posted` with the date and the yt/fb/ig ids. Commit and push.
- Only one family movie a day. If one is already `posted` with today's PKT date, stop.
