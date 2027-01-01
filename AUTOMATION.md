# Daily Islamic Short — Mushtari Neki (runs once daily 4:40 PM PKT — ONE next episode per day)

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


**🔒 "FREE" TALAFFUZ IN EVERY VIDEO (user 2026-12-29: "Free ka talaffuz sahi karo", "Sab mai ye talaffuz sai rakhna"):** write free as फ्री (NO nukta). With the nukta (फ़्री) Laksh says "phari". `cinema_engine.voice()` swaps it automatically for every engine.

**🔒 TALAFFUZ CHECK BEFORE EVERY POST (user 2026-12-21, after Qasas 011 Hood part 1: "Neki ki post karne se pehle talaffuz check karke phir kiya karo"):** every render task (Neki first: Qasas, Seerat, Neki kahani, Jumma; and all other channels) MUST, after the mp4 is made, run ElevenLabs speech-to-text (`curl -s -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: ${ELEVENLABS_API_KEY:-proxy-injected}" -F model_id=scribe_v1 -F language_code=urd -F file=@<mp3>`) on the final audio and compare it word by word with the script. Any word heard wrong (e.g. naahaq→badhkar, but-parasti→bad-parasti, اس/اُس is→us, دیں dein→deen, Hira→Hara, miskeen→muskeen, ulama→ilma, an unclear 'Part 1') gets a Devanagari-with-nuqta `say` line on that scene; delete that scene's v{k}.mp3, .key, .fit.mp3 and all p*.mp4, re-render and run STT again until it is clean. Only then mark the part `rendered`. Names STT always mishears (Mushtari→Mustari) are fine. A video that was not STT-checked is NOT ready to post.**

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

**Reuse first + daily budget (2026-12-16): read `REUSE_AND_BUDGET.md` before writing or rendering. Search saved pictures/sounds (`python3 auto/library.py img <words>`), use `reuse_img` for general shots, keep ElevenLabs to ~16,000 credits and Gemini to $1.50 a day (voice first; user 2026-12-20), and commit `auto/credits_ledger.json` and `auto/assets/` with the render.**

Targets: YouTube Mushtari Neki channel, Instagram @mushtarieneki, Facebook Page CHALO NEKI KE TARAF.
NEVER post to afrozmerchant (Instagram 17841402361889169) or YouTube 172109 — those are the user's personal accounts.

Read this whole file, then do the steps. Reply/notify in **Roman Urdu**.

## 0. Setup (fresh session every time)
```
apt-get update -q && apt-get install -y -q fonts-noto-core || true
pip install --break-system-packages -q edge-tts   # only a fallback voice
```
Repo: attach `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos.
Engine (since 2026-12-12): **`auto/cinema_engine.py`** (cinematic style the user chose from a reference video). It downloads the Nastaliq font itself if missing.
Keys: images use the Gemini key (proxy injects it for generativelanguage.googleapis.com, no ElevenLabs credits). Voice, music, sound effects and Veo clips use ElevenLabs (proxy injects the key for api.elevenlabs.io). Never print keys.
The old `auto/engine.py` (cartoon Baba, subtitle boxes) is no longer used for Neki.

**Before posting, read `GROWTH.md` and apply ALL its rules (caption formula, hashtags, first comment, YouTube SEO, hook).**

## 1. Pick the episode
Open `auto/plan.json`. Take the FIRST episode whose status is `rendered` (video already at `islamic/<id>-*.mp4`) or else `todo`.

The plan lists all prophets in **chronological order** (Adam → Idris → Nuh → Hud → Salih → Ibrahim → Lut → Ismail → Ishaq → Yusuf/Yaqub → Ayyub → Shuaib → Musa/Harun → Dawud → Sulaiman → Ilyas → Al-Yasa/Dhul-Kifl → Yunus → Zakariya → Yahya → Isa). Keep this order; do not reorder or skip.
When the last part of one prophet's series is made, its outro teases the NEXT prophet in the list (e.g. "کل سے حضرت ادریس علیہ السلام کا قصہ"). Single-part series have `part` = "مکمل قصہ".

**When no `todo`/`rendered` episode is left:** do NOT invent a new series. Post nothing that day and notify the user (Roman Urdu) that the Qasas ul Anbiya series is complete and ask which series to start next.

## 2. Write the script (only if status = todo)
Create `auto/episodes/<id>-<slug>.json` in the format of `auto/episodes/003-adam-4.json` (read it first):
- Top fields: `id`, `series`, `title`, `subtitle`, `part`, `source`, `handle` "@mushtarieneki", `yt_title`, `refs`, `voice` ("amjid" = Amjid, Urdu documentary narrator: the user's chosen voice for ALL pages since 2026-12-12 evening — always use "amjid"; "khair" was the earlier voice), `music` ("suspense", "calm", "epic", "sad" — pick the story's mood; tracks are reused from auto/assets/music), `characters`.
- 12-13 scenes + outro, Urdu (Urdu script). Narration total ~80-85 s (each line ~1 sentence, max ~22 words). User's rule: video must be 80-88 s (Facebook Reels limit 90 s).
- **scenes[0] is the HOOK** (like the user's reference video): open with the most striking moment of today's story in one short line, then "حضرت … علیہ السلام کا قصہ، پارٹ N۔". The engine shows the title small at the top for the first 4 s; there is no separate title card.
- Each scene: `text` (Urdu narration), `img` (English image prompt: what is in the shot, mood, light), `move` (in, out, left, right, up, down), `fx` (dust, embers, sand, rain, stars, light, none), `sfx` (short English sound-effect prompt, e.g. "crowd murmuring in a stone palace hall"; reused from auto/assets/sfx when the same prompt was used before), optional `chars` (list of character keys), optional `sticker` ("follow" on scene 4, "like" on a later scene).
- **`veo` (real moving video) on only 2-3 key scenes** (hook and climax; prefer scenes where a character or object visibly moves): English motion prompt, e.g. "The king slowly rises from his throne, his robe sways, torches flicker". The engine animates at most 3 (credit rule: ~2,500-5,000 ElevenLabs credits per clip). All other scenes get free motion.
  - AUDIO (user 2026-12-14: "music ki awaaz kam rakho taake jo bol rahe ho wo sunai de"): the engine default is now music 0.15 and sfx 0.3 with strong ducking under the voice. Do NOT set a higher music_volume/sfx_volume on Neki/Seerat episodes. Never use recorded naats or songs of real artists (copyright); only our own generated tracks.
  - LATER (user 2026-12-13): when he upgrades his ElevenLabs plan, he wants a "full film" (most scenes moving, characters walking and talking). Until he says so, keep MAX_VEO = 3.
- `characters`: ordinary story people who appear in several scenes (kings, magicians, crowds, workers, ships' crews …), key → one English description (age, face, beard, clothes, colours). The engine makes one reference portrait per key in `auto/assets/chars/` and keeps them identical in every scene and later episodes (reuse the same key for the same person, e.g. "firaun").
- Outro: `text`, `big1`, `big2`, `line` ("پارٹ N+1 جلد آ رہا ہے"), `img_from_scene` (index of a calm scene to reuse as background).
- **Part naming (user's standing rule):** always "پارٹ 1، پارٹ 2…" in `part`, the hook line, outro text and `line`. NEVER حصہ اوّل / دوم.
- Content strictly from the episode's Quran refs; paraphrase faithfully; "علیہ السلام" after prophets' names; no invented dialogue, no israiliyat, no sectarian points. End with a short moral + teaser.
- **Prophets: since 2026-12-13 (user's own decision) a prophet may appear ONLY as a pure black, flat, featureless SHADOW** (a dark shape against bright light, small in a wide shot): set `"shadow": true` on that scene and describe him in `img` as "a lone man seen only as a pure black featureless shadow shape against the bright light". The engine then uses GUARD_SHADOW, has Gemini check there is no face, and never animates that scene with Veo (no `veo` on shadow scenes). NEVER a face, eyes, skin, clothing detail, glow or halo. Still NEVER shown in any form (not even a shadow): Prophet Muhammad ﷺ, his family or companions, angels, Maryam (AS), and prophets' family (Adam's sons, Nuh's son, Yusuf's brothers, Ibrahim's family): use objects, landscapes, crowds seen from far. Other people (Firaun, Namrud, magicians, the people of Aad/Thamud, crowds, an ordinary man from behind making dua) may be shown.
- Set `source` to "ماخذ: قرآن مجید، سورۃ <name>" (no digits), `yt_title` in Roman Urdu with "Part N".
Re-read the script once against the refs before rendering.

## STYLE UPDATE 2026-12-13 (user's reference video "Ibrahim aur aag"): ROMAN URDU SUBTITLES + DIALOGUE
The user wants EVERY Neki story video in this style from now on. On top of section 2:
- Top field `"subs": true` and every scene + the outro get `"roman"` (the same line in Roman Urdu, simple spelling) and `"hl"` (1-3 key words of the roman line, lower case, shown in yellow). The engine shows ~5-word Roman Urdu subtitle chunks in the lower third, timed to the voice.
- Dialogue: lines spoken by ORDINARY characters (kings, chiefs, idol-worshippers, Firaun, magicians, crowd leaders) are written as their own scene in first person with `"voice": "VJLzaEMetiY2qW89X7GM"` (Naqi: deep, angry chief) or `"voice": "kamran"` (dramatic), so they sound like a different person, like the reference. The narrator ("amjid") speaks everything else.
- A PROPHET's (or his family's) words are NEVER given to another voice actor: the narrator reports them ("آپ نے فرمایا: …"), exactly from the Quran.
- Hook first (scene 0), then the drama with 2-4 short dialogue lines, the miracle/climax with a `veo` clip, a one-line sabaq, outro with a follow call. Use `"voice_speed"` (e.g. 1.05 or 1.0) to land in 80-88 s.
- Look stays photoreal cinematic; crowds, kings and places may be shown; a prophet only as a pure black featureless shadow (`"shadow": true`, see section 2), never a face or a glowing face like in the reference.
- User 2026-12-13: "baqi qirdar bolein": the ordinary characters carry the drama in their OWN voices (3-6 dialogue scenes per episode: the disbelieving chiefs, the king, the crowd, the magicians), each line taken from what the Quran reports they said (no invented speech). The narrator only links the scenes and reports the prophet's words.
- Example: `auto/episodes/specials/ibrahim-aag.json` (STYLE SAMPLE only, video islamic/specials-ibrahim-aag.mp4: do NOT post it; the Ibrahim story is posted later in series order with its own script).
- Scene images are auto-checked by Gemini (upright, single picture, no collage) and regenerated up to 3 times.

## 3. Render
`cd auto && python3 cinema_engine.py episodes/<file>.json ../islamic/<id>-<slug>.mp4` (≈4-8 min; Veo clips take a few minutes). It prints the length: if outside 80-88 s, add or trim a line and run again (finished images/clips/voice are cached in auto/cache/<id>/, so a re-run costs almost nothing). View 4-5 frames (`ffmpeg -ss <t> -i <mp4> -frames:v 1 x.jpg` + Read): check no angel/holy figure appears and a prophet is at most a pure black faceless shadow on a `shadow` scene, no text in the pictures, faces look natural. If a picture breaks a rule, delete `auto/cache/<id>/i<k>.png` (and `c<k>.mp4`), fix that scene's prompt and run again.
Commit any new files in auto/assets/ (music, sfx, chars) so later runs reuse them.

## 4. Publish (public link)
Commit + push the mp4 and episode json (`git -c push.negotiate=true push origin HEAD:main`).
URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/islamic/<file>.mp4`

## 5. Post (Windsor.ai connector)
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series qasas --title "<hook, 2-3 lines, *key line*>" --badge "Qasas ul Anbiya · <n>" --out covers/neki/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
- YouTube: post ONLY to the **Mushtari Neki** YouTube channel. YouTube account `178188` (mushtarineki@gmail.com). If Windsor returns a daily upload limit error, skip YouTube and mention it in the summary (free plan = 1 YouTube upload/day for all channels). Action `upload_video`, privacy `public`, category `27`, made_for_kids false, title = yt_title + " #shorts", description in Roman Urdu with ayah refs + hashtags (#MushtariNeki #QasasulAnbiya #IslamicStories #Islam #Quran #IslamicShorts #shorts).
- Instagram: post to Mushtari Neki, account `17841442568883333` (@mushtarieneki). Action `create_video_post`, share_to_feed true, Roman Urdu caption + hashtags. If the account is listed under inactive_accounts, skip it and tell the user to reconnect it.
- Facebook Page "CHALO NEKI KE TARAF": connector `facebook_organic`, account `1531020293434977`, action `create_reel` (video_url + description, add #ChaloAaoNekiKiTaraf).
If one platform fails, still do the others and report the error.

## 6. Comments
Read new comments (last 48 h) on Mushtari Neki Instagram, the Facebook Page and the Mushtari Neki YouTube channel. Reply briefly and politely in Roman Urdu to genuine comments/questions (JazakAllah, answer simple questions from the Quran story). Skip spam/abuse (hide spam on Instagram with hide_comment). Never argue about religion; never give fatwas — suggest asking a qualified aalim.

## 7. Finish
Update the episode status to `posted` in plan.json (add date + YouTube URL + IG media id), commit, push.
Send the user a short Roman Urdu summary (always Roman Urdu, never Hindi/Devanagari): kaunsa part post hua, YouTube link, IG ho gaya ya nahi, kitne comments ka jawab diya.

## Story + daily report (added)
- **Instagram Story:** after the Reel is posted, also post a Story on the SAME Instagram account with action `create_story`.
  - If the video is ≤ 60 s: `video_url` = the same mp4 URL.
  - If longer: make a 1080x1920 JPEG of a strong frame (`ffmpeg -ss 3 -i <mp4> -frames:v 1 -q:v 3 <same-folder>/<id>-story.jpg`), commit + push it, and use it as `image_url`.
- **Facebook Story:** if the video is ≤ 60 s, also run facebook_organic `create_video_story` on this brand's Page with the same mp4 URL; otherwise `create_photo_story` with the story JPEG.
- **Views report:** before writing the final summary, read yesterday's and today's numbers with Windsor `get_data` (instagram fields: account_name, media_caption, timestamp, media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved; date_preset last_2dT; only this brand's account) and YouTube (fields: video_title, views, likes, comments; account of this brand; date_preset last_7d — YouTube data lags 1-2 days). Include a 2-4 line Roman Urdu performance summary (best reel, views/likes, one tip) in the SendUserMessage.
