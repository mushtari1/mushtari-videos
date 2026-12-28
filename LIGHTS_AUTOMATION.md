# Mushtari Fancy Lights: one real shop reel per day (Instagram, Mushtari Fancy Lights account ONLY)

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


**ADS (2026-12-18):** website ad `lights/ads/lights-ad.mp4` (builder `auto/tools/brand_ad.py lights`, real clips only) posted on user approval 2026-12-18, IG media 18143900563728628, first comment 17895428397619871. Ads are not in the plan file and do NOT count toward the one-post guard: the daily L-reel still goes out.

**JUMMA (2026-12-18):** the Friday cinematic hadith video (JUMMA_AUTOMATION.md) is posted to this account too, but it does NOT count toward the one-post-per-day guard: the daily post still goes out on Friday.

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**
**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly. Do not post a second one today.

Caption and hook rules are in the top section of `GROWTH.md`. Reply and notify in **Roman Urdu**.

User's request (2026-12-17): "jitni bhi 20 videos bheji hain, roz ek video lagao", Instagram only.

## Hard rules
- **The account:** post ONLY to the Mushtari Fancy Lights Instagram account, @mushtarifancylights = Windsor instagram account **17841420956014876** (connected 2026-12-17).
  - Find it in Windsor `get_connectors` (instagram), by a name containing "fancy" or "light".
  - If it is not connected, do not post anywhere else. Tell the user it is not connected yet.
  - NEVER post to Neki, Wafa, Trader, Gems, Perfume or the personal accounts.
- **Footage:** use only the user's own real shop clips (26 so far) in `lights/raw/`. No AI pictures, no voice, and no prices.
- **Price line:** always "Price: DM / WhatsApp karein".
- **Facts:** WhatsApp 0325-1556666, mushtarifancylight.com. The light names in `auto/lights_plan.json` are plain descriptions of what the clip shows; never invent brands, materials, warranty or wattage.

## Daily
1. **Render (already done for L001-L020).** `auto/lights_plan.json` has all 20 reels with status `rendered`. If one is missing, render it:
   ```
   python3 auto/tools/lights_daily.py <id>
   ```
2. **Pick** the first `rendered` episode.
3. **Before posting**, check `get_action_history` (never post twice).
4. **Post** the URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/<file>` as REELS (share_to_feed true) between 8 and 11 PM PKT.
5. **Caption**, kept under 500 characters:
   - Line 1: the hook.
   - Lines 2-3: "Mushtari Fancy Lights: <name>", "Price: DM / WhatsApp 0325-1556666", "Saari lights: mushtarifancylight.com".
   - A comment question.
   - "Save + share karein. Follow karein, roz nayi light."
   - 3-5 hashtags: #MushtariFancyLights plus a rotation from #chandelier #homedecor #interiordesign #wallLights #ceilinglights #jhoomar #lightsdesign #pakistan.
6. **First comment:** a question only, with no hashtags. For example: "Ye light aap kis kamre mein lagayenge? 👇"
7. **Story:** post `story_image`.
8. **Record:** set the episode to `posted` with `posted_date` and `ig_media_id`, then commit and push. Notify the user in 2 lines.
9. **After the last episode (L026 now):** tell the user that all videos have been posted and ask for new videos. Do not repeat a clip without asking.
