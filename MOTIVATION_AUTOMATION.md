# Afroz Merchant daily motivation video (runs ~8:37 AM PKT, post by 9 AM)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

> **2026-12-13: the user rejected and asked to DELETE his cloned "Afroz voice" (V3WJqeFFr2Js3NkpgyKp); never use it again.**
>
> **PAUSED since 2026-12-13 (user's choice):** the 9 AM slot now runs the "Kamyabi ki Kahaniyan" series (`LEGENDS_AUTOMATION.md`). Use this file only if the user asks for the own-photo motivation again.

User's request (2026-12-13): one motivation video EVERY DAY on his personal accounts, in HIS OWN cloned voice ("Afroz voice"), with one of his own photos lip-synced (photo talks), Roman Urdu subtitles, NO LIVE badge. Notify/reply to the user in **Roman Urdu**.

Targets (only these two): Instagram **afrozmerchant** (Windsor instagram 17841402361889169) and YouTube **Afroz Merchant** (Windsor youtube 172109). Never post this to the Neki/Wafa/Trader/Gems accounts. (Jumma/Islamic-day posts on these accounts are a separate task and keep running.)

## 0. Setup
```
pip install --break-system-packages -q opencv-python-headless numpy
```
Attach repo `mushtari1/mushtari-videos` (push) with add_repo; clone to /home/claude/mushtari-videos. ElevenLabs key: env ELEVENLABS_API_KEY or proxy-injected (never print keys). The video download host storage.googleapis.com must be reachable; if it is refused, stop and tell the user.

**Before posting, read `GROWTH.md` and apply its caption formula, first comment and YouTube SEO rules.**

## 1. Pick / write the episode
`auto/motivation_plan.json`: if an episode has status `rendered`, just post it (video `motivation/<id>-<slug>.mp4`). Otherwise write the next id (M002, M003 …) as `auto/motivation/<id>-<slug>.json` in the format of `auto/motivation/M001-roz-thoda-thoda.json`:
- Topic from `topics_suggested`, not used in the last 20 episodes (or a fresh one in the same spirit).
- Photo: from `photos`, not one of the last 3 episodes' photos (rotate). Photos are in auto/assets/afroz_photos/.
- First line ALWAYS: `ہائے مرچنٹ فیملی! کیسے ہیں آپ سب لوگ؟` / "Hi Merchant Family! Kaise hain aap sab log?". Last line: a comment question + "Allah Hafiz". Use "Merchant Family" once more near the end.
- 8-10 lines, total 55-75 seconds of speech. Each `ur` line in Urdu script (for the voice), `ro` = the same line in Roman Urdu (subtitles). Original wording every day, warm, energetic, practical; simple Urdu.
- Rules: no false facts or invented quotes (if you name a famous person, only well-known true facts); no religious rulings or Quran/hadith quotes (that is the Neki page's job; a simple "Allah par bharosa" is fine); no money/trading promises, no medical advice; family-friendly; never mock anyone.

## 2. Render
`cd auto && python3 motivation_engine.py motivation/<file>.json ../motivation/<id>-<slug>.mp4 --stills`
It takes ~5-15 min (lip-sync runs in ≤15 s chunks in parallel; glitchy chunks are re-made automatically). Run it in the background with nohup and poll the log so the shell timeout does not kill it; if it was interrupted, just run the same command again (finished clean chunks in /tmp/motiv_<id>/ are reused). Look at the 3 stills with Read: the face must be his, no logos/strange overlays, subtitles readable. Length must be 50-80 s.

## 3. Publish + post
Do not commit the *_still*.jpg files. Commit the episode json, mp4 and plan; push (`git -c push.negotiate=true push origin HEAD:main`). URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/motivation/<file>.mp4`
Check Windsor `get_action_history` first so nothing is posted twice.
- Instagram: `create_video_post`, account 17841402361889169, share_to_feed true. Caption per GROWTH.md: hook line, 2-3 lines of the message, comment question, "Follow @afrozmerchant — roz subah 9 baje nayi motivation 🔥", then the brand pages line: "Islamic videos: @mushtarieneki · Shayari: @mushtariewafa · Trading: @mushtaritrader", hashtags (big: #motivation #motivationalquotes #success #mindset #reels · medium: #urdumotivation #motivationurdu #hindimotivation #successmindset #selfimprovement #dailymotivation #inspiration · niche: #afrozmerchant #merchantfamily #motivationpakistan + topic tag). Then the first comment (create_comment) with 5 more niche tags.
- YouTube: `upload_video`, account 172109, public, category 22, made_for_kids false. Title ≤ 70 chars: "<Topic in Roman Urdu> | Motivation in Urdu #shorts". Description: 2 lines summary + "Subscribe karein — roz subah nayi motivation" + channel links Mushtari Neki https://www.youtube.com/channel/UCXHZ6Q3zA88bMjgmHXUodGg , Mushtari-e-Wafa https://www.youtube.com/channel/UCH2iJkWOwQypq7I3YA3aG0Q , Mushtari Trader https://www.youtube.com/channel/UC699E9PQHUGIV2jtInEI13g + 3-5 hashtags; tags 10-15 keywords. On a daily-limit error, skip YouTube and report it.
- If one platform fails, still post the other.
- Right before posting, `git pull` and re-check the episode status and photo list (the user may have cancelled it). If Windsor says the raw URL is HTTP 404, the video was probably removed on purpose: pull and re-check; never work around it with a commit-pinned URL.
Set the episode's status to `posted` (with the date) in motivation_plan.json, commit + push.

## 4. Report
Reply to genuine comments on the previous days' motivation posts (short, warm, Roman Urdu). Then SendUserMessage in Roman Urdu: topic, photo used, result per platform, any error.
