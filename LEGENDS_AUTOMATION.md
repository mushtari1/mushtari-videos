# Kamyabi ki Kahaniyan — Afroz Merchant daily (runs ~8:37 AM PKT, post by 9 AM)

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

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

User's request (2026-12-13): every day ONE animated video telling how a famous person became successful (often after failures), on his PERSONAL accounts, in a soft narrator voice. This REPLACES the own-photo motivation series in the 9 AM slot (`MOTIVATION_AUTOMATION.md` is paused). User's choices: 3D cartoon style (like the Kahani series), the soft voice "Laksh" X0Kc6dUd5Kws5uwEyOnL (user's pick 2026-12-13; he REJECTED his own cloned "Afroz voice" V3WJqeFFr2Js3NkpgyKp: never use it; an episode with status `hold` must not be posted), one per day. Notify/reply in **Roman Urdu**.

Targets (only these two): Instagram **afrozmerchant** (Windsor instagram 17841402361889169) and YouTube **Afroz Merchant** (Windsor youtube 172109). Never post to the Neki/Wafa/Trader/Gems accounts. (Jumma/Islamic-day posts on these accounts are a separate task.)

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core || true
pip install --break-system-packages -q edge-tts
```
Attach `mushtari1/mushtari-videos` (push), clone to /home/claude/mushtari-videos. Keys come from the proxy (Gemini pictures, ElevenLabs voice). Never print keys. If ElevenLabs is refused, stop and tell the user.
**Before posting, read `GROWTH.md`.**

## 1. Pick the episode
`auto/legends_plan.json`: if an episode is `rendered`, just post it (`legends/<id>-<slug>.mp4`). Otherwise take the FIRST `todo`. If fewer than 3 `todo` remain, add the next people from `more_people` (or other famous people with a real failure-to-success story) and commit.

## 2. Research, then write → `auto/legends/<id>-<slug>.json`
- **Research first, every time.** WebSearch + read 2-3 reliable pages (Wikipedia, Britannica, major news). Every fact in the script (years, numbers, events) must be on a page you read; list those URLs in `sources`. If sources disagree on a number, leave the number out. NO invented quotes or dialogue; a person's own well-known words only as "unke apne alfaaz mein…" and only if a source quotes them. No rumours, no private life, no politics, nothing insulting about anyone.
- Copy the format of `auto/legends/L001-elon-musk.json` exactly: `handle` "@afrozmerchant", `brand` "افروز مرچنٹ", `follow`, `voice` "X0Kc6dUd5Kws5uwEyOnL" (Laksh), `music` "rise" with `music_volume` 0.2 and `sfx_volume` 0.28 (user's rule 2026-12-13: light epic motivation music behind EVERY Afroz Merchant video; "rise" is our own original track, never use copyrighted film music like KGF), `ref` = the person's name in CAPS (shown on every picture), `title` (2 short hook lines, 1-2 CAPS words turn yellow), `yt_title`, `setting`, `sources`, `characters`, 13-15 `scenes` (`text` Urdu, `roman` same line Roman Urdu, `hl`, `img`, optional `chars`, 2-3 `sfx`), `outro` (comment question + "Kal kahani <next person> ki. Allah Hafiz.").
- Scene 0 ALWAYS starts "ہائے مرچنٹ فیملی!" / "Hi Merchant Family!" + the hook. Use "Merchant Family" once more in the sabaq line near the end. Arc: hook → childhood/start → struggles and failures (with years) → turning point → success → one-line sabaq in original words.
- **English words in ENGLISH letters inside the Urdu `text`** (user's rule 2026-12-13, for a decent accent): write rocket, fail, company, dollar, September, Merchant Family, brand and place names (Elon Musk, SpaceX, South Africa) in Latin script, e.g. "جس کے تین rocket لگاتار fail ہوئے". Writing them in Urdu letters (راکٹ، فیل) makes the voice say them with a rough accent.
- ~190-210 Urdu words; the engine keeps it ≤ 88 s (must be 70-88 s).
- **Pictures — hard rules:** NEVER use real photos of the person, never download photos of public figures. In `img` prompts and `characters` NEVER write the person's name or ask for their likeness; characters are generic invented people ("an invented character, not resembling any real person"). No company logos or brand mascots (no KFC/McDonald's logos, no Colonel Sanders look, no Facebook/Instagram/Tesla logos): show generic restaurants, phones, cars, rockets. The name appears only as the `ref` label and in narration.

> **STYLE SINCE 2026-12-13 (user: "saare channel pe isi andaaz mein"):** from the next episode on, render with
> **`auto/cinema_engine.py`** (photoreal cinematic, full screen, 2-3 Veo clips, Roman Urdu subtitles, music + sound effects),
> NOT kahani_engine.py (3D cartoon). Write the episode json in the format of `auto/episodes/specials/ibrahim-aag.json` and AUTOMATION.md
> "STYLE UPDATE 2026-12-13": `"subs": true`, every scene + outro has `text` (Urdu), `roman`, `hl`, `img`, `move`/`veo`, `fx`, `sfx`;
> outro has `big1`, `big2`, `line`, `img_from_scene`. Top fields: `"id"`, `"series": "کامیابی کی کہانیاں"`, `"title"` = the person's name in Urdu, `"subtitle": ""`, `"part": "Kamyabi ki Kahani"`, `"handle": "@afrozmerchant"`, `"voice": "X0Kc6dUd5Kws5uwEyOnL"` (Laksh), `"music": "rise"`, `"music_volume": 0.2`, `"sfx_volume": 0.3`, `"characters"` with keys like `"<id>_man"` (invented people only, "not resembling any real person"); outro `big1` "کل کی کہانی", `big2` = next person in Urdu, `line` "Roz ek kamyabi ki kahani". NO dialogue for the real person (no invented quotes): narrator only. English words in English letters inside the Urdu `text`.
> Render: `cd auto && python3 cinema_engine.py <json> <mp4>`; fix length with `"voice_speed"` (1.0-1.15). The engine prints
> "LENGTH OUTSIDE 80-88" as a hint only: for this series 70-88 s is fine.

## 3. Render
`cd auto && nohup python3 cinema_engine.py legends/<file>.json ../legends/<id>-<slug>.mp4 > /tmp/legends.log 2>&1 &` and poll the log; if it stops, run the same command again (cached pictures/voice/Veo clips in auto/cache/<id>/ are reused). Since 2026-12-13 every episode, L001 included, uses cinema_engine.py (kahani_engine.py, the old 3D cartoon look, is retired). Extract frames and look at them: no real-person likeness, no logos, no garbled text, Roman subtitles readable. Length 70-88 s.

## 4. Publish + post
Commit the episode json, mp4, plan (and any new auto/assets/chars/kahani/ sheets); push (`git -c push.negotiate=true push origin HEAD:main`). Video URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/legends/<file>.mp4`.
**Right before posting:** `git pull`, re-read `auto/legends_plan.json` and check the episode is still `rendered` (the user may have cancelled it). Check Windsor `get_action_history` so nothing is posted twice. If Windsor says the video URL is HTTP 404, the video was probably removed on purpose: pull and re-check; never work around it with a commit-pinned URL.
- Instagram `create_video_post`, account 17841402361889169, share_to_feed true. Caption: hook line, 2-3 lines of the story, comment question, "Follow @afrozmerchant — roz subah 9 baje ek nayi kamyabi ki kahani 🔥", brand pages line "Islamic videos: @mushtarieneki · Shayari: @mushtariewafa · Trading: @mushtaritrader", hashtags (big: #motivation #success #successstory #mindset #reels · medium: #urdumotivation #motivationurdu #hindimotivation #successmindset #biography #inspiration #dailymotivation · niche: #afrozmerchant #merchantfamily #kamyabikikahani + person tag e.g. #elonmusk). Then first comment (`create_comment`) with 5 other niche tags.
- YouTube `upload_video`, account 172109, public, category 22, made_for_kids false, title = `yt_title` (≤ 70 chars, ends #shorts). Description: 2-line summary + "Subscribe karein — roz subah ek nayi kamyabi ki kahani" + channel links Mushtari Neki https://www.youtube.com/channel/UCXHZ6Q3zA88bMjgmHXUodGg , Mushtari-e-Wafa https://www.youtube.com/channel/UCH2iJkWOwQypq7I3YA3aG0Q , Mushtari Trader https://www.youtube.com/channel/UC699E9PQHUGIV2jtInEI13g + "Sources:" with the episode's source URLs + 3-5 hashtags; tags 10-15 keywords.
- If one platform fails, still post the other. Set the episode `posted` (date, ig_media_id, yt_video_id), commit + push.

## 5. Report
Reply to genuine comments on earlier episodes (short, warm, Roman Urdu). Then notify the user in Roman Urdu: person, result per platform, any error.
