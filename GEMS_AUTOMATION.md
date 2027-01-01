# Mushtari Gems — daily "Aaj ka Pathar" reel (Instagram @mushtarigems)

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


**YOUTUBE (2026-12-19, user: "dono pe jainge gems ke post"):** every Gems post now goes to Instagram AND the MUSHTARI GEMS YouTube channel (Windsor youtube **222732**, public, made_for_kids false, category 26). G001, G002 and AD001 were uploaded there on 2026-12-19.

**ONE STONE A DAY, ONE AFTER ANOTHER (user 2026-12-19: "yellow sapphire, neelam, jitne bhi pathar hain ek ek karke daalte jao"):** order in gems_plan.json is Moti, Pukhraj, Neelam, Marjan, Feroza, Zamurrad, Heera, Durr-e-Najaf, then G011-G020. Ads and the collection reels (GEMS_COLLECTION.md) do NOT count for this guard.


**JUMMA (2026-12-18):** the Friday cinematic hadith video (JUMMA_AUTOMATION.md) is posted to this account too, but it does NOT count toward the one-post-per-day guard: the daily post still goes out on Friday.

ADS (2026-12-18): entries with id AD### in gems_plan.json are ads (not stone episodes). Skip them when choosing the next episode, but they DO count for the one-post-per-day guard. AD001 website ad posted 12:10 PM 2026-12-18, so G003 Moti moves to 2026-12-19.

**SPOKEN CTA (user 2026-12-24): every stone video ends by SAYING both: WhatsApp karein AND visit Mushtari Gem Jeweller dot com (see the outro in section 2).**

SPOKEN WEBSITE (user 2026-12-18): bolte waqt domain hamesha English letters mein likho: "Mushtari Gem Jeweller dot com" (Urdu "جیم" TTS mein 'jeem' banta hai = GALAT). "زائچہ" ko "زائچہ بنوانا" jaisi line mein rakho (akela "پورا زائچہ چاہیے" 'jaiza' suna gaya). Render ke baad ElevenLabs speech-to-text (scribe_v1) se line check karo.

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.
**HOOK THAT WORKS (growth data 2026-12-17):** G002 Yaqoot got 1755 IG views (6x Aqeeq) with the hook "<stone> — woh pathar jis ka naam Quran Majeed mein aaya" / "mashhoor baatein vs sach". Line 1 of the caption and the first 2 s of the video should use this pattern (only when the Quran/Sahih mention is real; otherwise "<stone> ke baare mein 3 baatein jo log ghalat samajhte hain").

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

**Reuse first + daily budget: read `REUSE_AND_BUDGET.md` before rendering.** Reply/notify in **Roman Urdu**.

User's request (2026-12-17): every day ONE reel about ONE gemstone: where it comes from, its Islamic mention (only
what is authentic), and at the end a ring design. NO prices. Post to Instagram **@mushtarigems** (Windsor instagram
**17841415252777362**) ONLY. (YouTube/TikTok for Gems are not connected: the Windsor Basic plan is full. Never post this
to Neki, Wafa, Trader, Cartoons or the personal accounts.)

**🔎 "LOG KEHTE HAIN… MAGAR SACH KYA HAI?" IN EVERY STONE VIDEO (user 2026-12-26: "stone ke upar wo bolte hain na, par sach kya hai, ye aap 2 video mein nahi daal rahe, ye bhi daalna kal se"):**
- TEMPLATE = the first video, auto/gems/G001-aqeeq.json (user 2026-12-26: "jaise Aqeeq ki video banayi thi ke sach kya hai, ye har video mein hona chahiye"; he chose ONE stone a day, in plan order G010 Durr-e-Najaf → G020 Garnet). Follow its flow: hook "… Magar sach kya hai?" → names → how it forms → where it comes from → what the Quran / Sahih Bukhari / Muslim really say (or that they say nothing) → which popular sayings have NO sahih source (named, e.g. Mauzoo'at) → how to spot the real stone → today's silver design.
- **GROWTH 2026-12-28 (7-day data):** the two top Gems reels are the "fear" myths Neelam ("jise log khatarnak pathar kehte hain") 5,425 views and Marjan ("Quran mein do baar aaya") 4,685; Katela ("nasha nahi chadhta") had 215 views after 3.5 h, Durr-e-Najaf 1,441 in a day. For the saying in scene 1 and caption line 1, prefer the stone's most-feared or most-argued saying (khatarnak / rang badle to musibat / Quran mein zikr) over a mild one; still debunk it, never claim protection from nazar/hasad/jadoo.
- Scene 1 (hook) MUST be in this form: "<stone>… log kehte hain <the most popular saying, e.g. qismat badalta hai / musibat taalta hai>. Magar sach kya hai?"
- Then a clear "LOG KEHTE HAIN vs SACH" part of 2-3 scenes: each scene starts "Log kehte hain: …" and the next sentence starts "Sach: …"
  (Islamic status from the Quran / Sahih Bukhari / Muslim or the grading source, or the science/lab fact). At least 3 popular sayings per stone
  (powers, health, luck, "rang badle to musibat", "har kisi ko raas nahi aata", fake-test myths such as "asli pathar garam nahi hota").
- Caption line 1 uses the same pattern: "<Stone> — log kehte hain <saying>… magar sach kya hai? 3 baatein jo log ghalat samajhte hain!", and the caption lists
  "❌ Log kehte hain: … ✅ Sach: …" three times.
- Never present a saying as true; no fate, health or money promises.

## Hard rules (truth first)
- **Islamic part only from the Quran, Sahih Bukhari / Sahih Muslim and well-known commentaries (Nawawi, Ibn Hajar).**
  Download and READ every hadith you cite (`https://raw.githubusercontent.com/fawazahmed0/hadith-api/1/editions/eng-bukhari.min.json`,
  `eng-muslim`, `ara-muslim`; search the text, note the number). Quran mentions: e.g. yaqoot and marjan (Ar-Rahman 55:58),
  lu'lu' and marjan (55:22), lu'lu' (52:24, 56:23, 76:19). Quote ayat only by reference + short Urdu meaning.
- **If a stone has no authentic Islamic mention, SAY SO plainly** ("is pathar ke baare mein koi sahih riwayat nahi milti")
  and talk only about its history and beauty. Popular sayings about a stone's powers (luck, rizq, healing, ghurbat door)
  are named only to say they are not authentic, with the source of that grading (Ibn al-Jawzi al-Mawdu'at, Albani
  al-Silsila al-Da'ifa, dorar.net) — never present them as true. No promises that a stone changes fate, health or money.
- "Who wore it in Islam": only the Prophet's (SAW) ring facts from Sahih hadith (silver ring, Habashi stone: Muslim 2094;
  stone of silver: Bukhari 5870; gold rings forbidden for men: Bukhari 5863/5864). Never invent stories about Sahaba or
  imams wearing stones. NEVER depict the Prophet (SAW), Sahaba, angels or the Prophet's family; no "his ring" picture —
  show closed books, lamps, landscapes, the stone itself.
- Geology/origin facts from 2+ reliable web sources, listed in `"sources"`.
- No prices. Ring design at the end is an ORIGINAL design (no brand look-alikes).

## 1. Pick
`auto/gems_plan.json`: if an episode is `rendered`, post it. Else take the FIRST `todo`. Keep 5+ `todo`; add stones from
the list in the plan's `ideas` when running low.

## 2. Write → `auto/gems/<id>-<slug>.json`
Copy the format of `auto/gems/G001-aqeeq.json` exactly (look, handle @mushtarigems, voice **Laksh `X0Kc6dUd5Kws5uwEyOnL`**
(the Afroz Merchant voice, user's choice 2026-12-17), music "calm" 0.18, `series` "آج کا پتھر", `part` "پتھر نمبر <n>"
in Urdu digits, `subs` true with roman + hl). 10 scenes + outro, 60-85 s:
hook (the surprising truth) → names (Urdu/English/Arabic) → how it forms → where mined → Islamic mention (or "no sahih
riwayat") → a popular saying and its real status (if any) → how to tell real from fake → **ring design** (last scene,
`veo` slow turn: silver for men, a fitting design) → outro (user 2026-12-24: "aise hi pathar ke liye WhatsApp karein ya Mushtari Gem Jeweller ki website visit karein, ye bhi aakhir mein bol diya karo"): `text` "ایسے ہی پتھر یا انگوٹھی کے لیے WhatsApp کریں، یا Mushtari Gem Jeweller dot com visit کریں۔ follow کریں، روز ایک نیا پتھر۔", `say` the same with the domain in English letters ("Mushtari Gem Jeweller dot com", never Urdu "جیم"), `roman` "Aise hi pathar ya angoothi ke liye WhatsApp karein, ya Mushtari Gem Jeweller dot com visit karein. Follow karein, roz ek naya pathar.", hl ["whatsapp","website","follow"]; STT-check this line after every render
with `big1` "آج کا پتھر", `big2` = stone name, `line` "واٹس ایپ ۰۳۲۵۱۵۵۶۶۶۶". Pictures: stones, mines, landscapes,
jeweller's tools; no faces, no text, no logos. `reuse_img` where a saved picture fits (`python3 auto/library.py img agate`).

## 3. Render
`cd auto && nohup python3 cinema_engine.py gems/<id>-<slug>.json ../gems/<id>-<slug>.mp4 > <log> &` and wait until the log
shows `OK` (do not end the turn while it runs). `LENGTH OK` must show. If "voice failed", stop. Look at 8-10 frames.
Story JPEG: `ffmpeg -ss 2 -i gems/<id>-<slug>.mp4 -frames:v 1 -q:v 3 gems/<id>-story.jpg`. Commit + push.

## 4. Post (Windsor)
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series gems --title "<hook, 2-3 lines, *key line*>" --badge "Aaj Ka Pathar · <n>" --out covers/gems/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Check `get_action_history` (instagram, account 17841415252777362) so nothing is posted twice.
URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/gems/<id>-<slug>.mp4`.
`instagram_create_video_post` (REELS, share_to_feed true). Caption (Roman Urdu + a little Urdu): hook line, 3-4 short
facts, the Islamic point with its reference (e.g. "Sahih Muslim 2094"), "Asli pathar / anguthi ke liye WhatsApp
0325-1556666", "Apna pathar janiye: mushtarigemjewller.com", "Follow @mushtarigems — roz ek naya pathar", 6-8 hashtags
(#gemstones #<stone> #aqeeq-style tag #mushtarigems #pakistan #jewellery #rings #islamicknowledge). Then a first comment
(a question: "Aap kaun sa pathar pehnte hain?"). Story with the story JPEG (`create_story`).
Set the episode `posted` (date, ig_media_id), commit, push. Notify the user (Roman Urdu, 2-3 lines).

**TALAFFUZ ENGINE for Pathar Ki Nazakat (user 2026-12-28, "talaffuz ka engine lagao"):** every scene and the outro get a Devanagari
"say" (Urdu sounds with nukta ख़ ज़ फ़ क़; text stays Urdu for subtitles and the gate). Before rendering run
`cd auto && python3 talaffuz_run.py gems_nazakat/<id>-<slug>.json`: it makes each line in Laksh's voice, listens to it and remakes
wrong lines (max 3 takes); then render with cinema_engine (it reuses the checked takes). Keep the voice at natural speed:
if the engine says "voice fitted ... (x1.1+)", shorten the lines instead of letting it speed up.
