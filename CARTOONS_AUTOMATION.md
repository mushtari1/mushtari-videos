# Mushtari Cartoons — daily 1-minute Islamic cartoon for kids (YouTube only)

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly — do not render or post a second one today (schedules moved to prime time on 2026-12-17).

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
Commit + push (`git -c push.negotiate=true push origin HEAD:main`). URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/cartoons/<file>.mp4`.
Check Windsor `get_action_history` (account 214801) so nothing is posted twice. `youtube_upload_video`: account 214801, public, **made_for_kids true**, category_id "27", title = `yt_title` + " #shorts" (≤100 chars), Roman Urdu description (what the child learns, numbered steps, "agli video: …", "ghar ke bade ya masjid ke ustaad se bhi seekhein", subscribe line, https://mushtaritrader.com, 6-8 hashtags), 10-14 tags. If YouTube gives a daily-limit error, keep status `rendered` and report.
Set the episode `posted` (date, yt_video_id), commit, push. Tell the user in Roman Urdu: topic, YouTube link, any error.
