**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.

**ONE POST PER DAY (2026-12-17):** before making or posting anything, check the plan file: if an episode was already marked `posted` with today's Pakistan date (Asia/Karachi), stop quietly.

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


**ADS (2026-12-18):** website ad `perfume/ads/perfume-ad.mp4` (builder `auto/tools/brand_ad.py perfume`) posted on user approval 2026-12-18, IG media 18032286464864395, first comment 17916110562669499. Ads are not in the plan file and do NOT count toward the one-post guard: the daily P-episode still goes out.

**JUMMA (2026-12-18):** the Friday cinematic hadith video (JUMMA_AUTOMATION.md) is posted to this account too, but it does NOT count toward the one-post-per-day guard: the daily post still goes out on Friday.

**🔒 VOICE LOCK (user 2026-12-17, final, chosen after hearing samples — "baar baar nahi bolunga"): EVERY video on EVERY channel uses ONLY the Perfume P002 voice = **Laksh** (ElevenLabs `X0Kc6dUd5Kws5uwEyOnL`), with the P002 pronunciation (English words in English letters: Loss, Profit, WhatsApp, Laptop …). No Amjid, Kamran, Saira, character or dialogue voices anywhere (dialogue lines are narrated by Laksh too). `cinema_engine.voice()` enforces this for all engines (LOCKED_VOICE). Older lines in this guide that name another voice are VOID.**

**PRONUNCIATION (user 2026-12-17):** the screen may show Urdu script, but the VOICE must sound right. The engine (`spoken()` in auto/cinema_engine.py) reads `say` when a scene has it, else `text` with English loanwords switched to English letters (WhatsApp, DM, Instagram, follow, loss, profit, laptop, mood, spray, tension, target ...; user 2026-12-17: "loss" must sound like loss, not "laas"). Write English words in English letters in `text` ("WhatsApp کریں", never "واٹس ایپ کریں"); for an Urdu word the TTS may misread (rare words, names, izafat), add `"say"` with the clearer spelling (aerab/zer-zabar or a simpler synonym). Spoken CTA = "WhatsApp کریں" ("WhatsApp karein"), not just "WhatsApp". Listen-check the CTA line after every render.

# Mushtari Perfume — daily "Har trader ka, har mood" reel (Instagram @mushtariperfume)

**Reuse first + daily budget: read `REUSE_AND_BUDGET.md` before rendering.** Caption/hook rules: top section of
`GROWTH.md`. Reply/notify in **Roman Urdu**.

User's request (2026-12-17): every day ONE short reel about ONE Mushtari perfume ("roz ek ek perfume lagao").
Target: Instagram **@mushtariperfume** ONLY = Windsor instagram account **17841457082493521** (connected 2026-12-17). Never post it to Neki, Wafa, Trader, Gems or the personal accounts.

## Hard rules (truth + product)
- Facts ONLY from the brand site `site/mushtari-perfume/index.html`: 9 perfumes, Eau de Parfum, 100 ml, theme
  "Har trader ka, har mood", each perfume's mood line ("TP hit hua? Ye lagao", "Jeet ka jashn ..."), WhatsApp
  0325 1556666, mushtariperfume.com, @mushtariperfume. **Price is always "DM karein".** Never invent fragrance notes,
  ingredients, longevity, sillage, prices, discounts or claims ("best in Pakistan", "lasts 24 h").
- **The bottle is ALWAYS the real photo** `branding/assets/perfume/<name>.jpg`, only scaled/placed (never AI-redrawn,
  recoloured, retouched or animated with Veo). The label must stay exact. AI pictures must contain NO perfume bottle.
- AI mood scenes: invented people only (never a real person's / celebrity's likeness), no logos, no brand names, no
  readable text (screens show only abstract candlestick shapes). Prefer hands, backs, silhouettes or wide shots.
- Trading is shown as a mood only: no profit promises, no signals.

## 1. Pick
`auto/perfume_plan.json`: if an episode is `rendered` and Instagram @mushtariperfume is connected, post it. Else take
the FIRST `todo`. Order: TP HIT, MOOD SWING, GOLD, BITCOIN, STOP LOSS HUNT, SILVER, CPI, ETHEREUM, PPI. After P009
start round 2 (P010+) for the same 9 with NEW trader moments, hooks and pictures (originality rule, GROWTH.md 9).

## 2. Write → `auto/perfume/<id>-<slug>.json`
Copy `auto/perfume/P001-tp-hit.json` exactly (`photo`, `perfume`, `look` = luxury dark-gold, handle
@mushtariperfume, voice **Laksh `X0Kc6dUd5Kws5uwEyOnL`** speed 1.0, music `perfume_lux` or `perfume_pro` (alternate)
0.2, `length` [20, 30], `subs` true with roman + hl, `title` = the hook in Urdu, `series` "مشتری پرفیوم").
**20-30 s, 6 scenes + outro**, each line ≤ 8 words (short Urdu/Roman narration):
1. **Hook (first 1-2 s)** = the trader moment as a question ("TP hit hua?", "Loss hua?", "Stop hunt hua?",
   "CPI ka din?") — AI scene with motion, `sfx` boom/whoosh.
2. AI mood scene (the moment: green chart + gold watch / calm after a loss / gold bars on a desk …).
3. **REAL bottle** `"real": "wide"` — name line ("Aise din ki khushboo: Mushtari <NAME>"), `sfx` perfume spray
   (`two quick perfume spray mist sprays close up` → reuses `auto/assets/sfx/two-quick-perfume-spray-*.mp3`), fx light.
4. AI lifestyle scene (well-dressed trader walking out at night, desk at dawn …), the site's mood line.
5. **REAL bottle** `"real": "close"` (label big, slow zoom, fx dust sparkle, `sfx` magical sparkle shimmer chime) —
   "Eau de Parfum, 100 ml. Har trader ka, har mood."
6. **End card** `"real": "card"` (no `roman`): bottle + MUSHTARI <NAME>, Eau de Parfum · 100 ml, "Price: DM karein",
   WhatsApp 0325 1556666, @mushtariperfume, mushtariperfume.com — voice "Qeemat ke liye DM karein, ya WhatsApp karein."
- Outro: "Follow karein, roz ek nayi khushboo." `big1` "مشتری پرفیوم", `big2` = name in Urdu, `line`
  "واٹس ایپ ۰۳۲۵۱۵۵۶۶۶۶", `img_from_scene` **99** (dark-gold background made by the frames tool).

## 3. Render
```
python3 auto/tools/perfume_frames.py auto/perfume/<id>-<slug>.json     # REQUIRED first: real-photo frames i{k}.png + i99.png
cd auto && nohup python3 cinema_engine.py perfume/<id>-<slug>.json ../perfume/<id>-<slug>.mp4 > <log> 2>&1 &
```
(Without the frames tool the engine would GENERATE a fake bottle — never skip it.) Wait for `OK` + `LENGTH OK`. If
"voice fitted ... x1.1+" shows (sped-up voice), shorten the lines and render again. If "voice failed", stop.
Check 6-8 frames: real bottle intact (label exact), no garbled text in AI scenes, no real people's faces.
Story JPEG: `python3 -c "from PIL import Image; Image.open('auto/cache/<id>/i5.png').convert('RGB').save('perfume/<id>-story.jpg', quality=90)"`
(the end card). Set the episode `rendered` (file, script, story_image, duration). Commit + push.

## 4. Post (Instagram account 17841457082493521 only)
Check `get_action_history` first (never post twice). URL
`https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/perfume/<id>-<slug>.mp4`, `instagram_create_video_post`
(REELS, share_to_feed true), 8-11 PM PKT. Caption per GROWTH.md top: line 1 = the same hook, 2-3 short lines (site's
mood line, "Eau de Parfum · 100 ml", "Price: DM karein · WhatsApp 0325 1556666"), a comment question, "Save + share
karein, Follow @mushtariperfume — roz ek nayi khushboo", **3-5 hashtags** (1 big + 2-3 specific + #MushtariPerfume,
rotate: #perfume #fragrance #perfumepakistan #traderlife #forextrader #goldtrader #crypto …), ≤ 500 chars. First
comment = a question only, no hashtags. Story with the story JPEG. Set `posted` (date, ig_media_id), commit, push,
notify the user (Roman Urdu, 2-3 lines).
