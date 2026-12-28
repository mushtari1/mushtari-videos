**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.

**🔒 MASTER SCHEDULE (LOCKED 2026-12-18): see `SCHEDULE.md` for every time, account and total. Never change a scheduled task's time, accounts or count unless the user himself asks.**

# Render-only tasks (since 2026-12-13)

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**🔒 TALAFFUZ CHECK BEFORE EVERY POST (user 2026-12-21, after Qasas 011 Hood part 1: "Neki ki post karne se pehle talaffuz check karke phir kiya karo"):** every render task (Neki first: Qasas, Seerat, Neki kahani, Jumma; and all other channels) MUST, after the mp4 is made, run ElevenLabs speech-to-text (`curl -s -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: ${ELEVENLABS_API_KEY:-proxy-injected}" -F model_id=scribe_v1 -F language_code=urd -F file=@<mp3>`) on the final audio and compare it word by word with the script. Any word heard wrong (e.g. naahaq→badhkar, but-parasti→bad-parasti, اس/اُس is→us, دیں dein→deen, Hira→Hara, miskeen→muskeen, ulama→ilma, an unclear 'Part 1') gets a Devanagari-with-nuqta `say` line on that scene; delete that scene's v{k}.mp3, .key, .fit.mp3 and all p*.mp4, re-render and run STT again until it is clean. Only then mark the part `rendered`. Names STT always mishears (Mushtari→Mustari) are fine. A video that was not STT-checked is NOT ready to post.**

**NO VIDEO STOPS FOR THE BUDGET (user 2026-12-21): see the top of `REUSE_AND_BUDGET.md`. Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

Why: the daily POSTING tasks (with the Windsor connector) run in an environment where the ElevenLabs and
Gemini keys do not work (401/403), and new scheduled tasks cannot be given the Windsor connector. So every
brand has two scheduled tasks:

| Brand | RENDER task (Default env, keys work, NO Windsor) | POSTING task (Windsor) |
|---|---|---|
| Neki Fajr Seerat | 11:07 PM PKT (night before) | 5:31 AM |
| Afroz Merchant Kamyabi ki Kahani | 7:21 AM | 8:37 AM |
| Neki Qasas ul Anbiya | 3:31 PM | 4:40 PM |
| Mushtari Wafa | 4:47 PM | 5:42 PM |
| Mushtari Trader | 6:41 PM | 7:45 PM |

A RENDER task follows the brand's *_AUTOMATION.md for setup, picking, script writing, rendering and frame
checks ONLY, then commits + pushes the mp4/script and sets the episode status to `rendered` in the plan.
It NEVER posts anything and never calls Windsor. If the next episode is already `rendered`, it does nothing.
If ElevenLabs text-to-speech or Gemini images are refused (401/403), it stops without rendering and leaves
the status as it was (the posting task then makes the video itself with the fallback voice).
(Note: ElevenLabs `/v1/user` always answers 401 "missing user_read" with this key; that is normal. Test the
key with `/v1/models` or a real TTS call instead.)

The POSTING task sees `rendered` and just posts (its guide says so).

## 2026-12-14: render tasks v2
The first render tasks ran in fresh sessions without GitHub access, so they could not push (Seerat S002 was then made by the
posting task with fallback art and voice). They are now DISABLED and replaced by "RENDER v2" tasks that fire into the main
Claude session that has the repo (push access) and working keys: trig_01NZgudqVy6uwGAkabHrrRvK (Neki 3:31 PM),
trig_01U5JMCXU3qEiiffUX7Niabi (Wafa 4:47 PM), trig_01TAhWcMawVkHb9tmUr9pDvf (Trader 6:41 PM),
trig_01B9o7JZdMrVWeM8KNCrJ9oF (Seerat 11:07 PM), trig_01MviQK7Tjj1HWohubFLYdE3 (Kamyabi 7:21 AM). Same schedule; posting tasks unchanged.

## 2026-12-17: Afroz Merchant daily viral reel
New brand slot (user's request): render 8:07 PM PKT (fires into the main session), post 9:13 PM PKT (fresh session
with Windsor). Guide: `VIRAL_AUTOMATION.md`, plan: `auto/viral_plan.json`.
Tasks: trig_01DKd7yW6yuMA392NxXq3P9f (render), trig_014X42wsPE4tmc6wKxcojXcg (post; the user must add the Windsor connector to it in the app).
