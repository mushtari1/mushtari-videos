# Afroz Merchant: Sabaq Kahani (emotional, original) — since 2026-12-22

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.


> **2026-12-24 (user):** "Afroz Merchant pe baaki saari post hi na karna … bas yahi ek post karo Bilal aur Abbu wali." This Sabaq Kahani is now the ONLY post on afrozmerchant (plus its teaser story and the 8:21 PM promo story).

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

User (2026-12-22, after sending a reference reel): "Imotional sabaq wali aur motivational ye Afroz Merchant pe lagao.
Neki pe jo series chal rahi hai wo chalne do." / "Emotional video Fajr mein 6 baje, motivational shaam mein,
Afroz Merchant ke page pe, Insta pe aur Facebook pe."

- WHERE: Instagram afrozmerchant (Windsor 17841402361889169) + Facebook page "Afroz Merchant" ONLY when it appears in
  Windsor facebook_organic (not connected on 2026-12-22). Not YouTube unless the user says so. Never Neki/Wafa/Trader/Gems.
- WHEN: ONE Sabaq Kahani a day at 7:57 PM PKT (IG afrozmerchant + YouTube 172109); since 2026-12-24 the 7:57 AM slot belongs to the drama "Mitti Ka Wada" (its own task). Render 10:47 PM the night before. User 2026-12-26: "Sabaq kahani roz lagate raho". When the todo ideas run out, the render task writes a new ORIGINAL idea in the same spirit and appends it to the plan.
- FORMAT: auto/sabaq/<id>-<slug>.json, render `python3 auto/kahani_engine.py auto/sabaq/<id>.json personal/<id>-<slug>.mp4`
  (nohup, poll the log). Copy the keys of auto/sabaq/AS001-kam-tolne-wala.json: "look": "2d", handle @afrozmerchant,
  brand "Afroz Merchant", music "nasheed" 0.24 (our own voice-only nasheed, user 2026-12-22: "peeche halki naat"; never someone else's naat), min_len 110, max_len 160, 22-26 scenes, first-person narrator, a hook line
  first, a twist, a short sabaq at the end, outro "Aise aur sabaq ke liye, Afroz Merchant ko follow karein."
  LESSON LINE (user 2027-01-02: "Sabaq hamein ye mila is se, ye alfaaz use kiya karo"): text "اس کہانی سے ہمیں یہ سبق ملتا ہے: <sabaq>",
  say "इस कहानी से हमें ये सबक मिलता है: <...>", roman "Is kahani se hamein ye sabaq milta hai: <...>" (never a bare "سبق: ..." at the start).
  Every scene has "text" (Urdu), "say" (Devanagari WITH nuqta, what the voice reads), "roman" (captions).
  EXCEPTION: sabaq = सबक WITHOUT the nukta (with सबक़ Laksh says "sabka"; talaffuz_dict.json "voice_fix", checked by talaffuz.py / talaffuz_check.py).
- STORY RULES: ORIGINAL stories only (never retell another creator's story; the reference reel was only for the look).
  Ordinary Pakistani people, mohalla life. No prophet, sahabi, angel or holy figure. No invented hadith; a Quran line only
  as a well-known meaning in Urdu (no Arabic recitation) with the surah:ayah in the plan; no fatwas, no medical/money claims.
  Family-friendly; no real person's likeness.
- FIXED CAST (user 2026-12-22: "sabaq wali video mein yahi 2 character rakhna, yahi dono sabaq sikhate rahein … taake credit
  kam kharch ho; thodi bahut changing kar dena, zyada nahi"): EVERY Sabaq Kahani has ONLY these two characters:
  "bilal": "lib:bilal" (the young son, narrator, "main") and "abbu": "lib:abbu" (his father, who teaches the sabaq).
  Never make a new character sheet. Small changes are fine (clothes for a season/Eid/office, place, time of day, Bilal as a
  child in a flashback described in the img prompt); others (shopkeeper, neighbour, crowd) only spoken about or seen far
  away from behind, never a new main face. Write "ONLY TWO people" / "ONLY ONE person" in img prompts.
- CREDIT (KAM CREDIT MODE): at most ~10 NEW pictures a story: use "same": <scene index> for lines that continue the same
  moment; reuse saved pictures (e.g. the Quran picture from auto/assets/img) by copying them into the cache.
  No Veo, no lip-sync, no new music. If the Gemini cap stops a needed picture, raise GEMINI_OTHER_USD for that render
  and report the overspend.
- CHECKS before `rendered`: look at a frame sheet (no doubled person, no text in pictures) and STT the audio
  (scribe_v1, language_code urd); reword any line the STT mishears.
- POSTING: check Windsor get_action_history first (never post twice; on a timeout verify, never repost). IG Reel with
  caption (Roman Urdu hook + moral + 5-8 hashtags), share to feed. Then the usual NEW-POST teaser story. Update
  auto/sabaq_plan.json (status posted + ids), commit and push.
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series sabaq --title "<hook, 2-3 lines, *key line*>" --badge "Sabaq Kahani · <n>" --out covers/afroz/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
