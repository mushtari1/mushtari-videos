# Afroz Merchant promo story (daily, 8:21 PM PKT)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User's approval 2026-12-19: "Haan story lagao". Goal: the 3,119 followers of the personal Instagram afrozmerchant find the brand pages (growth plan, 10,000 views a day).

> **CHANGE 2026-12-24 night (user: "Mushtari Neki, Mushtari Cartoon, Mushtari Gems, Mushtari Perfume aur Mushtari Trader, ye paanchon pe jo post hoti hai na, us ki story Afroz Merchant pe lagaya karo"): overrides "One story a day" and "Which reel" below.**
> - EVERY new reel/video post on these 5 Instagram accounts gets ONE promo story on afrozmerchant: Neki 17841442568883333, Cartoons 17841467610315623, Gems 17841415252777362 (stone reels AND collection reels), Perfume 17841457082493521, Trader 17841437644369584. Wafa and Fancy Lights are no longer promoted here.
> - Runs 3 times a day (12:21 PM, 6:21 PM, 11:21 PM PKT): take every reel of these 5 accounts posted in the last 26 h that has no entry in auto/promo_story_plan.json (match on ig_media_id), oldest first, one story each.
> - NEVER on Afroz: the Market Cycle / PSX explainer series (trader/videos/cycles_plan.json, user rule), Jumma or Islamic-day greeting posts (they stay on the brand channels), image posts (stories are made from reels only). Seerat/Qasas reels are fine (they follow the depiction rules).
> - Each story: python3 auto/tools/promo_story.py <reel.mp4> <brand> stories/promo/<date>-<brand>-<id>.mp4 (first 15 s + "Is page ko follow karein @handle" + tappable user tag). Story only: no render credits, never a feed post, never YouTube.
> - Record each {date, brand, reel, ig_media_id, story_id} in auto/promo_story_plan.json. get_action_history before each story; on a timeout check history, never repost.

## What
One Instagram STORY a day on afrozmerchant (Windsor instagram 17841402361889169). Never a feed post, never YouTube, never another account from this task.
The story is the first 15 seconds of one brand reel, with the banner "AFROZ MERCHANT KI PASAND", the brand name, and a pill "Is page ko follow karein @<handle>". The brand handle is also added as a tappable user tag.

## Which reel
1. Read Instagram get_data (media_id, media_caption, timestamp, media_views; date_preset last_2dT) for the brand accounts: Gems, Cartoons, Neki, Wafa, Trader, Perfume, Fancy Lights.
2. Take the brand reel from the last 48 h with the most views. If that brand had yesterday's promo story (auto/promo_story_plan.json), take the next best brand. Never the same reel twice.
3. Find its mp4 in the repo through the plan files (ig_media_id): gems/, gems/collection/, cartoons/, seerat/, qasas/ (or the Neki folder named in its plan), wafa/, trading/ (-yt cut), perfume/, lights/.
4. Islamic reels are allowed (the personal account already gets Islamic-day posts), but never a Seerat reel that breaks the depiction rules (none should exist).

## How
```
python3 auto/tools/promo_story.py <reel.mp4> <gems|cartoons|neki|wafa|trader|perfume|lights> stories/promo/<date>-<brand>-<id>.mp4
```
Look at one frame (texts readable, nothing covered). Commit + push the mp4, wait until the raw URL returns 200, then:
- Check Windsor get_action_history: no promo story on afrozmerchant today.
- instagram_create_story account 17841402361889169, video_url = raw URL, user_tags = the user_tag the tool printed.
- On a timeout: check get_action_history before any retry. Never post twice.
- Record {date, brand, reel, story_id} in auto/promo_story_plan.json, commit, push.

## Handles (checked 2026-12-19 with Windsor username)
mushtarigems, mushtaricartoon, mushtarieneki, mushtariewafa, mushtaritrader (NOT "ushtaritrader"), mushtariperfume, mushtarifancylights.
