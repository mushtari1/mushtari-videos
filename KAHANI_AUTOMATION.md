# Daily Fajr Kahani — Mushtari Neki

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**TREND PICK (user 2026-12-27):** read auto/trend_picks.json first (TREND_AGENT.md); for Neki use its `neki` hook style (the format that got the most reach on FB/IG/YT). Series order and all Islamic accuracy rules stay as they are.


> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

> **PAUSED since 2026-12-12 (user's choice):** the Fajr slot now runs the Seerat-un-Nabi series (`SEERAT_AUTOMATION.md`). Use this file only if the user asks for a Bukhari kahani again. K001 and K002 are posted; the next one is K003.

A second daily video on Mushtari Neki, separate from the 4:40 PM Qasas ul Anbiya episode: ONE short emotional story in warm 3D-cartoon stills, the user's chosen style (2026-12-12, from a reference reel). **Since 2026-12-12 (user's request) every story comes from SAHIH BUKHARI**: a qissa that Rasool Allah (SAW) told about people before us, or a seerat incident told with scenery only. Reply/notify in **Roman Urdu**.

Targets (same as Neki): YouTube Mushtari Neki `178188`, Instagram @mushtarieneki `17841442568883333`, Facebook Page "CHALO NEKI KE TARAF" `1531020293434977` (facebook_organic).
NEVER post to afrozmerchant (17841402361889169) or YouTube 172109, nor to the Wafa/Trader accounts.

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core || true
pip install --break-system-packages -q edge-tts   # fallback voice only
```
Attach `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos. The engine downloads its fonts itself.
Keys come from the proxy: Gemini (pictures, no ElevenLabs credits) and ElevenLabs (voice; music/sfx are reused from auto/assets). Never print keys.
**Before posting, read `GROWTH.md` and apply its caption/hashtag/first-comment/YouTube-SEO rules.**

## 1. Pick the story
`auto/kahani_plan.json`: if a story has status `rendered`, just post it (video at `kahani/<id>-<slug>.mp4`). Otherwise take the FIRST `todo` entry. Each entry names its hadith (`source`) and the saved text (`hadith_file`, Urdu + English). READ that file fully before writing. If fewer than 5 `todo` entries remain, add new Bukhari stories exactly as the plan's `note` says (download the text, check the story is really in it, save it in auto/hadith/bukhari/, add the entry) and commit.

## 2. Write the script → `auto/kahani/<id>-<slug>.json`
Copy the format of `auto/kahani/K001-chori-ki-roti.json` exactly (read it first):
- `title`: 1-2 short Roman Urdu hook lines for the top bar; write the 1-2 key words in CAPS (they turn yellow), e.g. ["Ek CHORI ki hui ROTI ne", "zindagi badal di"].
- `ref`: "Sahih Bukhari <number>" (shown on every picture).
- `setting`: for stories of earlier peoples (Bani Israel etc.) use "ancient Middle-Eastern setting of long ago, people in simple old-time robes, turbans and head-scarves, mud-brick villages, desert, wells, camels, oil lamps" (no modern things). Leave it out only for a present-day Pakistani setting.
- `characters`: 1-3 recurring people, each one precise description (age, face, beard/hair, clothes and colours). Reuse keys in `chars` of each scene so faces stay the same.
- **Character library (user's request):** every new character sheet is saved automatically in `auto/assets/chars/kahani/` (`index.json` lists name, description, first story). Before writing new characters, read `index.json`: if a saved character fits (same kind of person, same era), reuse it with `"<key>": "lib:<library name>"`. Always commit `auto/assets/chars/kahani/` with the video.
- 14-17 `scenes`, ~4-6 s each: `text` = Urdu narration (Urdu script, short sentences, emotional, natural spoken Urdu, dialogue allowed inside the story), `roman` = the SAME line in Roman Urdu (caption), `hl` = 1-3 key words (lowercase) to colour yellow, `img` = English picture prompt (who, doing what, where, light, emotion; no text in picture), optional `chars`, optional `sfx` (short English sound prompt, 2-4 scenes only).
- Story arc like the reference: strong hook in the first line → struggle → turning point → emotional twist/reveal → one-line sabaq (moral, voiced "Is kahani se hamein ye sabaq milta hai: ...", सबक without nukta) →
  - Scene 1 (or 2) says where it comes from, e.g. "رسول اللہ صلی اللہ علیہ وسلم نے ایک قصہ سنایا…" / roman "Rasool Allah (SAW) ne ek qissa sunaya…". The last scene before the outro may say "(Sahih Bukhari <number>)".
  - (outro is fixed: "ایسی اور کہانیوں کے لیے، مشتری نیکی کو فالو کریں۔").
- Total ~180-210 Urdu words. The engine fits the voice to ≤ 88 s automatically, but do not write much more.
- `voice` "amjid" (Amjid, documentary narrator — the user's voice for ALL pages since 2026-12-12 evening), `music` "sad" or "calm".
- **Rules (strict):**
  - Follow the saved hadith text: same people, same events, same order, same ending. You may add description (place, weather, feelings, faces) to make it a story, but NO new events, NO new speeches, and NEVER put invented words in the mouth of Rasool Allah (SAW). Words the hadith quotes (e.g. "Allah hi gawah kaafi hai") keep their meaning exactly. The sabaq comes from the hadith itself.
  - NEVER depict Rasool Allah (SAW), any prophet, any angel, the Prophet's family or the Sahaba: no figure, no back view, no silhouette, no glowing face, no hand. Where the hadith has an angel or Allah speaks, show only the ordinary people/animals/places and narrate those words. Seerat stories (entries marked SCENERY ONLY): pictures with no people at all.
  - Only Sahih Bukhari; no other hadith, no weak or invented narrations, no Israiliyat beyond the hadith text. Family-friendly wording (e.g. "ek gunahgar aurat"); no violence or blood shown; no politics/sectarian topics.
  - If unsure whether something is in the hadith, leave it out.

## 3. Render
`cd auto && python3 kahani_engine.py kahani/<file>.json ../kahani/<id>-<slug>.mp4` (≈10-15 min: pictures come one by one from Gemini). It prints the length; must be 70-88 s (trim/add a line and re-run if not — finished pictures and voice are cached in auto/cache/kahani/<id>/).
Look at 4-5 frames (`ffmpeg -ss <t> -i <mp4> -frames:v 1 x.jpg` + Read): same faces across scenes, no text inside pictures, nothing odd (extra fingers, broken faces). If a picture is bad, delete `auto/cache/kahani/<id>/i<k>.png`, adjust that scene's `img`, re-run.

## 4. Publish (public link)
Commit + push the mp4 + json (`git -c push.negotiate=true push origin HEAD:main`). URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/kahani/<file>.mp4`

## 5. Post (Windsor.ai)
- Instagram `create_video_post` (17841442568883333), share_to_feed true. Caption: hook line + 2-3 line Roman Urdu summary without the twist + "Sabaq: <moral>" + "📖 Sahih Bukhari: <number>" + "Aisi kahaniyan roz Fajr ke waqt — follow karein @mushtarieneki 🤍" + hashtags (#SahihBukhari #Hadees #HadithStory #IslamicStory #SabaqAmozKahani #UrduKahani #MushtariNeki #Reels + GROWTH.md Neki set).
- Facebook `create_reel` (1531020293434977) with the same caption + #ChaloAaoNekiKiTaraf.
- YouTube `upload_video` (178188), public, category 22, made_for_kids false, title = `yt_title` + " #shorts", Roman Urdu description + hashtags. If YouTube returns a daily-limit error, skip it and report.
- Instagram Story with the same video if ≤ 60 s, else a story JPEG of a strong frame (see AUTOMATION.md "Story + daily report").
If one platform fails, still do the others.

## 6. Finish
Set the story's status to `posted` in kahani_plan.json (date, IG media id, YouTube URL, FB post id), commit, push. Send the user a short Roman Urdu summary (story name, links per platform, errors).
