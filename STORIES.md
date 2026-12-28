# 🔒 New-post story after EVERY post (user 2026-12-21)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

User's words: "सब चैनल्स पे जो भी पोस्टिंग हो रही है ना, फिर उसकी स्टोरी भी लगा दिया करो, ठीक है? पूरी नहीं, ताकि सबको नोटिफिकेशन भी मिले ना कि ये लगाई है।"

**Rule for every posting task (all brands, personal accounts included for the posts they are allowed to get):**
right after a reel/video/picture is posted to an Instagram account, post ONE short teaser STORY on the SAME account,
and on the brand's Facebook Page if the post also went there. Not the whole video: the first ~10 seconds with a
"NAYI POST" banner and "Poori video profile par dekhein @handle".

1. `python3 auto/tools/post_story.py <the same mp4> <brand>` (brand: neki, wafa, trader, cartoons, gems, perfume, lights, afroz)
   → writes `stories/new/<date>-<brand>-<file>.mp4` (720x1280, ~1 MB, 10 s). For a picture post (e.g. a calendar poster),
   post the picture itself as an image story instead.
2. Commit + push it; wait until `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/stories/new/<file>` returns 200.
3. Check Windsor get_action_history (one story per post, never twice), then:
   - Instagram `instagram_create_story` with `video_url` on the account the post went to;
   - Facebook `facebook_organic_create_video_story` on the page the post went to (Neki 1531020293434977, Wafa 107850922254910,
     Trader 1442612532274194, Cartoons 1544190658774018).
   - YouTube has no stories: nothing there.
4. This teaser REPLACES the old story JPEG for that post (do not post both). Record `ig_story_id` / `fb_story_id` in the plan.
5. On a timeout check get_action_history before any retry. If a story fails, the post itself still counts; report it.

Kids rule stays: Cartoons stories never say "bell dabayein", "notification on karein" or "comment karein".
The 8:21 PM promo story on afrozmerchant (PROMO_STORY.md) is separate and keeps running.
