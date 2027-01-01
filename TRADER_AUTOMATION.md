# Daily Mushtari Trader ICT Part (runs 8 PM PKT)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**
**PRONUNCIATION (user 2026-12-17):** write every English trading word in English letters in `say` (Loss, Profit, Stop Loss, Chart, Market, Target, WhatsApp …), never in Urdu script; the engine also switches common ones automatically (`spoken()` in cinema_engine.py). "Loss" must sound like loss, not "laas".

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

Notify/reply in **Roman Urdu**.

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core
pip install --break-system-packages -q edge-tts
```
Attach repo `mushtari1/mushtari-videos` (push) with add_repo; clone to /home/claude/mushtari-videos.

**Before posting, read `GROWTH.md` and apply ALL its rules (caption formula, hashtags, first comment, YouTube SEO, hook).**

## 1. Pick the part
`auto/trader_plan.json` → if a part has status `rendered`, just post it (video at `trading/<id>-<slug>.mp4`, skip steps 2-3). Otherwise the first part with status `scripted` (script already at `auto/trader/<id>-*.json`) or `todo`.

## 2. Write script (if todo)
Create `auto/trader/<id>-<slug>.json` in the same format as `auto/trader/001-market-structure.json`:
- title card + 10-11 scenes + outro; total 80-88 s (user's rule 2026-12-11; ≤ 88 s for Facebook Reels).
- `say` = Urdu script narration with trading terms in English/Latin; `sub` = Roman Urdu subtitle (≤ 25 words).
- `chart` presets: uptrend, downtrend, bos, choch, order_block, bearish_ob, fvg, liquidity, sellside, premium_discount, killzone, entry, mitigation, displacement, text, list (with `items`). Use the part's suggested charts; `label` = short ALL-CAPS headline.
- Accurate standard ICT definitions; no profit promises, no signals; include one homework line; outro teases next part (big1 "NEXT: PART N", big2 = next title).
- handle `@mushtaritrader`, subtitle "ICT Smart Money Concepts".

## 3. Render
`cd auto && python3 trader_engine.py trader/<file>.json ../trading/<id>-<slug>.mp4` → check length is 80-88 s; look at a few frames (`--stills`).

## 4. Publish + post
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series trader --title "<hook, 2-3 lines, *key line*>" --badge "ICT Course · <n>" --out covers/trader/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Commit + push (`git -c push.negotiate=true push origin HEAD:main`).
URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/trading/<file>.mp4`
Windsor.ai Instagram: connector `instagram`, action `create_video_post`, account `17841437644369584`, share_to_feed true.
Windsor.ai YouTube (Mushtari Trader channel ONLY): connector `youtube`, action `upload_video`, account `178215`, privacy public, category 27, made_for_kids false, title "ICT Part N: <Title> (Urdu) | Mushtari Trader #shorts", description = caption text + "Website: mushtaritrader.com". If Windsor returns a daily upload limit error, skip YouTube and report it. Never post to YouTube 172109 or 178188/178209.
Windsor.ai Facebook Page "Mushtari Trading Academy": connector `facebook_organic`, account `1442612532274194`, action `create_reel` (video_url + description = same caption). Video must be ≤ 90 s for Reels; if longer, use `create_video_post` instead.
Caption (Roman Urdu): "ICT Part N: <Title>" + 3-5 key points + "Kal Part N+1: ..." + "⚠️ Educational purpose only. Not financial advice." + hashtags (#ICT #SmartMoneyConcepts #SMC #ForexUrdu #TradingUrdu #PriceAction #Forex #TradingEducation #MushtariTrader + topic tag).

## 5. Comments
Reply briefly in Roman Urdu to genuine comments from last 48 h on this account (thank, answer simple concept questions). Never give buy/sell signals or financial advice; hide obvious spam/scam comments (hide_comment).

## 6. Finish
Mark the part `posted` in trader_plan.json (date + ig media id), commit, push. Send the user a short Roman Urdu summary.
After part 020 is posted: tell the user the course is complete and ask what to do next (do not post anything new).

## Story + daily report (added)
- **Instagram Story:** after the Reel is posted, also post a Story on the SAME Instagram account with action `create_story`.
  - If the video is ≤ 60 s: `video_url` = the same mp4 URL.
  - If longer: make a 1080x1920 JPEG of a strong frame (`ffmpeg -ss 3 -i <mp4> -frames:v 1 -q:v 3 <same-folder>/<id>-story.jpg`), commit + push it, and use it as `image_url`.
- **Facebook Story:** if the video is ≤ 60 s, also run facebook_organic `create_video_story` on this brand's Page with the same mp4 URL; otherwise `create_photo_story` with the story JPEG.
- **Views report:** before writing the final summary, read yesterday's and today's numbers with Windsor `get_data` (instagram fields: account_name, media_caption, timestamp, media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved; date_preset last_2dT; only this brand's account) and YouTube (fields: video_title, views, likes, comments; account of this brand; date_preset last_7d — YouTube data lags 1-2 days). Include a 2-4 line Roman Urdu performance summary (best reel, views/likes, one tip) in the SendUserMessage.

## Look + sound (added 2026-12-11)
The engine now adds (no setup needed): a slowly moving realistic trading-room background (auto/assets/trader_bg, made once with the Gemini key), a scrolling ticker strip, a lesson progress bar, a blinking LIVE price line while candles draw, a faint chart behind big-text scenes, a soft background beat (auto/assets/music/trader_beat.mp3) ducked under the voice, and a whoosh on scene changes. Reuse these files; do not regenerate them.

## Voice (changed 2026-12-12, user's request)
Narration uses the ElevenLabs Urdu voice "Amjid" (documentary narrator; trader_engine.py EL_VOICE = "amjid", speed 1.15), the user's chosen voice for ALL pages since 2026-12-12 evening; edge-tts Asad is only a fallback. The engine trims pauses and speeds up slightly (C.fit_voices) to fit 86.5 s, but it is a slow voice: write about 10% less narration than older episodes so it does not have to speed up much. Check the printed length; trim a line if it is over 88 s.

## HOOK + YOUTUBE SHORT CUT (user's request 2026-12-17, from Part 8 on)
YouTube Trader Shorts were getting 1-7 views. Two changes, both in auto/trader_engine.py:
1. **Hook first.** Every script sets top-level `"hook"`: a short ALL-CAPS curiosity line (≤ 6 words, Roman Urdu, e.g. "90% TRADERS YE GHALTI KARTE HAIN", "YAHAN SE PRICE KYUN PALTI?") and `"hook_chart"`: the chart preset that matches the lesson (e.g. `premium_discount`, `killzone`). The title card then shows a moving live chart + the hook from the very first frame, and the lesson name ("ICT PART N: TITLE") appears small after ~2 s. `scenes[0].say` must SPEAK the hook question first (one short line, ≤ 2 s), then name the part.
2. **YouTube cut (50-60 s).** Set `"yt_keep"`: the list of scene indices kept for YouTube (0 = hook/title; the outro is always added). Pick the hook, the definition, the 3-4 most visual chart scenes and the homework line so the cut is 50-60 s; the engine prints both lengths. The engine writes the full video (`trading/<id>-<slug>.mp4`, 80-88 s) AND `trading/<id>-<slug>-yt.mp4`. Commit both.
**Posting (changed 2026-12-19, user approved the growth plan for 10,000 views a day):** YouTube 178215, Instagram AND Facebook all get the short `-yt.mp4` cut (50-60 s). The full 80-88 s video is no longer posted: Trader Instagram averaged 10 views a post, and long reels lose viewers before the end. Record `yt_file` and `yt_length_s` in trader_plan.json.

**One-time test 2026-12-21 (user approved "Ha"):** on the Facebook post ONLY (Page 1442612532274194), add a last line "@followers" to the Facebook description. Do NOT add it on Instagram or YouTube: there it tags a stranger's account named "followers" and notifies no one of ours. After posting, tell the user to open the Facebook post in the app and check whether "@followers" shows as a blue link (worked) or plain text (API cannot do it). Record `fb_followers_test` in trader_plan.json. Do not repeat on later days unless the user asks.
