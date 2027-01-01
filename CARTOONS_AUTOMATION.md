# Mushtari Cartoons — daily 1-minute Islamic cartoon for kids (YouTube + Facebook + Instagram)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**TREND PICK (user 2026-12-27):** before choosing the next kids Islamic cartoon topic, read auto/trend_picks.json (written nightly, see TREND_AGENT.md) and take its `cartoons` topic if it is for today: the topic that leads this week's YouTube kids Islamic searches, told as OUR OWN story with our own characters.


> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


**🔒 DUROOD TALAFFUZ (user 2026-12-18: "Nabi Kareem sallallahu alaihi wasallam ka talaffuz har video mein sahi rakhna, check karke daalna"):** `auto/cartoon2d.py` now does this by itself: every line naming the Prophet (نبی کریم / رسول اللہ / نبی پاک / حضور) gets the full durood "صَلَّی اللّٰہُ عَلَیْہِ وَسَلَّم", and its voice is STT-checked (ElevenLabs scribe_v1). If "sallallahu alaihi wasallam" is not heard clearly it re-voices up to 4 times; if it still fails the build STOPS with "DUROOD PRONUNCIATION NOT CLEAR". Never post a cartoon whose build log lacks "durood STT ... OK" for such a line, and never bypass this check. Listen-check result goes in the episode note.


**🎨 STYLE SINCE 2026-12-18 = 2D CUT-OUT CARTOON (user decision, final: "ab se yahi post karoge, isi andaz ki video").** Engine `auto/cartoon2d.py`: Ali and Dada Abbu, rooms and props are drawn in SVG by code, NO AI images, so an episode costs only the Laksh voice (~400-1000 credits). Older lines in this guide about kahani_engine / 3D images / Veo are VOID for new episodes.
- Script: `auto/cartoons2d/<id>-<slug>.json`, format of `auto/cartoons2d/C003-khane-ka-adab.json` (title in CAPS, sub "Ali ke saath seekhein • Mushtari Cartoons", ref = the verified source, voice_speed 1.0, 5-9 lines, each line {act, text, cap}). 25-60 s.
- MORE MOVEMENT is better for kids (user): every line must have visible motion (walk-in, waving, hand to mouth, pop-up cards, camera push-in, bouncing props, sparkles). Never a still frame for more than ~1 s.
- New topics need new scenes/poses: ADD them to cartoon2d.py as new `act` branches and helper drawings (e.g. bathroom with basin for wuzu, prayer mat room, masjid courtyard, bedroom, park; poses: takbeer hands to ears, hands folded, ruku (side view), sajda (side view), dua palms up, wudu washing). Keep Ali and Dada exactly as drawn (same colours, cap, glasses, beard); never break existing acts (C003 must still render the same). Test a few stills with cairosvg before the full render, then check 8-12 frames.
- Truth: Quran and Sahih Bukhari/Muslim only, read the hadith text (raw.githubusercontent.com/fawazahmed0/hadith-api/1/editions/eng-bukhari/<n>.json) before using it; no invented hadith. Durood said in full with aerab "نبی کریم، صَلَّی اللّٰہُ عَلَیْہِ وَسَلَّم" (caption shows "(S.A.W)", the ﷺ glyph renders as a box). Arabic words the voice must say (Bismillah, Allahu Akbar, Subhanallah) go in LATIN letters in `text` ("Bismillah!") and are STT-checked; longer Arabic (Fatiha, tashahhud) is shown on screen only, never voiced. Never depict prophets, Sahaba, angels or the Prophet's family.
- STT-check every line (ElevenLabs /v1/speech-to-text, model scribe_v1) and fix mispronounced words.
- POST to all Mushtari Cartoons accounts (user 2026-12-18): YouTube 214801 (public, made_for_kids TRUE, category 27, "#shorts" in title), the Mushtari Cartoons Facebook Page (facebook_organic_create_reel) and the Mushtari Cartoons Instagram (create_video_post share_to_feed true + first comment + story with cartoons/<id>-story.jpg). Facebook Page "Mushtaricartoon" = facebook_organic **1544190658774018** (connected 2026-12-18). Instagram "mushtaricartoon" = instagram **17841467610315623** (connected 2026-12-18). C003 was the first post on all three (YT SCExVjdAPlk, FB, IG 17892999780689379). If one is not connected yet, post the others and say so in one line. Never post cartoons to other accounts. No "bell dabayein"/"comment karein" CTA (made for kids): "subscribe/follow karein aur share karein".


**MADE FOR KIDS (2026-12-18):** YouTube Studio shows 'Notices: Comments disabled, Notifications disabled' on every video of this channel. That is normal for made-for-kids content (COPPA), not a strike. So NEVER say 'bell dabayein', 'notification on karein' or 'comment karein' in a cartoon, ad, title or description; use 'subscribe karein' and 'share karein' only.


**ADS (2026-12-18):** channel ad `cartoons/ads/cartoons-ad.mp4` (builder `auto/tools/brand_ad.py cartoons`) uploaded on user approval 2026-12-18, YouTube LjOp0p1vNpQ (made_for_kids). Not an episode: the daily C-episode still goes out.

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

**🔒 TWO A DAY (user 2026-12-18: "ek subah, ek shaam"):** morning 10:13 AM (trig_013ry3vxKYF45S5uAhrEHFuH; stops if any episode is already posted today) and evening 6:13 PM (trig_013L4kbHxtMprZgWeQTNRqQR; stops at two posted today, then renders the next one for the morning). This replaces the one-post rule below.

~~ONE POST PER DAY (2026-12-17):~~ (old) before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

**Reuse first + daily budget: read `REUSE_AND_BUDGET.md` before rendering.** Reply/notify in **Roman Urdu**.

User's request (2026-12-17): every day ONE ~1-minute 3D cartoon that teaches children Islamic basics, in order: Wuzu → Namaz (in parts) → namaz times → Kalma → duas → good manners. Channel: YouTube **Mushtari Cartoons** (@MUSHTARICARTOONS), Windsor youtube account **214801**. Post ONLY there.

## Hard rules
- **Original scripts only.** The user once said "take scripts from YouTube": NEVER copy or closely paraphrase another channel's script, characters or video (copyright strikes, "reused content" demonetisation). Write your own.
- Recurring invented characters: **Ali** (7-year-old boy) and **Dada Abbu** (grandfather); a sister **Ayesha** (6, light-pink kameez, white hijab-style scarf) may join. Copy their descriptions from `auto/cartoons/C001-wuzu.json`.
- NEVER depict Rasool Allah (SAW), any prophet, Sahaba, angels or the Prophet's family. No invented hadith or quotes; if you mention a dua, use only the well-known wording (Arabic in Urdu script + short Urdu meaning) and only if you are sure of it. Keep fiqh to the steps all major schools agree on; where practice differs, stay general and add "ghar ke bade ya masjid ke ustaad se bhi seekhein" in the YouTube description.
- Kids content: gentle, happy, no fear, no violence. YouTube `made_for_kids` = **true**.

## 1. Pick
`auto/cartoons_plan.json`: if an episode is `rendered`, post it. Else take the FIRST `todo`. If fewer than 4 `todo` remain, add new topics (duas, manners, Islamic months, Ramadan, Eid, kindness to animals, cleanliness, etc.) and commit.

## 2. Write → `auto/cartoons/<id>-<slug>.json`
Copy the format of `auto/cartoons/C001-wuzu.json` exactly (handle, brand, follow, voice X0Kc6dUd5Kws5uwEyOnL, music "calm" 0.3, setting, characters, title with 1-2 CAPS words, `ref` "Islami Seekh • Part <n> • <topic>", `yt_title`). 12-14 scenes, ~120-150 Urdu words total (≈55-65 s). Scene 1: "السلام علیکم بچو! آج ہم علی کے ساتھ … سیکھیں گے۔". Number the steps (ایک، دو، تین…). Last scene teases the next topic. Same outro as C001. English words in Latin letters inside the Urdu text.

## 3. Render
`cd auto && python3 kahani_engine.py cartoons/<file>.json ../cartoons/<id>-<slug>.mp4` (≈15 min). The engine prints "LENGTH OUTSIDE 70-88": for this series 50-70 s is correct, ignore it. Look at 4-5 frames: same faces, no text in pictures, hands/feet correct, the action matches the step.

## 4. Publish + post
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series cartoons --title "<hook, 2-3 lines, *key line*>" --badge "Ali aur Dada · <n>" --out covers/cartoons/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
Commit + push (`git -c push.negotiate=true push origin HEAD:main`). URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/cartoons/<file>.mp4`.
Check Windsor `get_action_history` (account 214801) so nothing is posted twice. `youtube_upload_video`: account 214801, public, **made_for_kids true**, category_id "27", title = `yt_title` + " #shorts" (≤100 chars), Roman Urdu description (what the child learns, numbered steps, "agli video: …", "ghar ke bade ya masjid ke ustaad se bhi seekhein", subscribe line, https://mushtaritrader.com, 6-8 hashtags), 10-14 tags. If YouTube gives a daily-limit error, keep status `rendered` and report.
Set the episode `posted` (date, yt_video_id), commit, push. Tell the user in Roman Urdu: topic, YouTube link, any error.

## LONG-FORM COMPILATION (user asked 2026-12-17, for watch hours)
**User decision 2026-12-18:** do NOT upload the 2-episode test (cartoons/compilations/wuzu-aur-namaz-1.mp4). First compilation = C001-C005, made and uploaded by the daily cartoon task right after C005 is posted.
After every 5th posted episode (C005, C010, C015 …), make ONE 16:9 compilation of the last 5 episodes (plus earlier
parts of the same series if it reads better, e.g. "Wuzu aur Namaz Seekhein" = C001-C005):
`python3 auto/tools/cartoon_compile.py <slug> "<Title>" C001 C002 C003 C004 C005` → `cartoons/compilations/<slug>.mp4`
+ `-thumb.jpg`, and it prints chapter lines. Check 3 frames, commit + push, then upload to YouTube 214801 ONLY
(public, made_for_kids TRUE, NOT a Short: no #shorts), title keyword-first e.g. "Bachon Ke Liye Wuzu Aur Namaz Ka
Tareeqa | Islamic Cartoon Urdu | Mushtari Cartoons", description = 2 lines + the printed chapters (0:00 first) +
the playlist line. Same day as the episode is fine (compilation is a different format). Record it in
auto/cartoons_plan.json under "compilations" (slug, ids, file, yt_video_id, date). Only real finished episodes, never
re-upload a single episode as a compilation.

- 🔒 NAMAZ TALAFFUZ (user 2026-12-18, "Sample C sahi hai"): Ruku, Qauma, Sajda, Jalsa, Qaada, Tashahhud are spoken from
  English letters split into parts (Ru-koo, Qau-mah, Saj-dah, Jal-sah, Qa-dah, Ta-shah-hud). This is automatic in
  cinema_engine.SAY; write the normal Urdu words on screen (رکوع، سجدہ ...). Do not add a "say" with Urdu aerab for them.
