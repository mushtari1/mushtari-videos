# Daily Mushtari Wafa Shayari (runs 6 PM PKT)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**TREND PICK (user 2026-12-27):** read auto/trend_picks.json first (TREND_AGENT.md); if it has a `wafa` pick for today, use that mood/theme and hook form (the shayari style that got the most reach on FB/IG/YT). Original lines only.


> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.

> **MUSIC + MOTION (user 2026-12-26):** "Wafa ki shayari mein bhi yahi Laksh ki awaaz aur peeche yahi background music, ye achha lagta hai" = the AS007 Sabaq track `nasheed` (auto/assets/music/nasheed.mp3) is now the Wafa default (set "music": "nasheed"). He also wants "thodi si moving image": a short paid image-to-video clip per picture (ElevenLabs flows veo, about 606 credits per second, ~2 x 4 s = ~4,900 credits a day) once ElevenLabs credits are topped up; until then free camera motion.

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

Notify/reply in **Roman Urdu**. Targets: Instagram @mushtariewafa (Windsor 17841473670198525), YouTube Mushtari Wafa channel (Windsor 178209) and Facebook Page Wafa-e-Mushtari (Windsor facebook_organic 107850922254910). Same video on all three. NEVER post to afrozmerchant (17841402361889169) or YouTube 172109 (personal accounts), nor to the Neki/Trader channels.

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core
pip install --break-system-packages -q edge-tts
```
Attach repo `mushtari1/mushtari-videos` (push) with add_repo; clone to /home/claude/mushtari-videos.

**Before posting, read `GROWTH.md` and apply ALL its rules (caption formula, hashtags, first comment, YouTube SEO, hook).**

## 1. Pick / write the episode
`auto/wafa_plan.json`: if an episode has status `rendered`, post it (video at `wafa/<id>-*.mp4`). Otherwise create the next id: pick a topic from `topics_suggested` not used in the last 10 episodes, and write `auto/wafa/<id>-<slug>.json` in the format of `auto/wafa/001-wafa.json`:
- ONE sher (two misre), or at most TWO ashaar (user's rule 2026-12-11: 1-2 sher, ~15 s, never more), in Urdu script, ORIGINAL poetry (never copy or adapt known poets' lines), clean and family-friendly, emotional but not hopeless; may use the takhallus "مشتری" sometimes. Each misra ≤ 9 words.
- Format: `{"handle": "@mushtariewafa", "topic": "...", "short": true, "music": "wafa_cello", "ashaar": [{"m1": "...", "m2": "...", "img": "<English picture prompt>", "fx": "<rain|dust|light|stars|embers|none>", "bg": "<night|rain|sea|...>"}]}`.
- **Music (user 2026-12-21: "background music bilkul bekaar"):** the old piano/sitar/strings tracks sounded cheap and synthetic and are retired; the engine now always uses `wafa_cello` (real piano + solo cello, auto/assets/music/wafa_cello.mp3) at volume 0.26 under the voice, with a much lighter echo on the voice.
- **PICTURE BACKGROUND (user's rule 2026-12-17: "jaisi shayari ho waisi picture"):** every sher MUST have `img`: a short English prompt for a photoreal mood picture that shows the sher's own image/feeling (e.g. a storm sea with a tiny lamp for "toofan mein diya", a person from behind on steps at sunrise for hope, rain on a window for yaad, an empty chair for judai, a mother's hands for maa). Never a clear face (people only from behind, silhouette or far), no text, no logos, nothing romantic-explicit. Pick `fx` to match (rain for sad/rain, light for hope, stars for night, dust otherwise). The engine makes it once with Gemini (no ElevenLabs credits) and keeps it in `auto/assets/wafa_bg/` (commit that folder). Check the picture in `--stills` before posting; if it does not match the sher, change the prompt (delete the old file) and render again. `bg` stays only as a fallback.
- Video length ~15 seconds (10-20 s max). With 2 ashaar keep misre short so it stays ≤ 20 s; if longer, drop to 1 sher.

## 2. Render
Voice: **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`, the same voice as the Afroz Merchant personal page; user's choice for Wafa on 2026-12-17; wafa_engine.py EL_VOICE). Before that Wafa used "Amjid". edge-tts is only a fallback. The engine auto-fits speech (C.fit_voices) so the video stays ≤ 20 s, but still keep every misra ≤ 8 words with 2 ashaar, otherwise use 1 sher.
Soft background music plays under the sher (user's request 2026-12-11). Pick `music` to fit the mood (piano = sad/tender, sitar = romantic/ghazal, strings = nostalgic); if left out, the engine rotates. Tracks are reused from auto/assets/music (no new credits).
`cd auto && python3 wafa_engine.py wafa/<file>.json ../wafa/<id>-<slug>.mp4` → length must be 10-20 s (target ~15 s). Check a few frames with `--stills`.

## 3. Publish + post
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series wafa --title "<hook, 2-3 lines, *key line*>" --badge "Wafa · <n>" --out covers/wafa/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Commit + push (`git -c push.negotiate=true push origin HEAD:main`). URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/wafa/<file>.mp4`
- Instagram: `create_video_post`, account 17841473670198525, share_to_feed true. Caption: the sher in Urdu + Roman Urdu transliteration + "Follow karein @mushtariewafa — roz shaam 6 baje nayi shayari 🤍" + hashtags (#UrduShayari #Shayari #UrduPoetry #SadShayari #MushtariWafa #Poetry #Reels).
- Facebook Page Wafa-e-Mushtari: facebook_organic `create_reel`, account 107850922254910, video_url + the same caption as Instagram (with "Page follow karein" instead of the @ handle), plus #WafaEMushtari. If the video is ≤ 60 s also run `create_video_story` with the same mp4.
- YouTube: `upload_video`, account 178209, public, category 22, made_for_kids false, title "<Topic in Roman Urdu> Shayari | Mushtari Wafa #shorts". On a daily-limit error, skip YouTube and report it.

## 4. Comments
Reply briefly and warmly in Roman Urdu to genuine comments (last 48 h) on Instagram, YouTube and the Facebook Page; hide spam.

## 5. Finish
Mark episode `posted` (date, IG media id, YouTube URL) in wafa_plan.json, commit, push. Send the user a short Roman Urdu summary.

## Story + daily report (added)
- **Instagram Story:** after the Reel is posted, also post a Story on the SAME Instagram account with action `create_story`.
  - If the video is ≤ 60 s: `video_url` = the same mp4 URL.
  - If longer: make a 1080x1920 JPEG of a strong frame (`ffmpeg -ss 3 -i <mp4> -frames:v 1 -q:v 3 <same-folder>/<id>-story.jpg`), commit + push it, and use it as `image_url`.
- **Views report:** before writing the final summary, read yesterday's and today's numbers with Windsor `get_data` (instagram fields: account_name, media_caption, timestamp, media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved; date_preset last_2dT; only this brand's account) and YouTube (fields: video_title, views, likes, comments; account of this brand; date_preset last_7d — YouTube data lags 1-2 days). Include a 2-4 line Roman Urdu performance summary (best reel, views/likes, one tip) in the SendUserMessage.
