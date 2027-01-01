# Mushtari Gems: daily collection reel (user's own stone videos)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


User's request 2026-12-19: "jo mere paas collection hai gemstone ka, wo videos bhej raha hoon (25-30) … safe rakh lo …
daily jo aap pathar ki video banate ho wo to banana hi, aur ye daily ek post karna." Destinations (user 2026-12-19,
"dono pe jainge gems ke post"): **Gems Instagram 17841415252777362** and **Gems YouTube 222732**. No other account, ever.
Reply/notify in **Roman Urdu**.

## Files
- Raw clips (the user's own footage, kept safe): `gems/raw/<phone-file-number>.mp4` (18 clips received 2026-12-19, silent, 576x1024).
- Plan: `auto/gems_collection_plan.json` (GC01-GC18). Reels: `gems/collection/<id>-<slug>.mp4`, story `gems/collection/<id>-story.jpg`.
- Builder: `python3 auto/tools/gems_collection.py GC05` (or `all`): hook (2.6 s) → name + WhatsApp → end card (logo,
  "PRICE: DM / WHATSAPP KAREIN", 0325-1556666, mushtarigemjewller.com), music `calm.mp3`, no voice.

## Rules
- Real footage only. No AI pictures, no voice, **no prices** ("Price: DM / WhatsApp karein").
- Names describe ONLY what the clip shows (colour + cut, e.g. "Gehra Neela Oval Pathar"). Never guess a stone name,
  origin, carat, treatment or test result (the scale/tester readings in the clips are not interpreted). If the user
  tells us what a stone is, put that in `name` and say who said it in `note`.
- Separate from "Aaj ka Pathar" (GEMS_AUTOMATION.md, auto/gems_plan.json): neither counts for the other's one-post guard.
- One collection reel per day: stop if an episode in auto/gems_collection_plan.json has `posted_date` = today (Asia/Karachi).

## Daily (2:43 PM PKT)
1. `git pull --rebase origin main`. Pick the first `rendered` episode (render it if it is `todo`).
2. `get_action_history` for both accounts: never post twice.
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series gems --title "<hook, 2-3 lines, *key line*>" --badge "Collection · <n>" --out covers/gems/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
3. Instagram `instagram_create_video_post` (share_to_feed true). Caption (< 500 chars):
   hook line · "Mushtari Gems: <name>" · "Price: DM / WhatsApp 0325-1556666" · "Apna pathar janiye: mushtarigemjewller.com" ·
   a comment question · "Save + share karein. Follow karein, roz naya pathar." · 3-5 hashtags (#MushtariGems + rotation of
   #gemstones #gemstone #naturalstones #ring #jewellery #pakistan #aqeeq-free tags that fit).
   Then the first comment (question only) and `create_story` with the story JPEG.
4. YouTube `upload_video` 222732: public, made_for_kids false, category 26, title "<name> | Mushtari Gems Collection #shorts",
   description = caption text.
5. Mark `posted` with posted_date, ig_media_id, ig_first_comment_id, ig_story_id, yt_video_id; commit + push.
6. After the last episode: tell the user all clips are posted and ask for new videos. Never repeat a clip without asking.
