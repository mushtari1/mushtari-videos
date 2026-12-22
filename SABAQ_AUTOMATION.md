# Afroz Merchant: Sabaq Kahani (emotional, original) — since 2026-12-22

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

User (2026-12-22, after sending a reference reel): "Imotional sabaq wali aur motivational ye Afroz Merchant pe lagao.
Neki pe jo series chal rahi hai wo chalne do." / "Emotional video Fajr mein 6 baje, motivational shaam mein,
Afroz Merchant ke page pe, Insta pe aur Facebook pe."

- WHERE: Instagram afrozmerchant (Windsor 17841402361889169) + Facebook page "Afroz Merchant" ONLY when it appears in
  Windsor facebook_organic (not connected on 2026-12-22). Not YouTube unless the user says so. Never Neki/Wafa/Trader/Gems.
- WHEN: post 5:57 AM PKT. Render the next story the afternoon before (render task, never posts).
- FORMAT: auto/sabaq/<id>-<slug>.json, render `python3 auto/kahani_engine.py auto/sabaq/<id>.json personal/<id>-<slug>.mp4`
  (nohup, poll the log). Copy the keys of auto/sabaq/AS001-kam-tolne-wala.json: "look": "2d", handle @afrozmerchant,
  brand "Afroz Merchant", music "nasheed" 0.24 (our own voice-only nasheed, user 2026-12-22: "peeche halki naat"; never someone else's naat), min_len 110, max_len 160, 22-26 scenes, first-person narrator, a hook line
  first, a twist, a short sabaq at the end, outro "Aise aur sabaq ke liye, Afroz Merchant ko follow karein."
  Every scene has "text" (Urdu), "say" (Devanagari WITH nuqta, what the voice reads), "roman" (captions).
- STORY RULES: ORIGINAL stories only (never retell another creator's story; the reference reel was only for the look).
  Ordinary Pakistani people, mohalla life. No prophet, sahabi, angel or holy figure. No invented hadith; a Quran line only
  as a well-known meaning in Urdu (no Arabic recitation) with the surah:ayah in the plan; no fatwas, no medical/money claims.
  Family-friendly; no real person's likeness.
- CREDIT (KAM CREDIT MODE): characters are saved in the library (auto/assets/chars/kahani: bilal, nani, hamza ...) —
  reuse them with "lib:<name>" when they fit (a recurring mohalla cast). At most ~12 NEW pictures a story: use
  "same": <scene index> for lines that continue the same moment. No Veo, no lip-sync, no new music.
  If the Gemini cap stops a needed picture, run that render with GEMINI_OTHER_USD=1.2 and report the overspend.
- CHECKS before `rendered`: look at a frame sheet (no doubled person, no text in pictures) and STT the audio
  (scribe_v1, language_code urd); reword any line the STT mishears.
- POSTING: check Windsor get_action_history first (never post twice; on a timeout verify, never repost). IG Reel with
  caption (Roman Urdu hook + moral + 5-8 hashtags), share to feed. Then the usual NEW-POST teaser story. Update
  auto/sabaq_plan.json (status posted + ids), commit and push.
