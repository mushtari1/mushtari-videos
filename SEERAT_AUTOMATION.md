# Daily Fajr Seerat-un-Nabi (SAW) series — Mushtari Neki (runs 5:31 AM PKT, posted around Fajr)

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


**🔒 TALAFFUZ CHECK BEFORE EVERY POST (user 2026-12-21, after Qasas 011 Hood part 1: "Neki ki post karne se pehle talaffuz check karke phir kiya karo"):** every render task (Neki first: Qasas, Seerat, Neki kahani, Jumma; and all other channels) MUST, after the mp4 is made, run ElevenLabs speech-to-text (`curl -s -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: ${ELEVENLABS_API_KEY:-proxy-injected}" -F model_id=scribe_v1 -F language_code=urd -F file=@<mp3>`) on the final audio and compare it word by word with the script. Any word heard wrong (e.g. naahaq→badhkar, but-parasti→bad-parasti, اس/اُس is→us, دیں dein→deen, Hira→Hara, miskeen→muskeen, ulama→ilma, an unclear 'Part 1') gets a Devanagari-with-nuqta `say` line on that scene; delete that scene's v{k}.mp3, .key, .fit.mp3 and all p*.mp4, re-render and run STT again until it is clean. Only then mark the part `rendered`. Names STT always mishears (Mushtari→Mustari) are fine. A video that was not STT-checked is NOT ready to post.**

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

Since 2026-12-13 the Fajr slot on Mushtari Neki is a **Seerat-un-Nabi (SAW) series**, one part per day in order of the seerah (user's choice 2026-12-12, from a reference reel). It REPLACES the Fajr Bukhari kahani (paused; `KAHANI_AUTOMATION.md` / `auto/kahani_plan.json` stay for later). The 4:40 PM Qasas ul Anbiya episode keeps running as is. Reply/notify in **Roman Urdu**.

Targets: YouTube Mushtari Neki `178188`, Instagram @mushtarieneki `17841442568883333`, Facebook Page "CHALO NEKI KE TARAF" `1531020293434977` (facebook_organic).
NEVER post to afrozmerchant (17841402361889169) or YouTube 172109, nor to the Wafa/Trader accounts.

## Look and sound (the user's reference)
Flat 2D layered-silhouette art (dark shapes against soft gradient skies, like paper-cut layers), slow camera drift, place/era label top-left (e.g. "MAKKAH · c. 570 CE"), "SEERAT-UN-NABI (SAW) · PART N" top-right, Roman Urdu subtitle with the English line under it, the deep documentary Urdu voice **Amjid** with a light echo, suspense/epic orchestral music underneath, 2-4 sound effects. All of this is built into `auto/seerat_engine.py`; do not change the look.

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core || true
pip install --break-system-packages -q edge-tts   # fallback voice only
```
Attach `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos. Keys come from the proxy (Gemini for pictures, ElevenLabs for the voice). Never print keys.
**Before posting, read `GROWTH.md` and apply its caption/hashtag/first-comment/YouTube-SEO rules.**

## 1. Pick the part
`auto/seerat_plan.json`: if a part has status `rendered`, just post it (video at `seerat/<id>-<slug>.mp4`). Otherwise take the FIRST `todo` part. If fewer than 5 `todo` remain, append the next events of the seerah in order (see the plan's note) and commit.

> **STYLE SINCE 2026-12-13 (user: "saare channel pe isi andaaz mein"):** from the next part (S002) on, render with
> **`auto/cinema_engine.py`** (photoreal cinematic, full screen, 2-3 Veo clips, Roman Urdu subtitles, music + sound effects),
> NOT seerat_engine.py. Write the episode json in the format of `auto/episodes/specials/ibrahim-aag.json` and AUTOMATION.md
> "STYLE UPDATE 2026-12-13": `"subs": true`, every scene + outro has `text` (Urdu), `roman`, `hl`, `img`, `move`/`veo`, `fx`, `sfx`;
> outro has `big1`, `big2`, `line`, `img_from_scene`. Top fields: `"id": "S002"`, `"series": "سیرت النبی ﷺ"`, `"title"` = the event in Urdu, `"subtitle": ""`, `"part": "پارٹ N"`, `"source"`, `"handle": "@mushtarieneki"`, `"voice": "amjid"`, `"music": "suspense"` or `"epic"`. Save the json at auto/seerat/<id>-<slug>.json and the video at seerat/<id>-<slug>.mp4. Dialogue voices only for ordinary non-Muslim characters (e.g. Abraha, Quraysh chiefs) and only words reported by the sources; NEVER voice or show Rasool Allah ﷺ, his family or the Sahaba (the narrator reports their words). Every image prompt must say "no figure of the Prophet, his family or companions".
> Render: `cd auto && python3 cinema_engine.py <json> <mp4>`; fix length with `"voice_speed"` (1.0-1.15). The engine prints
> "LENGTH OUTSIDE 80-88" as a hint only: for this series 70-88 s is fine.

## 2. Check the sources, then write → `auto/seerat/<id>-<slug>.json`
- For every hadith the part cites: download `https://raw.githubusercontent.com/fawazahmed0/hadith-api/1/editions/urd-bukhari/<n>.json` and `eng-bukhari/<n>.json` (Muslim: `urd-muslim` / `eng-muslim`), READ it, and check it really says what you will narrate. Save Bukhari texts in `auto/hadith/bukhari/<n>.json` (same format as the files there). If a number does not match, find the right one or drop that claim. Never cite a hadith you did not read.
- Copy the format of `auto/seerat/S001-aam-ul-feel.json` exactly (read it first): `id`, `part`, `slug`, `voice` "amjid", `music` ("suspense" or "epic"; "calm"/"sad" for gentle parts), `hook` (1-2 short Roman Urdu lines, 1-2 CAPS words turn yellow), `place` (UPPERCASE label), `yt_title`, `sources`, 15-16 `scenes` (each: `text` Urdu narration, `roman` same line in Roman Urdu, `en` English subtitle, `hl` 1-2 lowercase key words, `img` English picture prompt, optional `place` and `sfx`), `outro` (teaser for the next part: "Aage kya hua? Kal Fajr mein, Part N+1.").
- Story arc: scene 0 = the most striking moment as a hook; then the story in order; one line of sabaq near the end ("Is kahani se hamein ye sabaq milta hai: ...", say सबक without nukta); last scene leads into the next part.
- Length: about 220-230 Urdu words in total (the S001 script is the model; the engine fits the voice to ≤ 86 s and prints the length; it must be 70-88 s).
- Say "Rasool Allah ﷺ" / "Aap ﷺ" in Urdu `text`; in `roman` and `en` write "(SAW)" (the subtitle font has no ﷺ glyph).

### Hard rules (never break)
- **Never depict** Rasool Allah (SAW), any prophet, any angel, the Prophet's family (parents, grandfather, uncles, wives, children) or the Sahaba in ANY form: no figure, silhouette, back view, shadow, hand, glow or light-being. When the story is about them, the picture shows only places, sky, animals, objects or tiny anonymous crowds/armies of ordinary or opposing people. Write "no people" in the `img` prompt for such scenes.
- **Facts only from** the Quran, Sahih Bukhari/Muslim (checked as above) and mainstream seerat books (Seerat Ibn Hisham, Ar-Raheeq al-Makhtum). History that is only in seerat books is introduced as "Seerat ki riwayat hai…". Mention ikhtilaf on years/dates. No weak or popular-but-unproven stories (e.g. spider-web at Thawr, Kisra's palace shaking at the birth). No invented words for Rasool Allah (SAW).
- Respectful wording: ﷺ after the Prophet's name, (RA) for Sahaba, (AS) for prophets/angels. No violence or blood in pictures; no sectarian topics.

## 3. Render
**Fallback when Gemini images are refused (401/403):** set each scene's `img` to a key of `SCENES` in `auto/tools/silhouette_art.py` (procedural flat silhouettes: Makkah, Kaaba, houses, palms, camels without riders, tents, grave, moon/stars; scenery only) and run `python3 tools/silhouette_art.py seerat/<file>.json cache/seerat/<id>` BEFORE seerat_engine.py (it then skips the image step). Add new scene keys there when a part needs other scenery. Example: auto/seerat/S002-wiladat.json.
`cd auto && python3 seerat_engine.py seerat/<file>.json ../seerat/<id>-<slug>.mp4` (≈10-15 min). Must print `LENGTH OK` (70-88 s); otherwise trim/add a line and re-run (pictures and voice are cached in auto/cache/seerat/<id>/).
Look at ALL pictures (make a contact sheet of auto/cache/seerat/<id>/i*.png and Read it): no holy figure or companion in any form, no text inside pictures, same art style throughout. If a picture breaks a rule, delete `auto/cache/seerat/<id>/i<k>.png` and `p<k>.mp4`, sharpen that `img` prompt (e.g. "absolutely no people"), re-run. Then view 3 frames of the final mp4 to check labels and subtitles.

## 4. Publish (public link)
Commit + push the mp4 + json + any new hadith files (`git -c push.negotiate=true push origin HEAD:main`; `git pull --rebase` first if rejected). URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/seerat/<file>.mp4`

## 5. Post (Windsor.ai)
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series seerat --title "<hook, 2-3 lines, *key line*>" --badge "Seerat · <n>" --out covers/neki/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Before posting, check Windsor get_action_history: if today's part was already posted to an account, do not post it again.
- Instagram `create_video_post` (17841442568883333), share_to_feed true. Caption: hook line + 2-3 short Roman Urdu lines of what happens (no spoilers of the ending) + "📖 Maakhaz: <sources>" + "Seerat-un-Nabi ﷺ — roz Fajr ke waqt naya part. Follow @mushtarieneki 🤍" + a comment question (e.g. "Comment mein 'SubhanAllah' likhein") + hashtags (#SeeratUnNabi #Seerah #ProphetMuhammad #SeeratunNabi #IslamicHistory #MushtariNeki #Reels + GROWTH.md Neki set, 15-20 total).
- First comment (create_comment on the new media id, if the id is returned) with "Part N+1 kal Fajr mein InshaAllah 🌙" + 5 extra hashtags.
- Facebook `create_reel` (1531020293434977) with the same caption + #ChaloAaoNekiKiTaraf.
- YouTube `upload_video` (178188), public, category 22, made_for_kids false, title = `yt_title` + " #shorts" (≤ 100 chars), Roman Urdu + English description with the sources + hashtags, 10-15 tags. If YouTube returns a daily-limit error, skip it and report.
- Instagram `create_story` and Facebook `create_photo_story` with a story JPEG (`ffmpeg -ss 2 -i <mp4> -frames:v 1 -q:v 3 seerat/<id>-story.jpg`, commit + push first).
If one platform fails, still do the others. If a Windsor call times out, check get_action_history before retrying.

## 6. Finish
Set the part's status to `posted` in seerat_plan.json (date, YouTube URL, FB post id), commit, push. Send the user a short Roman Urdu summary (part name, sources, links per platform, errors).
