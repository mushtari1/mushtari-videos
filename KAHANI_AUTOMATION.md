# Daily Fajr Kahani — Mushtari Neki (runs ~5:30 AM PKT, posted around Fajr / 6 AM)

A second daily video on Mushtari Neki, separate from the 4:40 PM Qasas ul Anbiya episode: ONE short emotional moral story (sabaq-amoz kahani) in warm 3D-cartoon stills, the user's chosen style (2026-12-12, from a reference reel). Reply/notify in **Roman Urdu**.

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
`auto/kahani_plan.json`: if a story has status `rendered`, just post it (video at `kahani/<id>-<slug>.mp4`). Otherwise take the FIRST `todo` idea. If fewer than 5 `todo` ideas remain, append 15 new ORIGINAL ideas (see the plan's note) and commit.

## 2. Write the script → `auto/kahani/<id>-<slug>.json`
Copy the format of `auto/kahani/K001-chori-ki-roti.json` exactly (read it first):
- `title`: 1-2 short Roman Urdu hook lines for the top bar; write the 1-2 key words in CAPS (they turn yellow), e.g. ["Ek CHORI ki hui ROTI ne", "zindagi badal di"].
- `characters`: 1-3 recurring people, each one precise description (age, face, beard/hair, clothes and colours). Reuse keys in `chars` of each scene so faces stay the same.
- 14-17 `scenes`, ~4-6 s each: `text` = Urdu narration (Urdu script, short sentences, emotional, natural spoken Urdu, dialogue allowed inside the story), `roman` = the SAME line in Roman Urdu (caption), `hl` = 1-3 key words (lowercase) to colour yellow, `img` = English picture prompt (who, doing what, where, light, emotion; no text in picture), optional `chars`, optional `sfx` (short English sound prompt, 2-4 scenes only).
- Story arc like the reference: strong hook in the first line → struggle → turning point → emotional twist/reveal → one-line sabaq (moral) → (outro is fixed: "ایسی اور کہانیوں کے لیے، مشتری نیکی کو فالو کریں۔").
- Total ~180-210 Urdu words. The engine fits the voice to ≤ 88 s automatically, but do not write much more.
- `voice` "khair" (Khair Muhammad — the user's voice for ALL pages), `music` "sad" or "calm".
- **Rules:** ORIGINAL story (never copy another page's story/script); ordinary people only; never depict prophets, angels, the Prophet's family or companions; no invented hadith/Quran quotes (a general line like "Allah sabr walon ke saath hai" is fine); family-friendly; no politics/sectarian topics.

## 3. Render
`cd auto && python3 kahani_engine.py kahani/<file>.json ../kahani/<id>-<slug>.mp4` (≈10-15 min: pictures come one by one from Gemini). It prints the length; must be 70-88 s (trim/add a line and re-run if not — finished pictures and voice are cached in auto/cache/kahani/<id>/).
Look at 4-5 frames (`ffmpeg -ss <t> -i <mp4> -frames:v 1 x.jpg` + Read): same faces across scenes, no text inside pictures, nothing odd (extra fingers, broken faces). If a picture is bad, delete `auto/cache/kahani/<id>/i<k>.png`, adjust that scene's `img`, re-run.

## 4. Publish (public link)
Commit + push the mp4 + json (`git -c push.negotiate=true push origin HEAD:main`). URL: `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/kahani/<file>.mp4`

## 5. Post (Windsor.ai)
- Instagram `create_video_post` (17841442568883333), share_to_feed true. Caption: hook line + 2-3 line Roman Urdu summary without the twist + "Sabaq: <moral>" + "Aisi kahaniyan roz Fajr ke waqt — follow karein @mushtarieneki 🤍" + hashtags (#SabaqAmozKahani #UrduKahani #MoralStory #IslamicStory #MushtariNeki #Kahani #Reels).
- Facebook `create_reel` (1531020293434977) with the same caption + #ChaloAaoNekiKiTaraf.
- YouTube `upload_video` (178188), public, category 22, made_for_kids false, title = `yt_title` + " #shorts", Roman Urdu description + hashtags. If YouTube returns a daily-limit error, skip it and report.
- Instagram Story with the same video if ≤ 60 s, else a story JPEG of a strong frame (see AUTOMATION.md "Story + daily report").
If one platform fails, still do the others.

## 6. Finish
Set the story's status to `posted` in kahani_plan.json (date, IG media id, YouTube URL, FB post id), commit, push. Send the user a short Roman Urdu summary (story name, links per platform, errors).
