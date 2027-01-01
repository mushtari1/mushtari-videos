# ASAL KAHANI (اصل کہانی): explainer series on Afroz Merchant

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User 2026-12-25: "har 3 din baad ek video Afroz Merchant pe aur YouTube pe lagana, aur music yahi wala lagana"
and "4-5 minute ki banao". He approved Episode 1 (X001 Karakoram Highway) with "Ok" on 2026-12-25;
since then each new episode is a standing post (no new OK needed), as long as every check below passes.

## Cadence
- One episode every 3 days. Next due = last `posted_date` in `auto/explainer_plan.json` + 3 days
  (X001 posted 2026-12-25, so X002 is due 2026-12-28).
- The daily task checks this date and stops quietly on other days.

## Topic
- Take the first episode with status `idea` in `auto/explainer_plan.json`. When fewer than 3 ideas are left,
  add new ones: real places, events, buildings or mysteries (Pakistan first, then the world), a strong "asal sach" angle.
- Never: market cycle / PSX / trading topics (never on Afroz), politics or sects, crime glorification,
  living private people, religious rulings.
- Zem TV is used only as a style reference (cold open, 3 questions, history, cost, twist, today, lesson).
  Never copy its scripts, wording, stories or music. Transcripts in research/zemtv/ stay local and are never quoted.

## Research
- 3+ reliable sources (Wikipedia + a newspaper such as Dawn / The News / BBC / Reuters, or an official site).
- Every number in the script must come from a source; uncertain numbers are said as "zaraye ke mutabiq" or "taqreeban".
- Write `sources` and `fact_notes` in the script JSON like X001.

## Script (copy the format of auto/explainer/X001-karakoram-highway.json)
- Top fields as X001: handle @afrozmerchant, voice X0Kc6dUd5Kws5uwEyOnL (Laksh), music "suspense",
  music_volume 0.2, sfx_volume 0.28, series "اصل کہانی", subs true, engine cinema_engine, length [240, 320],
  title (Urdu), part ("دوسری کہانی", "تیسری کہانی" …), yt_title, outro (next Asal Kahani in 3 days).
- 40-48 scenes, 240-300 s. Each scene: Urdu `text`, `roman`, `hl`, `img`, `move`, optional `sfx`,
  and a Devanagari `say` where Laksh needs help with numbers or hard words.
- Open "Hi Merchant Family!"; end with a one-line Sabaq and the comment question.
- Every `img` prompt ends with: "No people's faces. No logos, no brand names, no flags, no readable text anywhere."
  No real person's likeness, no maps with writing, no other channel's footage.
- No Arabic recitation, no hadith (this is not an Islamic series).

## Render (FREE_MODE.md wins)
- Voice: ElevenLabs Laksh through the engine (PAID_VOICE). Everything else free: pictures by
  auto/tools/free_image.py (sd-turbo) or saved pictures, our own music auto/assets/music/suspense.mp3, sfx from auto/assets/sfx.
- `cd auto && nohup python3 cinema_engine.py explainer/<id>-<slug>.json ../explainer/<id>-<slug>.mp4 > <log> 2>&1 &`
  (setsid nohup for long runs), then wait in a loop until the log shows OK or an error. On a network error run the same
  command again (the cache is reused).
- Length 240-300 s. Output 1080x1920.

## Checks before posting (all must pass)
1. Frame sheet of 12-16 frames: no faces of real people, no text or logos in pictures, no weird hands, nothing upside down.
   Redo bad pictures (delete auto/cache/<id>/i<k>.png and the p<k> clips, re-render).
2. TALAFFUZ CHECK: `/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/python -I auto/tools/talaffuz_check.py auto/explainer/<id>-<slug>.json auto/cache/<id>`;
   fix every CHECK line (reword or add a "say") and re-render.
3. mp4 under 100 MB (YouTube upload limit through Windsor).
If any check cannot pass, do not post: tell the user what failed.

## Post (Afroz Merchant only)
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series asal-kahani --title "<hook, 2-3 lines, *key line*>" --badge "Asal Kahani · <n>" --out covers/afroz/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
- Windsor get_action_history first on Instagram 17841402361889169 and YouTube 172109: never post the same video twice.
  On a timeout, verify with get_data (date_from/date_to today) or history; never repost.
- Instagram: instagram_create_video_post, share_to_feed true, is_ai_generated true, user_tags [mushtarieneki].
  Caption Roman Urdu: hook line, "Asal Kahani #N: <topic>", 4-6 fact lines with emojis, the comment question,
  "Har teen din ek nayi Asal Kahani. Follow @afrozmerchant", 8-11 hashtags (#AsalKahani first).
- First comment: a one-word-answer question + "Aur sabaq: @mushtarieneki".
- YouTube: public, made_for_kids false, category_id 27, title = yt_title (no #shorts: it is 4-5 minutes),
  description = caption facts + "Maakhaz: …" + "Tasveerein AI se banayi gayi hain, kisi asal shakhs ki nahi." + 3 hashtags.
- NAYI POST story: `python3 auto/tools/post_story.py explainer/<id>-<slug>.mp4 afroz`, commit + push, raw URL 200,
  instagram_create_story on 17841402361889169.
- Never to Facebook, brand pages or any other account.

## Record
- In auto/explainer_plan.json set status `posted`, posted_date, ig_media, ig_permalink, ig_comment, ig_story,
  story_file, yt, duration_s, talaffuz. Commit + push.
