# TikTok mirror (Afroz Merchant + Mushtari Gemstone)

User 2026-12-30: "Afroz Merchant pe jo jo video upload hongi wo Afroz Merchant ke TikTok pe bhi hongi, aur Gemstone pe jo jo video upload hogi wo uske TikTok pe bhi hongi."

## How it works
- Composio (project key on backend.composio.dev, injected by the proxy; never print it), TikTok auth config `ac_rJwZw-L5kKDi` (Composio-managed app), user_id `mushtari-afroz`.
  - afroz -> connected account `ca_iPUcr9qLVWyZ` (AFROZ MERCHANT, @afrozmerchantt)
  - gems  -> connected account `ca_SxIMf0MoGdgI` (MUSHTARI GEMSTONE)
- The Composio TikTok app is UNAUDITED: TikTok refuses public direct posts (`unaudited_client_can_only_post_to_private_accounts`). So every video goes to the account's TikTok INBOX. The user opens the TikTok app, taps the notification, pastes the caption and taps Post.
- Tool: `python3 -I auto/tools/tiktok_inbox.py <video.mp4> <afroz|gems>` (needs the hosts open-upload-sg.tiktokapis.com / open-upload.tiktokapis.com, allowed on the Default environment). Files over 64 MB need a chunked upload (not built yet).
- Log: `auto/tiktok_log.json` -> {"sent": [{"file","account","publish_id","status","date","caption"}]}. Never send the same file to the same account twice.

## What goes where
- afroz: every VIDEO (reel) published on Instagram afrozmerchant 17841402361889169 (Sabaq, Do Bhai, trend reels, promos, drama...). Not stories.
- gems: every VIDEO (reel) published on Instagram mushtarigems 17841415252777362 (collection, Nazakat, Pathar Class...). Not stories.
- Nothing else goes to TikTok (no Neki, Wafa, Trader, Cartoons, Perfume, Lights).
- Gems rules still apply to the caption: no prices ("DM ya WhatsApp 0325-1556666"), no fate/health/money claims.

## Caption
TikTok captions are short: line 1 = the Instagram hook (first paragraph), then for gems "DM ya WhatsApp: 0325-1556666", then 6-8 hashtags (afroz: #afrozmerchant #urdu #pakistan #karachi #fyp #foryou plus 1-3 topic tags; gems: #mushtarigems #gemstone #karachi #pakistan #fyp #foryou). Save it in the log and send the user the list of new inbox videos with their captions, so he can paste them.

## Scheduled task
"TikTok: Afroz + Gems inbox mirror" (every 3 hours, trig_01Jj8QC3L8FEPmRNdQDuhBU3): Windsor get_action_history for both IG accounts, take succeeded create_video_post from the last 36 h whose video_url file is not in the log, run upload_gate, send with tiktok_inbox.py, log, commit, push, and tell the user in Roman Urdu which videos are waiting in which TikTok inbox (with captions). Silent if nothing new.
