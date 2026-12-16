# Daily Mushtari Wafa Shayari (runs 6 PM PKT)

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~20,000 credits a day (voice first), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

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
- Format: `{"handle": "@mushtariewafa", "topic": "...", "short": true, "music": "<wafa_piano|wafa_sitar|wafa_strings>", "ashaar": [{"m1": "...", "m2": "...", "bg": "<night|rain|sea|garden|desert|mountain|river|light>"}]}`.
- Video length ~15 seconds (10-20 s max). With 2 ashaar keep misre short so it stays ≤ 20 s; if longer, drop to 1 sher.

## 2. Render
Voice: the ElevenLabs Urdu voice "Amjid" (documentary narrator; wafa_engine.py EL_VOICE = "amjid"), the user's chosen voice for ALL pages (since 2026-12-12 evening). edge-tts is only a fallback. The engine auto-fits speech (C.fit_voices) so the video stays ≤ 20 s, but still keep every misra ≤ 8 words with 2 ashaar, otherwise use 1 sher.
Soft background music plays under the sher (user's request 2026-12-11). Pick `music` to fit the mood (piano = sad/tender, sitar = romantic/ghazal, strings = nostalgic); if left out, the engine rotates. Tracks are reused from auto/assets/music (no new credits).
`cd auto && python3 wafa_engine.py wafa/<file>.json ../wafa/<id>-<slug>.mp4` → length must be 10-20 s (target ~15 s). Check a few frames with `--stills`.

## 3. Publish + post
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
