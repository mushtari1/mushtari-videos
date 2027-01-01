# Islamic Sabaq Kahani (Mushtari Neki), ROZ EK

User 2026-12-29: "Mushtari Neki par lagao" (IS001), then "Roz ek kahani lagao".
Accounts: ONLY Mushtari Neki: IG 17841442568883333, FB 1531020293434977, YT 178188.
Never Afroz, Trader, Wafa, Cartoons. Plan: auto/islamic_story_plan.json. Format: IS001 json.

## Story rules (hard)
- ORIGINAL story about ordinary people of today (village/city family, shopkeeper, labourer, student).
  Style study STORY_REELS_STYLE.md: inspiration, never copy anyone's script.
- NEVER show or voice the Prophet ﷺ, Sahaba, angels, Maryam (AS), the Prophet's family; no prophet stories here (that is Qasas).
- One lesson, one source: a Sahih Bukhari hadith (or a Quran ayah). FIRST fetch and READ it
  (auto/hadith/bukhari/<n>.json, from fawazahmed0 hadith-api eng+urd). Meaning only, never invent words,
  Arabic never voiced. Scene near the end: "Nabi Kareem (SAW) ne farmaya: ..." with honorific in Devanagari
  (सल्लल्लाहु अलैहि वसल्लम). Last line: "Ye kahani ek sahih hadith se mutasir ho kar likhi gayi hai."
  If the text does not say what the topic needs, pick another hadith or topic.
- Women and girls with hair covered; no romance; no fear/fate/money promises beyond the hadith.
- 13-16 scenes, length 65-95 s, art 3d, music nasheed 0.2, handle @mushtarieneki, outro "Mushtari Neki ko follow karein".

## Cost (FREE MODE)
- Only paid part = Laksh voice (ElevenLabs X0Kc6dUd5Kws5uwEyOnL), ~700 credits. No new_pictures, no motion keys.
- People: saved 3D pictures (cache/kahani/F001-F008 family/village sets, NEW pictures of earlier CS/DB only if they fit).
- Places/objects: sd-turbo ($S/fi/batch.py, 1080x1920, 2 seeds each, choose the best, delete the rest) into auto/clips/<id>/.
- Check disk first (df); delete finished caches only (auto/cache/<old id>), never repo files.

## Checks (all must pass)
1. cd auto && python3 talaffuz_run.py islamic_story/<id>-<slug>.json (fix every CHECK by Devanagari `say` or rewording, never speed up).
2. Render: cd auto && python3 tools/motion_story.py islamic_story/<id>-<slug>.json ../islamic/story/<id>-<slug>.mp4 (setsid nohup, wait in a loop).
3. Look at a 12-frame sheet (no weird faces/hands, no text, no wrong place).
4. python3 auto/tools/upload_gate.py islamic/story/<id>-<slug>.mp4 auto/islamic_story/<id>-<slug>.json: only GATE: OK.
Then mark `rendered` (file, duration, credits, checks).

## Posting
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series islamic-story --title "<hook, 2-3 lines, *key line*>" --badge "Islamic Kahani · <n>" --out covers/neki/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
- get_action_history first (never twice; on a timeout verify with get_data media_shortcode / history; identical retry within 10 min is safe).
- IG create_video_post share_to_feed true, user_tags afrozmerchant + mushtariewafa, is_ai_generated true. Caption: hook line (strongest moment + emoji),
  story in 2-3 lines, the hadith meaning with "📖 Sahih Bukhari <n>", "(Ye kahani ek sahih hadith se mutasir ho kar likhi gayi hai.)",
  "Sabaq: ...", "Is kahani ko share karein 🤲 Follow @mushtarieneki", 5-7 hashtags incl. #islamickahani #mushtarineki.
  First comment: one-word question + "Ek lafz mein likhein 👇" + "Aur sabaq: @afrozmerchant".
  Story: python3 auto/tools/post_story.py <mp4> neki, push, raw 200, instagram_create_story.
- FB 1531020293434977: create_reel if 90 s or shorter, else create_video_post; same caption without @ handle line; then facebook_organic_create_video_story with the teaser.
- YT 178188: public, category_id 27, made_for_kids false, title = yt_title (+ " #shorts" only if 60 s or shorter), Roman Urdu description, 6-8 tags.
- Record ig_media_id, ig_shortcode, ig_first_comment_id, ig_story_id, fb_post_id, fb_story_id, yt_video_id, posted_date.
