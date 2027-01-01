# Market Cycle explainer series (user 2026-12-22)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

User: "6 video ban jaye to phir daily ek post karna Mushtari Trader pe, YouTube pe, Insta pe aur Afroz Merchant pe."

- 13 videos (user 2026-12-22: "Mushtari Trader pe hi sab upload maro… ek din gold ki, ek din stock exchange ki"):
  global `trader/videos/cycle-<key>.mp4` and Pakistan Stock Exchange `trader/videos/psx-<key>.mp4`, order and captions in
  `trader/videos/cycles_plan.json` (indent 1): summary, kse, gold, pso, silver, hbl, dxy, ffc, btc, mebl, oil, scbpl, sazew.
  ONE a day at 5:23 PM PKT, in that order, until all are posted. Only post an episode whose status is `rendered`.
- Each day post the FIRST episode with status `rendered`:
  1. Trader Instagram 17841437644369584: `instagram_create_video_post`, share_to_feed true, caption = `caption`.
  2. Trader YouTube 178215: `youtube_upload_video`, public, category 27 (Education), made_for_kids false, title `yt_title`, description `yt_description`, tags `yt_tags`.
  3. Trader Facebook 1442612532274194: `facebook_organic_create_reel` (or video post) with the same caption.
  4. Afroz Merchant Instagram 17841402361889169 (allowed: the user asked for this series on Afroz Merchant), same caption.
  5. Afroz Merchant YouTube 172109, same title/description/tags.
  6. NAYI POST teaser stories: `python3 auto/tools/post_story.py <file> trader` and `... afroz`, commit + push, raw URL 200, then Trader IG story, Trader FB story, afrozmerchant IG story.
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series cycles --title "<hook, 2-3 lines, *key line*>" --badge "Market Cycle · <n>" --out covers/trader/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
- Before EVERY post: Windsor `get_action_history` for that account (never post twice; on a timeout, check history, never repost).
- If one platform fails, still do the others; record per-platform ids in the episode, set `posted` + `posted_date`, commit + push.
- No comment replies on personal accounts. Data is as of 21 Dec 2026; do not change numbers.
- Renderer (scratch, already done): chart module + `vid.py` in `trader/posts/2026-12-22-cycles/src/`.
