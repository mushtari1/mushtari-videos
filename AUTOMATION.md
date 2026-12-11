# Daily Islamic Short — Mushtari Neki (runs once daily 4:40 PM PKT — ONE next episode per day)

Targets: YouTube Mushtari Neki channel, Instagram @mushtarieneki, Facebook Page CHALO NEKI KE TARAF.
NEVER post to afrozmerchant (Instagram 17841402361889169) or YouTube 172109 — those are the user's personal accounts.

Read this whole file, then do the steps. Reply/notify in **Roman Urdu**.

## 0. Setup (fresh session every time)
```
apt-get update -q && apt-get install -y -q fonts-noto-core
pip install --break-system-packages -q edge-tts
```
Repo: attach `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos.
Voice: edge-tts `ur-PK-AsadNeural` (needs domain speech.platform.bing.com; engine.py already patches the proxy CA).

**Before posting, read `GROWTH.md` and apply ALL its rules (caption formula, hashtags, first comment, YouTube SEO, hook).**

## 1. Pick the episode
Open `auto/plan.json`. Take the FIRST episode whose status is `rendered` (video already at `islamic/<id>-*.mp4`) or else `todo`.

The plan lists all prophets in **chronological order** (Adam → Idris → Nuh → Hud → Salih → Ibrahim → Lut → Ismail → Ishaq → Yusuf/Yaqub → Ayyub → Shuaib → Musa/Harun → Dawud → Sulaiman → Ilyas → Al-Yasa/Dhul-Kifl → Yunus → Zakariya → Yahya → Isa). Keep this order; do not reorder or skip.
When the last part of one prophet's series is made, its outro teases the NEXT prophet in the list (e.g. "کل سے حضرت ادریس علیہ السلام کا قصہ"). Single-part series have `part` = "مکمل قصہ".

**When no `todo`/`rendered` episode is left:** do NOT invent a new series. Post nothing that day and notify the user (Roman Urdu) that the Qasas ul Anbiya series is complete and ask which series to start next.

## 2. Write the script (only if status = todo)
Create `auto/episodes/<id>-<slug>.json` in the same format as `auto/episodes/001-adam-2.json`:
- 11 scenes + outro, Urdu (Urdu script), narration total ~80-85 seconds (each line ~1 sentence, max ~22 words; add a 12th scene if needed). User's rule (2026-12-11): video must be 80-88 s (Facebook Reels limit 90 s).
- **Part naming (user's standing rule):** always say "پارٹ 1، پارٹ 2، پارٹ 3…" (spoken "Part 1/2/3") in the `part` field, scenes[0] narration, outro text and outro `line` (e.g. "پارٹ 4 جلد آ رہا ہے"). NEVER use حصہ اوّل / حصہ دوم / حصہ سوم etc. (The digit-free rule below is only for `source`.)
- scenes[0] is the title card narration. Each other scene: `text`, `bg` (night, heavens, light, clay, fire, desert, sea, river, garden, palace, crowd, rain, mountain), optional short `big`.
- Content strictly from the episode's Quran refs; paraphrase meaning faithfully; say "علیہ السلام" after prophets' names; no invented dialogue, no weak/israiliyat stories, no sectarian points. End with a short moral + teaser for the next part.
- NEVER depict prophets, angels, Maryam (AS) or prophets' family. Ordinary/unnamed people only via `crowd` (faceless silhouettes).
- Set `source` to "ماخذ: قرآن مجید، سورۃ <name>" (no digits — they render badly), `yt_title` in Roman Urdu with "Part N". Set `"handle": "@mushtarieneki"`.
Re-read the script once against the refs before rendering.

## 3. Render
`cd auto && python3 engine.py episodes/<file>.json ../islamic/<id>-<slug>.mp4` (≈3 min). Check printed length is 80-88 s (if shorter, add a line/scene; if longer, trim) ; view 2-3 frames.

## 4. Publish (public link)
Commit + push the mp4 and episode json (`git -c push.negotiate=true push origin HEAD:main`).
URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/islamic/<file>.mp4`

## 5. Post (Windsor.ai connector)
- YouTube: post ONLY to the **Mushtari Neki** YouTube channel. YouTube account `178188` (mushtarineki@gmail.com). If Windsor returns a daily upload limit error, skip YouTube and mention it in the summary (free plan = 1 YouTube upload/day for all channels). Action `upload_video`, privacy `public`, category `27`, made_for_kids false, title = yt_title + " #shorts", description in Roman Urdu with ayah refs + hashtags (#MushtariNeki #QasasulAnbiya #IslamicStories #Islam #Quran #IslamicShorts #shorts).
- Instagram: post to Mushtari Neki, account `17841442568883333` (@mushtarieneki). Action `create_video_post`, share_to_feed true, Roman Urdu caption + hashtags. If the account is listed under inactive_accounts, skip it and tell the user to reconnect it.
- Facebook Page "CHALO NEKI KE TARAF": connector `facebook_organic`, account `1531020293434977`, action `create_reel` (video_url + description, add #ChaloAaoNekiKiTaraf).
If one platform fails, still do the others and report the error.

## 6. Comments
Read new comments (last 48 h) on Mushtari Neki Instagram, the Facebook Page and the Mushtari Neki YouTube channel. Reply briefly and politely in Roman Urdu to genuine comments/questions (JazakAllah, answer simple questions from the Quran story). Skip spam/abuse (hide spam on Instagram with hide_comment). Never argue about religion; never give fatwas — suggest asking a qualified aalim.

## 7. Finish
Update the episode status to `posted` in plan.json (add date + YouTube URL + IG media id), commit, push.
Send the user a short Roman Urdu summary (always Roman Urdu, never Hindi/Devanagari): kaunsa part post hua, YouTube link, IG ho gaya ya nahi, kitne comments ka jawab diya.

## Story + daily report (added)
- **Instagram Story:** after the Reel is posted, also post a Story on the SAME Instagram account with action `create_story`.
  - If the video is ≤ 60 s: `video_url` = the same mp4 URL.
  - If longer: make a 1080x1920 JPEG of a strong frame (`ffmpeg -ss 3 -i <mp4> -frames:v 1 -q:v 3 <same-folder>/<id>-story.jpg`), commit + push it, and use it as `image_url`.
- **Facebook Story:** if the video is ≤ 60 s, also run facebook_organic `create_video_story` on this brand's Page with the same mp4 URL; otherwise `create_photo_story` with the story JPEG.
- **Views report:** before writing the final summary, read yesterday's and today's numbers with Windsor `get_data` (instagram fields: account_name, media_caption, timestamp, media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved; date_preset last_2dT; only this brand's account) and YouTube (fields: video_title, views, likes, comments; account of this brand; date_preset last_7d — YouTube data lags 1-2 days). Include a 2-4 line Roman Urdu performance summary (best reel, views/likes, one tip) in the SendUserMessage.
