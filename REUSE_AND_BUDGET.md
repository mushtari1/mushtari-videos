**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.

**USER CREDIT PLAN (2026-12-24 night, overrides older budget lines):** "Gemini ki API use nahi karunga, sirf ek hi jagah se" — NO Gemini at all; ElevenLabs only.
- Old pictures FIRST everywhere: Perfume, Sabaq (copy pictures from earlier auto/cache/kahani/AS00x folders), Lights, Cartoons, Neki etc. reuse saved pictures; a new picture only if nothing saved fits at all.
- ElevenLabs credits go to: (1) the voice of every video (Laksh), (2) the moving Veo scenes of the "Mitti Ka Wada" 10 episodes, (3) "Aaj ka Pathar": ONE new picture per stone video + its voice-over, everything else reused.
- USER 2026-12-25 night (after topping up to ~121,000 credits): "bas yahi ek series chalegi jo full film ki tarah hogi, baaki to sab pictures se chalegi jaise chalti aa rahi hai. Phir kal dekhte hain kitna credit total aur chahiye hoga." => ONLY the Mitti Ka Wada episodes get full Veo motion (every scene); every other brand stays on pictures (no Veo). Report the day's ElevenLabs total to the user so he can decide the monthly top-up.
- Never another voice when credits run out: the engine now stops (quota_exceeded) instead of using edge-tts.

# Reuse first + daily ElevenLabs budget (user's rule, 2026-12-16)

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

The user's words: use what is already saved, make new things only when they are really needed.
Veo, sound effects, music and the image fallback all stay ON; they are just not made again when a
saved one fits, and extras stop once the day's ElevenLabs budget is used.

## 🔒 NO VIDEO STOPS FOR THE BUDGET (user 2026-12-21, overrides everything below)
User: "budget thoda upar neeche ho jaye, video koi bhi nahi rukni chahiye."
- Every scheduled video is rendered and posted on time, even when the day's ElevenLabs or Gemini budget is already used.
  Never defer, skip or "wait until 00:01 / tomorrow" because of the budget.
- The numbers below stay as **daily targets**: extras (Veo, new sfx, new music) still stop at the target, saved pictures are
  still used first, and voice is always made.
- Gemini: past $1.50 a picture the video cannot be made without (characters/shadow scene, no saved picture fits) is still
  made (`cinema_engine.MUST_SPEND`), up to a hard ceiling of **$3.00 a day** (`GEMINI_HARD_USD`). Only past that ceiling,
  pick a saved picture by eye (`reuse_img`) or change the scene to a no-people shot, and still finish the video.
- ElevenLabs: voice has no daily stop. Render with `EL_DAILY_BUDGET` raised for that run if a step would otherwise refuse.
- Report the overspend in one line in the task's reply.

## 💰 KAM CREDIT MODE (user 2026-12-22, after the monthly ElevenLabs quota ran out)
User: "koi bhi videos rukni nahi chahiye, lekin aise tareeqe se banao ke kam credit kharch ho, Gemini ki bhi, API ki aur 11 Lab ki bhi."
Where the credits went (ledger): Veo clips 8-22k/day (606 credits per second!), voice ~7k/day, sfx ~2k/day, lip-sync was not even logged.
- **Veo only on Neki (Seerat + Qasas), 1 clip per video, 4 seconds** (`cinema_engine`: `MAX_VEO=1`, `VEO_GROUPS=seerat,qasas`, `VEO_SECS=4`; the clip is slowed up to 1.6x to fit). Every other video uses free motion (zoom/pan). Raise only when the user asks for one special "full live" video.
- **Lip-sync (own-photo talking videos) only when the user asks**; it is ~606 credits per second of speech. Now logged in the ledger (`motivation_engine.lipsync`).
- **Sound effects:** a saved sound is reused at 30% word match (was 50%); make a new one only when nothing is close.
- **Music:** never generate a new track; use the saved ones in `auto/assets/music/` (unless the user asks).
- **Voice:** keep scripts tight (no padding lines); a line is re-voiced only when its text changed (cache key). STT-check whole videos once, not line by line, except for lines that were changed.
- **Gemini:** saved pictures first (`python3 auto/library.py img <words>`); new pictures only where nothing fits; general, reusable prompts. Never re-render a whole video for one bad picture: delete only that `i{k}.png`/`p{k}.mp4`.
- Target: ElevenLabs about 12-14k credits a day (~400k a month), Gemini about $1.50 a day.

- **Neki own share (2026-12-22):** Neki groups (seerat, qasas, neki) are checked only against their OWN spend (total minus "other"), so other videos or a one-off overspend can never block a Neki picture. library.gemini_can_spend.

## Monthly money rule — UPDATE (user 2026-12-22)
User: first month was costly (setup). From now: Gemini consumer subscription downgraded (no use); he keeps the **Gemini API**, **ElevenLabs**, and the **Claude** subscription, and the **total must stay within about $200-300 a month**.
Plan: ElevenLabs Pro (~$99, ~500k credits) at ~12-14k credits/day (KAM CREDIT MODE above); Gemini API ~$1.50/day (~$45/month); the rest is Claude. No video stops; report the month's real total at month end.

## Monthly money rule (user 2026-12-20)
He pays about $250 a month in total: ElevenLabs $100 subscription, Gemini $100 prepaid, plus other subscriptions. It must last the whole month (at least 20 days):
- **ElevenLabs: 16,000 credits a day** for ALL videos together (about 500,000 a month). Extras (Veo, new sfx, new music) stop at 11,000; voice is always made.
- **Gemini: at most $1.50 a day** (hard cap in `cinema_engine.http`, real cost from usageMetadata, ledger `auto/credits_ledger.json` → `gemini_usd`). That is about 15 new pictures a day. When the cap is reached, the engines build from saved pictures (offline reuse, below).
- **User's decision 2026-12-21: Gemini stays at $1.50 a day** (asked: $1.50 or $3; answer "1.50"). Do not ask again; when the cap is reached, reuse saved pictures (never wait, see the rule above).
- **NEKI FIRST (user 2026-12-21: "Neki meri first priority hai"; pictures should also serve Viral and motivation videos):**
  - Neki (Seerat, Qasas, other Neki) may use the whole $1.50. All other videos together get at most **$0.30 a day** (`GEMINI_OTHER_USD`, enforced in `library.gemini_can_spend` via `library.CURRENT_GROUP`); past that they build from saved pictures.
  - Two Neki videos a day (Seerat + Qasas) must share $1.50: **at most 5 new pictures per Neki video** (about $0.65); use `reuse_img` for every general shot (sky, desert, mountains, sea, town street, lamp, book, rain).
  - Write Neki picture prompts **general and reusable** (no story-only details in landscape/city/object shots), so the same picture can later serve a Viral or Kamyabi/motivation video. Saved Neki/Qasas/Seerat pictures without people or shadows may be reused by viral, legends and kahani videos (never holy places: Kaaba, masjid, Quran, Makkah/Madinah; never Wafa/Trader/brands).
  - ~~The 11:07 PM Seerat render waits until 00:01 PKT~~ VOID (2026-12-21): it renders at 11:07 PM like every other video.
- Paid ElevenLabs pictures are OFF (`XI_IMAGES=1` only if the user asks).
- Check both with `python3 auto/library.py budget`.
- So: reuse saved pictures first everywhere. New pictures go first to scenes that cannot be reused (family movie characters, Qasas shadows).

## Daily ElevenLabs budget (old heading, now 16,000 credits — see above)
- `auto/credits_ledger.json` counts every paid ElevenLabs call by Pakistan date (exact cost when ElevenLabs
  reports it, else an estimate). Check with `python3 auto/library.py budget`.
- **Voice is essential** and is always made (it is what the user wants most).
- Extras (Veo clips ~600 credits per second, new sound effects, new music) are made only while the day's
  spending stays under 20,000 − 6,000 (6,000 kept for the day's narrations). Past that: Veo → free motion,
  sound → nearest saved sound (or none), music → a saved track. Nothing fails because of the budget.
- Commit `auto/credits_ledger.json` with every render, or the next task will not know what was spent.
- Set `EL_DAILY_BUDGET` only if the user changes the number.

## Images: `auto/assets/img/` (in git; the render cache is not)
- **🔒 AUTO-REUSE ON EVERY PAGE (user 2026-12-18: "jo use ho sake, dobara use karo, kam credit lo"):** when no
  exact match or `reuse_img` exists, `cinema_engine` ranks the saved pictures by word overlap
  (`library.similar_candidates`) and Gemini looks at the best 4 with their descriptions (`pick_similar`, a cheap
  text+vision call, no image made). A saved picture is used only if it shows the SAME main subject and setting
  (ruby ≠ agate, clouds ≠ mountains); if unsure, a new one is made. Never for scenes with characters or shadows, never
  a picture with characters, Seerat only from Seerat, never the same picture twice in one video. Put
  `"reuse": false` on a scene that must get a new picture. Cartoons are drawn in code and cost no image credits.
- Every new scene image is copied here with its description (`auto/assets/img/index.json`). Before any image
  is made, the engine reuses the saved one if the scene description, group, shadow flag and characters match.
- While writing a script, look for usable pictures first: `python3 auto/library.py img desert night`.
  For general shots (sky, desert, sea, a town street, a lamp, a book, rain, mountains, a mosque from outside)
  put `"reuse_img": "<file name>"` in the scene instead of a new `img` (keep `img` too as the description).
  Make new pictures for the story's own moments.
- Groups: qasas, seerat, legends, neki. Seerat takes only Seerat pictures (no people, ever); the engine refuses
  anything else. A shadow picture only goes on a shadow scene of the same prophet's story.
- Never reuse a picture whose people/characters belong to another story.

## Sound effects: `auto/assets/sfx/`
- Before making a new sound the engine looks for one with nearly the same words (≥ 50 % overlap) and uses it.
  Search: `python3 auto/library.py sfx rain`. Prefer writing an `sfx` text that matches a saved one.

## Music and characters
- Music tracks (`auto/assets/music`) and character portraits (`auto/assets/chars`) are always reused.
  Reuse a character name from an earlier episode when it is the same kind of person.

## When Gemini credit is empty (user 2026-12-20: "jo tasveerein hain unse banao")
- Do not wait for a Gemini top-up. Build videos from the saved pictures.
- cinema_engine, seerat_engine and wafa_engine do this by themselves. If a new picture fails, they take the closest saved picture from `auto/assets/img/` (word match) and log `OFFLINE reuse ... check this frame`.
- Always look at those frames. If one does not fit the line, set `"reuse_img"` on that scene by hand (`python3 auto/library.py img <words>`) and render again.
- Never guessed: scenes with characters or a shadow. The engine stops there, so pick a picture by eye or change the scene to a no-people shot.
- Seerat uses Seerat pictures only. Islamic pictures (seerat/qasas/neki) never go to Wafa, Trader, viral or brand videos.
- ElevenLabs fallback images (~612 credits each) are allowed only while the daily budget has room.
