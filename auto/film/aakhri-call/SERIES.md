# AAKHRI CALL — suspense film series (original story)

User 2026-12-27 chose this story ("Akhri call wala acha hai"). Brief from the user: a film in ~4-minute episodes, voice-over only
(no expensive cartoon motion), release 1 January with a teaser first, "bhayanak suspense", a twist that changes the story,
characters maa, baap, beta, bhai and 2 dost, and a lesson about life's ups and downs. Our own story: nothing copied from any channel.

## Format (cheap, cinematic)
- Laksh narrates everything (VOICE LOCK), dialogue included, storyteller style.
- Pictures: mostly faceless or half-lit: shadows, hands, phone screens, doors, empty rooms, the old godown, rain, car headlights.
  Free pictures (places and objects) work; faces stay in shadow, so no face-consistency problem across episodes.
- Earshot SFX (clock ticking, phone vibration, door creak, rain, heartbeat), saved suspense music, Roman Urdu subtitles.
- **2 to 2.5 min per episode (user 2026-12-27: "2 se dhai minute sahi, log dekhte nahi hain")** (≈ 300-350 Urdu words), 9:16,
  every episode ends on a cliffhanger, opens with a 3 s "pichhle episode mein" (say "episode", never "qist").
- No gore or violence on screen; threat is felt, not shown.
- **Every episode ends on a strong suspense hook (user 2026-12-27: "har episode ke end mein aisa hi suspense rakhna, taake viewer
  doosra dekhe")**: the last 2 lines leave an open question (who/how/why), e.g. ep 1 "Abbu ko kaise pata tha?", then
  "Aakhri Call, episode N, jald".
- **Motion like the Mushtari Cartoons "Padosi Ka Thaal" video (user 2026-12-27)**: free silhouette pictures as start frames, moving
  clips through tools/motion_story.py ("art": "film"). Episode 1 = auto/film/aakhri-call/ep1/AC01.json.

## Characters (all invented)
| Name | Role |
|---|---|
| **Javed Sahab** (Abbu) | Owns a cloth shop in the old bazaar; proud, quiet, carries an old secret |
| **Nasreen** (Ammi) | Holds the house together; senses something is wrong from the first night |
| **Fahad** | Elder son (28), works at the shop, disappears in episode 1 |
| **Saad** | Younger son (22), our eyes in the story; impulsive, loves his brother |
| **Bilal** | Saad's childhood friend; charming, always helpful, everyone trusts him |
| **Kami (Kamran)** | Saad's other friend; rough, short-tempered, looks guilty in every scene |
| **Khalid Sahab** | A moneylender from Abbu's past; heard more than seen (voice on the phone, a shadow in a car) |

## 10 short episodes (proposal 2026-12-27, waiting for the user's OK)
The same story as the 6 parts below, cut into 10 shorter episodes so each fits 2-2.5 min with its own cliffhanger:
1. Raat 2:13 (dinner, the 2:13 call) · 2. Godam (car found, unsent "K, sab tayyar hai") · 3. K Kaun Hai? (Saad suspects Kami,
Bilal adds doubts) · 4. CCTV (Kami's bike at the godown) · 5. Dost Ya Dushman (Saad confronts Kami) · 6. Band Daraaz (the
40-lakh cheque, the car outside) · 7. Abbu Ka Raaz (the old loan, Khalid Sahab) · 8. Nayi Call ("Bilal ko kuch mat batana")
· 9. Bharosa (the twist: Bilal) · 10. Aakhri Call (finale and lesson).

## Story in 6 parts (the outline)
1. **Raat 2:13** — Quiet dinner, Fahad tense, keeps checking his phone. At 2:13 AM Saad's phone rings: Fahad, whispering:
   "Saad, mujhe dhoondna mat… aur Abbu ko kuch mat batana." The line cuts. Fahad's bed is empty, his car gone.
   *Cliffhanger:* at dawn the car is found outside the old godown; inside, Fahad's phone. Last message, unsent: "K, sab tayyar hai."
2. **K Kaun Hai?** — Saad is sure "K" means Kami. Bilal helps him search, and gently adds doubts: "Kami us raat kahan tha?"
   Ammi falls ill with worry; Abbu will not talk. *Cliffhanger:* a shop's CCTV shows Kami's bike at the godown at 2 AM.
3. **Dost Ya Dushman** — Saad confronts Kami; they fight. Kami only says: "Tu ghalat aadmi par shak kar raha hai." At home Saad
   opens Abbu's locked drawer: an old 40-lakh cheque to "Khalid Traders". *Cliffhanger:* a car with its lights off has been parked
   outside the house for three nights.
4. **Abbu Ka Raaz** — Abbu breaks: years ago, to save the shop, he took a loan from Khalid Sahab; he paid it back, but Khalid now
   demands double and threatened Fahad. Rise and fall of the shop told in flashback. *Cliffhanger:* Fahad calls again, from a new
   number: "Saad, Bilal ko kuch mat batana."
5. **Bharosa** — THE TWIST: Bilal is Khalid's nephew and has been passing the family's every move to him; he planted the clues
   against Kami. "K" was Kami after all, but as Fahad's helper: the two hid to collect proof (recordings, the forged papers).
   Every "helpful" thing Bilal did in episodes 1-4 now means the opposite. *Cliffhanger:* Bilal realises he is exposed and calls
   Saad: "Godown aa jao, akele."
6. **Aakhri Call** — Saad goes, but not alone: Kami and Fahad's proof reach the police in time. Khalid's racket is caught.
   The family loses the shop but gets each other back; Abbu asks his sons for forgiveness; Saad apologises to Kami.
   Closing line: "Zindagi mein dukaan bhi jaati hai, paisa bhi… lekin jo apne saath khade rahein, wohi asli daulat hain."

**Lesson:** ups and downs come to every home; a shortcut (the loan) can return years later; a face can lie, a friend who looks
rough can be the truest; telling the truth in time saves a family.

## Teaser (30-40 s)
Black screen, phone vibration, "2:13 AM". Whisper: "Mujhe dhoondna mat…". Quick cuts: empty bed, car at the godown, a locked
drawer, a shadow at the gate. Narrator: "Ek phone call… jis ne ek ghar ki saari kahani badal di." Title AAKHRI CALL, "1 January".

## Plan
- 28 Dec: scripts of episodes 1-2 + teaser script, shown to the user.
- 29 Dec: render episode 1 + teaser, talaffuz check, frames check, send to the user.
- 30 Dec: teaser goes out (after the user approves).
- 1 Jan: episode 1. Next episodes on the schedule the user picks.

## Episode 1 remake (2026-12-31)
2026-12-31: user asked for a 3-min realistic full-motion remake of Ep 1 (the hold on the Ep 1 release is resolved: on 'Abhi wali 2.5 minute lagao' the current 2.5-min Ep 1 with intro went out 2026-12-31 23:36 PKT on Afroz IG + YT -XLppUzb1Jg; see posted.json ep1_graded).
Realistic look (not cartoon), every shot an ElevenLabs image-to-video clip, suspense music throughout, same opening titles.
Episode 1 now only introduces the family (name tags) and ends on "Abbu ko kaise pata tha?"; the main story opens in episode 2.
Script auto/film/aakhri-call/ep1v2/AC01v2.json (34 shots) + film/aakhri-call/AC01v2-script.md; realistic cast (descriptions +
portraits) in auto/assets/chars/aakhricall/ (cast.json) — use these faces and clothes in every later episode.

## Release schedule and cost (user 2027-01-01: "Haan hafte mein 2 qist")
- 2 episodes a week, 10 PM PKT, on Afroz Merchant IG reel + YT + IG story (the user's explicit ask for this series).
  Days: Tuesday and Friday. Episode 1 goes out once the lip-sync version is ready and the user says OK; episode 2 on
  the next Tuesday or Friday after that.
- Style from episode 1 onward (user 2027-01-01): a real drama. Characters speak on camera with lip-sync (creatify-aurora-2)
  in their own scene, live back-and-forth in full sentences, voice-over only for the narrator and inner thoughts.
  Cast: Saad = Laksh, Fahad = Zain EZGefJ82s36V84gGBOAm, Bilal = Uzair cast_bilal_ac2, Abbu = cast_abbu, Ammi = Elaaf cast_ammi_ac.
- Cost plan per episode, about 50-65k credits: reuse the episode 1 location clips (house, dinner table, rooms, gate,
  street), only 10-15 new Veo clips for new actions, lip-sync on the key 12-15 lines; voices about 2-3k.
  Episode 1 cost about 164k (all locations made for the first time). Ask the user before going past 70k on one episode.

## Opening and title theme (user 2027-01-01: "Aakhri Call ki music pehle bane, phir drama start ho")
- Every episode opens with the same 18 s drama opening over the series' own original title theme
  **auto/assets/music/aakhri_call_theme.mp3** (ElevenLabs music, instrumental: sarangi/bansuri over low strings and piano, a
  ticking pulse, a musical two-note "ring" motif, big hit at 9.0 s for the title, soft resolve). Reuse this file; do not re-make it.
- Cards: MUSHTARI PRODUCTION presents · disclaimer ("Ye kahani farzi hai. Is ka kisi asal shakhs ya waqia se koi talluq nahi."
  + Urdu + small "Visuals aur awaazein AI ki madad se") · Story, Screenplay & Dialogues: AFROZ MERCHANT / Created & Directed by:
  AFROZ MERCHANT · Music: MUSHTARI PRODUCTION (Original Score) / Produced by: MUSHTARI PRODUCTION · AAKHRI CALL (on the hit) ·
  10 EPISODES / Har Mangal aur Juma / RAAT 10 BAJE · EPISODE N / episode title. Text only, no voice.
- Before the EPISODE card, a no-spoiler welcome card voiced by Laksh (user 2027-01-01): "Is kahani ka maqsad sirf entertainment hai.
  Bahut saara suspense hai... aap ko mazaa aayega. Aisi suspense bhari kahaniyon ke liye AFROZ MERCHANT ke saath jude rahiye. FOLLOW karein, YouTube par SUBSCRIBE karein. Chaliye, pehla episode shuru karte hain." Never mention plot, roles or twists.
- Episode 1 opening (32 s): film/aakhri-call/AC01-opening-ep1.mp4 (renderer auto/tools/aakhri_call_opening.py, env AC_EP / AC_EPTITLE).
- The 2:13 moment is a drawn phone lock screen (auto/clips/AC01v2/S20lock.mp4: "2:13 AM", "Fahad Bhai, Incoming call..."), because the
  generated wall clock read 3:10 and image edits could not set the hands exactly (user 2027-01-01: "ghadi ... 2:13 dikhni chahiye").
- Bilal's voice = cast_bilal_ac2 (Uzair Rn9nI8V19M6iLI1Cb1KX) from 2027-01-01 (user: "Bilal ki awaaz sahi nahi hai"); Hassan retired.
- Women's hair always covered: Ammi's talking shots use stills with the dupatta forward (auto/clips/AC01v2/lip/still*.jpg).


## Cover
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series aakhri-call --title "<hook, 2-3 lines, *key line*>" --badge "Episode <n>" --out covers/afroz/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.