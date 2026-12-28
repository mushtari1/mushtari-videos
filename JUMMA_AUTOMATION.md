# JUMMA CINEMATIC HADITH VIDEO (every Friday, all channels)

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


User's request 2026-12-18: "har Jumma Mubarak mein koi achhi si hadith, cinematic video (jaise pichli cinematic banayi thi), sab channels pe, aur logon ke saath share." This REPLACES the old Friday image posts and the old engine.py personal video. One video, posted to every account below. (Islamic-day videos on other days: see the scheduled task; unchanged.)

🗣️ DUROOD (user 2026-12-18): always say "نبی کریم، صَلَّی اللّٰہُ عَلَیْہِ وَسَلَّم" in full and clearly (in `say`, with aerab), never just ﷺ; set "voice_speed": 1.0 (engine default 1.15 is too fast for hadith); STT-check that line (ElevenLabs scribe_v1) before posting.

🔒 Voice: Laksh only (X0Kc6dUd5Kws5uwEyOnL, locked in cinema_engine). English words in English letters (WhatsApp, share, follow). Arabic text is NEVER read by the voice: only the reference + Urdu meaning.

## 1. Pick the hadith
- auto/jumma_plan.json `hadith_pool`: take the first entry not in `used`. Download and READ the full text first:
  `https://raw.githubusercontent.com/fawazahmed0/hadith-api/1/editions/eng-bukhari/<n>.json` (and `ara-bukhari/<n>.json`, `urd-bukhari/<n>.json` if it exists). Save to auto/hadith/bukhari/<n>.json.
- Only Sahih Bukhari (or Sahih Muslim with the Arabic text checked; this API's Muslim numbering is NOT the usual numbering, so cite Muslim only after matching the text). Never a weak, invented or paraphrased-as-quote hadith. The Urdu meaning must stay faithful to the text: no additions.
- You may add new verified Bukhari numbers to the pool; never invent.

## 2. Script (cinema format, like auto/seerat/S006-hilf-ul-fudul.json)
- File auto/episodes/specials/jumma-<YYYY-MM-DD>.json, output specials/jumma-<YYYY-MM-DD>-cinema.mp4, 45-65 s, 9:16.
- Top fields: series "جمعہ مبارک", title (short theme, e.g. "غصے پر قابو"), part "جمعہ کی حدیث", source "ماخذ: صحیح بخاری <n>", handle "@mushtarieneki", voice "X0Kc6dUd5Kws5uwEyOnL", music "nasheed" is vocal-only: prefer "calm" (music_volume 0.16), subs true (Roman Urdu `roman` + `hl` on every scene).
- Flow: hook (2 s: "جمعہ مبارک! آج کی ایک خوبصورت حدیث…") → context scenes → the hadith meaning (say "نبی کریم ﷺ نے فرمایا" then the Urdu meaning; a big on-screen line with the reference) → 2-3 short "aaj ke liye amal" lines drawn only from the hadith → closing dua (simple Urdu, not a hadith) → CTA "اس حدیث کو اپنے گھر والوں اور دوستوں کے ساتھ share کریں، اور comment میں آمین لکھیں۔"
- Pictures: photoreal cinematic, warm Friday mood: masjid from outside, minarets at golden hour, prayer mats, ittar bottle, clean white clothes on a hanger, Quran on a rehal (closed, no readable text), ordinary modern people from behind or at a distance doing everyday good (helping a neighbour, giving food). NEVER the Prophet ﷺ, Sahaba, prophets, angels, the Prophet's family in any form (no figure, silhouette, glow, hand); write "no figure of the Prophet, his family or companions" in every prompt. No readable Arabic/Quran text inside pictures (it comes out wrong). 1-2 veo scenes max (MAX_VEO 3).
- Render to specials/jumma-<date>-cinema-base.mp4, then ALWAYS append the all-websites end card (user 2026-12-18: "saari websites aakhir mein"): `python3 auto/tools/websites_endcard.py specials/jumma-<date>-cinema-base.mp4 specials/jumma-<date>-cinema.mp4`. The outro line should say "مشتری فیملی کی websites ضرور دیکھیں". Outro big1/big2/line in Urdu letters only (Latin words there show as boxes). If the image budget is low, reuse library images with "reuse_img" (give "img" too = the library desc).
- Check 8-10 frames; redo any picture that breaks a rule. Story JPEG specials/jumma-<date>-story.jpg.

## 3. Post (check Windsor get_action_history for every account first; never twice; on a timeout check get_data for today before any retry)
URL: https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/specials/jumma-<date>-cinema.mp4
- Instagram create_video_post (share_to_feed true) + first comment + story (story JPEG):
  mushtarieneki 17841442568883333, mushtariewafa 17841473670198525, mushtaritrader 17841437644369584, mushtarigems 17841415252777362, mushtariperfume 17841457082493521, mushtarifancylights 17841420956014876, afrozmerchant 17841402361889169 (personal: Jumma is allowed).
- Facebook organic create_reel: CHALO NEKI KE TARAF 1531020293434977, Mushtari Trading Academy 1442612532274194, Wafa-e-Mushtari 107850922254910.
- YouTube upload_video (public, title "Jumma Mubarak | <theme> | Sahih Bukhari <n> #shorts"): Neki 178188, Afroz Merchant 172109, Wafa 178209, Trader 178215, Mushtari Cartoons 214801 (made_for_kids TRUE). If YouTube refuses (daily limit), skip that channel and report it; still post the rest.
- Caption (fit each page, short): "جمعہ مبارک 🌙" + theme line + Urdu meaning of the hadith + "(Sahih Bukhari <n>)" + "Is hadith ko apne ghar walon aur doston ke saath share karein 🤲" + 3-5 hashtags (#JummaMubarak #Hadith #Islam + page tag). Personal accounts: add the brand-page links (as in the scheduled task). Perfume/Lights/Gems: no product talk, no prices.
- First comment (every IG post): "Aaj ki hadith se aap kya amal karenge? Comment mein Ameen likhein 🤲 aur share karein."
- This Jumma video does NOT count toward the one-post-per-day guard of Perfume, Lights or Gems (their daily post still goes out).
- Fallback: if the render fails (voice failed / key refused), post the old Jumma image (auto/tools/jumma_post.py) to the brand pages as before and tell the user.

## 4. Record
auto/jumma_plan.json: append {date, hadith, theme, file, ids per account, skipped}; add the hadith number to `used`. Commit + push. Reply to genuine comments on Jumma posts in the evening Growth run.
