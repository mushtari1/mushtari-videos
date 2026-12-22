# Market Cycle explainer series (user 2026-12-22)

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

User: "6 video ban jaye to phir daily ek post karna Mushtari Trader pe, YouTube pe, Insta pe aur Afroz Merchant pe."

- 6 videos, `trader/videos/cycle-<key>.mp4`, order and captions in `trader/videos/cycles_plan.json` (indent 1):
  summary, gold, silver, dxy, btc, oil. ONE a day at 5:23 PM PKT until all 6 are posted.
- Each day post the FIRST episode with status `rendered`:
  1. Trader Instagram 17841437644369584: `instagram_create_video_post`, share_to_feed true, caption = `caption`.
  2. Trader YouTube 178215: `youtube_upload_video`, public, category 27 (Education), made_for_kids false, title `yt_title`, description `yt_description`, tags `yt_tags`.
  3. Trader Facebook 1442612532274194: `facebook_organic_create_reel` (or video post) with the same caption.
  4. Afroz Merchant Instagram 17841402361889169 (allowed: the user asked for this series on Afroz Merchant), same caption.
  5. Afroz Merchant YouTube 172109, same title/description/tags.
  6. NAYI POST teaser stories: `python3 auto/tools/post_story.py <file> trader` and `... afroz`, commit + push, raw URL 200, then Trader IG story, Trader FB story, afrozmerchant IG story.
- Before EVERY post: Windsor `get_action_history` for that account (never post twice; on a timeout, check history, never repost).
- If one platform fails, still do the others; record per-platform ids in the episode, set `posted` + `posted_date`, commit + push.
- No comment replies on personal accounts. Data is as of 21 Dec 2026; do not change numbers.
- Renderer (scratch, already done): chart module + `vid.py` in `trader/posts/2026-12-22-cycles/src/`.
