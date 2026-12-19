# Afroz Merchant promo story (daily, 8:21 PM PKT)

User's approval 2026-12-19: "Haan story lagao". Goal: the 3,119 followers of the personal Instagram afrozmerchant find the brand pages (growth plan, 10,000 views a day).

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
