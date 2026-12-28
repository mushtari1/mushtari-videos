# Afroz Merchant daily VIRAL REEL (render ~8:07 PM PKT, post ~9:13 PM PKT)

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

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

**Reuse first + daily budget (2026-12-17): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

User's request (2026-12-17, from a reference reel he sent): ONE extra short reel EVERY DAY on his personal
accounts, made to go viral, separate from the 8:37 AM "Kamyabi ki Kahani". Fully automatic: he approved
automatic public posting of this daily reel. Reply/notify the user in **Roman Urdu**.

Targets (only these two): Instagram **afrozmerchant** (Windsor instagram 17841402361889169) and YouTube
**Afroz Merchant** (Windsor youtube 172109). Never post it to the Neki, Wafa, Trader or Gems accounts.

## 0. Setup
Repo `mushtari1/mushtari-videos` (push). Render task: already in the main session at /home/user/mushtari-videos.
Posting task: attach with add_repo and clone to /home/claude/mushtari-videos. Keys come from the proxy; never print keys.

## 1. Pick
`auto/viral_plan.json`: an episode with status `rendered` → just post it (step 4). Otherwise write the next id
(V002, V003 …). Take the format that has not been used for the longest time (rotate: kahani-twist, sabaq,
facts, pakistan), from `ideas` or a fresh idea. Remove a used idea from `ideas`; keep 5+ ideas in the list.

## 2. "Viral analysis" (do this before writing, 5 minutes)
- Windsor `get_data` (instagram, accounts afrozmerchant + mushtarieneki, last 30 days, fields timestamp,
  media_views, media_shares, media_saved, media_caption): which reels got the most views and SHARES. Repeat what
  worked (topic, hook style, length); note it in the episode's `"why"` field.
- One web search for what people in Pakistan talk about this week (no politics, no tragedies, no news about
  real private people). Only use it if it fits a format.
- NEVER copy another creator's script, lines or story. Learn the structure (hook → problem → twist → lesson
  → question) and write everything new.

## 3. Write → `auto/viral/<id>-<slug>.json` (format of `auto/viral/V001-ek-plate-chane.json`)
- **35-50 s** (`"length": [35, 52]`), 8-10 scenes + outro. `"subs": true` with `roman` + `hl` on every scene.
- **Hook in the first 2 seconds**: scene 0's line is the most curious sentence of the story (the result
  before the reason), and `title` is a short Urdu hook (no Latin letters in `title`, `part`, `big1`, `big2`:
  the Urdu font has no Latin glyphs). Scene 0 has a `veo` motion prompt.
- Twist around 70 %, then ONE short lesson line, then the outro asks a simple question people want to answer
  in the comments + "follow karein, roz ek nayi kahani".
- Voice: narrator Laksh `X0Kc6dUd5Kws5uwEyOnL` (`voice_speed` ~1.08); an ordinary invented character may say
  1-2 lines in `"kamran"` or `"saira"`. Music: a saved track only (`sad`, `rise`, `calm`, `suspense`),
  `music_volume` 0.18. At most 2 `veo` scenes (hook + twist).
- Characters: invented, `v<id>_<name>` keys, precise descriptions, "(an invented character, not resembling any
  real person)". Pakistani settings look real but have no logos, brand names or readable text.
- Stories are fiction: set `"fiction": true` and never call them "sachi kahani" or claim they happened.
  `facts`/`pakistan` episodes: every fact from 2+ reliable sources read on the web, listed in `"sources"`.
- Never: a real person's likeness or invented quotes, religious rulings/hadith/Quran (that is the Neki page),
  politics, money/trading promises, anything insulting or not family-friendly.

## 4. Render (render task)
`cd auto && nohup python3 cinema_engine.py viral/<id>-<slug>.json ../viral/<id>-<slug>.mp4 > <log> &`, wait until
the log shows `OK` or an error (do not end the turn while it runs). `LENGTH OK` must show. If the log shows
"voice failed", stop and do not mark it rendered. Look at 8-10 frames: faces same across scenes, no text/logos,
nothing upside down. Story JPEG: `ffmpeg -ss 2 -i viral/<id>-<slug>.mp4 -frames:v 1 -q:v 3 viral/<id>-story.jpg`.
Set the episode `rendered` (file, script, story_image, duration) in `auto/viral_plan.json`; commit + push.

## 5. Post (posting task, Windsor)
Re-read the plan; post only a `rendered` episode; check `get_action_history` first so nothing is posted twice.
Video URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/viral/<id>-<slug>.mp4`.
- Instagram afrozmerchant: `create_video_post` (REELS, share_to_feed true). Caption per `GROWTH.md`: the hook
  line, 1-2 lines, the comment question, 4-6 hashtags (#viralvideos #reels #foryou #afrozmerchantt + 1-2 topic
  tags). Then the first comment (the question again). Story with `viral/<id>-story.jpg` if the tool allows.
- YouTube Afroz Merchant 172109: `upload_video`, public, title = `yt_title` (ends #shorts), description with the
  story line, the question and the brand-page links (as in the Jumma task). If YouTube refuses with a daily
  limit, skip it and say so.
- Set the episode `posted` with `posted` date, `ig_media_id`, `yt_video_id`; commit + push.
- Notify the user (Roman Urdu, 2-3 lines): which reel, results per platform, errors.
