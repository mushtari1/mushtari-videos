# BOOST ENGINE (user asked 2026-12-22: "aisa koi engine lagao sab ke saath jo video boost ho… sab har jagah Mushtari ho"; approved all 4 parts: "Ha sab mein lagao boost engine")

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**🖼️ COVER ON EVERY REEL (user 2027-01-02: "Haan har reel par lagao"; each page and each series has its own fixed look, "sab page pe ek jaisa nahi"):** after `GATE: OK`, for every Instagram reel / video post run `python3 auto/tools/reel_cover.py <mp4> --series <series> --title "<hook, 2-3 short lines, *key line*>" --badge "<SERIES · n>" --out covers/<page>/<id>.jpg --yt` (series names: the SERIES dict at the top of the tool, e.g. sabaq, do-bhai, aakhri-call, trend, asal-kahani, ghar-ki-kahaniyan, cartoons, islamic-story, qasas, seerat, gems, gems-class, trader, money-files, cycles, wafa; page = afroz, cartoons, neki, gems, trader, wafa). The hook is the story's strongest moment in Roman Urdu and follows the page word rules (gems: no fate/health/money claims; trader: no signals or promises; neki: no Arabic unless verified). LOOK at the cover yourself: text readable, face not under the title, women's hair covered, no logos, no real person, no captions burned in. Commit + push it, wait until its raw URL https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/covers/<page>/<id>.jpg returns 200, then pass `cover_url=<raw url>` to instagram_create_video_post. YouTube: after the upload, call youtube_update_video_thumbnail (account, video_id, image_url = the raw URL of covers/<page>/<id>-yt.jpg, 1280x720); if YouTube refuses (channel not verified / quota), note it once and carry on. Facebook reels have no cover setting. If any cover step fails, post WITHOUT the cover rather than miss the slot, and say so in the report. Covers never change times, accounts or captions, and never reply to comments.**

Every POSTING task reads this file and applies parts 2 and 3 to every Instagram post it makes.
Legit growth only: never buy views, followers, likes or comments; no follow/unfollow tricks; no comment spam on other people's posts.

## 1. Trial Reels (daily 11:41 AM PKT task, "BOOST: Trial Reel")
- Instagram only allows Trial Reels on accounts with about 1,000+ followers. On 2026-12-22 only afrozmerchant qualifies (3,376). Brands: Gems 302, Neki 28, Cartoons 16, Wafa 10, Trader 9, Perfume 8, Lights 1. They refused `trial_params` on 2026-12-18.
- **OFF since 2026-12-24** (user: "Afroz Merchant pe bas yahi ek post karo Bilal aur Abbu wali"): no more Trial Reels on afrozmerchant; the task trig_01QQmtpdx3TL9aZnsjpKu5gM is disabled. Old rule kept below for reference.
- So each day: ONE Trial Reel on afrozmerchant (17841402361889169). It re-shares one of its OWN older reels to non-followers. Use only reels from the allowed personal series: Kamyabi ki Kahani (legends/), Viral Reel (viral/), Sabaq Kahani (personal/AS*), Market Cycle (trader/videos/cycle-*). Never brand-only content (Neki/Wafa/Gems/Perfume/Lights/Cartoons) and never Islamic-only content outside the Sabaq series.
- Pick: Windsor get_data instagram on 17841402361889169 (media_id, media_caption, timestamp, media_views, media_reach, media_shares, media_saved; last_30dT). Take the best reel by views + 3x shares + 2x saves that is at least 5 days old, has its mp4 in the repo, and is not in auto/boost_plan.json yet. Map the caption to the plan file to find the mp4.
- Post with instagram_create_video_post: video_url = its raw.githubusercontent.com URL, a NEW short caption (new hook line + same hashtags), trial_params {"graduation_strategy": "MANUAL"} (MANUAL so followers never get a double; the user can share a winner from the app), user_tags per part 2.
- If Instagram refuses trial_params, do not post a normal duplicate: log the error and stop.
- When the weekly report (part 4) sees a brand pass 1,000 followers, add that brand here (its own reels only) and tell the user.

## 2. Cross-tags (user_tags on every Instagram post)
Each tag puts the post in that account's "Tagged" tab and notifies it, so followers flow between our pages.

| Posting account | user_tags |
|---|---|
| Neki (mushtarieneki) | afrozmerchant, mushtariewafa |
| Wafa (mushtariewafa) | afrozmerchant, mushtarieneki |
| Trader (mushtaritrader) | afrozmerchant, mushtarigems |
| Gems (mushtarigems) | afrozmerchant, mushtariperfume |
| Perfume (mushtariperfume) | afrozmerchant, mushtarigems |
| Fancy Lights (mushtarifancylights) | afrozmerchant, mushtariperfume |
| Cartoons (mushtaricartoon) | afrozmerchant, mushtarieneki |
| afrozmerchant: Market Cycle | mushtaritrader |
| afrozmerchant: Sabaq / Jumma | mushtarieneki |
| afrozmerchant: Kamyabi / Viral / promo | (none) |

- Stories: no user_tags unless the story task already sets them (promo_story.py does).
- If a call fails because of a tag, post again ONLY after get_action_history / get_data shows nothing was published, and then without user_tags.

## 3. First comment = a question (every Instagram post, brands and afrozmerchant)
- Right after the post, instagram_create_comment on the new media: one short Roman Urdu question that people can answer in one word, tied to the video (e.g. Trader: "Aap ke hisaab se agla bada move Gold ka upar ya neeche? 👇"; Neki: "Is waqiye se aap ne kya seekha? Ek lafz mein likhein 👇"; Gems: "Aap ka pasandeeda pathar kaunsa hai? 💎").
- Plus one line pointing to the sister page, e.g. "Aur sabaq: @mushtarieneki".
- Rules stay: Gems no prices and no fate/health/money claims; Trader no signals; Cartoons: never ask kids to comment on YouTube (YouTube 214801 is made for kids; this part is Instagram only).
- Never reply to other people's comments on the personal accounts (the comment-reply tasks skip them).

## 4. Weekly report (Sunday 12:19 PM PKT task, "BOOST: Weekly analytics")
- Windsor get_data for the last 7 days vs the 7 days before: Instagram per account (views, reach, shares, saves, follows by post), YouTube per channel (views, engaged views, subscribers if available), Facebook pages, follower counts.
- Find the best hour, length, hook style and topic per brand; check whether tagged/first-comment posts did better; check Trial Reel results in auto/boost_plan.json.
- May edit caption / hook / hashtag / topic guidance in the brand guides and this file. It must NOT change posting times or SCHEDULE.md by itself: it suggests time changes to the user, who decides.
- Append the week to auto/boost_plan.json ("weeks"), commit, push, and send the user a short Roman Urdu report (top post per brand, followers +/-, one suggestion).
