# Motion Sabaq stories: PLAN B (user 2026-12-26)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User: "kal Episode 3 mein khatam karo, phir rozana 2 sabaq wali video Afroz Merchant pe aur Mushtari Cartoon pe 2, subah 8 aur raat 8".
Credits: user bought about 3 lakh ElevenLabs credits and chose **Plan B** (about 35,000 credits a day for everything).

## Schedule (from 2026-12-28; Mitti Ka Wada's last episode posts 12-27 at 8 AM)
| Time (PKT) | Mushtari Cartoons | Afroz Merchant |
|---|---|---|
| 7:57 AM | Ali-Dada 2D cartoon (old task, continues) | **Do Bhai** Sabaq (auto/bhai_plan.json) |
| 8:17 AM | **Ghar Ki Kahaniyan** (auto/cartoon_sabaq_plan.json) | |
| 7:57 PM | Family Mini Movie (old task, continues) | **Abbu-Beta** Sabaq (auto/sabaq_plan.json, old post task) |
| 8:17 PM | **Ghar Ki Kahaniyan** | |

## Plan B rules (cost)
- **Afroz Sabaq (Abbu-Beta and Do Bhai): 4 moving shots**, about 20 s of clips (`"motion": true` on 4 key scenes:
  the turning point, the tears/hug, the reveal). Every other scene = saved picture with free camera movement.
  About 12,000 credits a video (clips about 12,100 + voice about 1,500). `tools/motion_story.py` caps clips at 20 s.
- **Ghar Ki Kahaniyan (Cartoons): NO moving clips**, voice + saved family pictures with camera movement only
  (about 1,000-1,500 credits). No `"motion"` keys.
- New pictures (~612 credits each): Do Bhai at most 3 per episode (no saved two-brother pictures exist yet; keep them in
  auto/clips/<id>/ and REUSE them in later episodes), Abbu-Beta at most 1, Ghar Ki Kahaniyan at most 1. Prefer saved pictures.
- Check `python3 auto/library.py budget` before a render. If ElevenLabs says quota_exceeded: never another voice; tell the user and stop.

## Script format
Same as auto/sabaq/AS008-abbu-seedhe-nahi-the.json (AS007 format): per scene text (Urdu), roman, say (Devanagari where it helps
Laksh), hl, src, veo2d (what moves), cx. Ep keys: look "2d animated", voice laksh, music nasheed 0.2, subs true, length [95,150],
moral, ref (Quran ayah with exact reference, or a Sahih Bukhari/Muslim hadith whose text you READ), outro.
- Do Bhai: art "2d", fixed cast Bilal (younger, narrator) + Kashif (elder; picture assets/chars/kahani/kashif.jpg, made ONCE in
  the first Do Bhai render from the bilal.jpg style: older, short beard, grey kameez) + Abbu. 22-26 scenes, 100-150 s.
- Ghar Ki Kahaniyan: art "3d", family cast (f_abbu, f_ammi hair covered, f_hamza, f_sara hair covered, f_chacha, dada, nani);
  pictures from cache/kahani/F001-F007 and earlier Ghar Ki Kahaniyan; 16-22 scenes, 80-120 s; kids-friendly, a clear sabaq.
- Original stories only. No prophets/Sahaba/angels/Prophet's family; no invented hadith; Arabic never voiced (meaning only).

## Render
`cd auto && python3 tools/motion_story.py <script.json> <out.mp4>` (detached with setsid nohup; wait for DONE or an error).
Output: Do Bhai -> personal/<id>-<slug>.mp4; Ghar Ki Kahaniyan -> cartoons/sabaq/<id>-<slug>.mp4.
Checks before marking `rendered`: 12-frame sheet (same faces, hair covered, no writing, no extra people), length, and
TALAFFUZ CHECK `/tmp/claude-0/s/466858583335/scratchpad/ov-venv/bin/python -I tools/talaffuz_check.py <json> cache/<id>`.

## Posting
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series do-bhai --badge "Do Bhai · <n>" --out covers/afroz/<id>.jpg --yt` (Ghar Ki Kahaniyan: `--series ghar-ki-kahaniyan --badge "Ghar Ki Kahaniyan · <n>" --out covers/cartoons/<id>.jpg --yt`) with `--title "<hook, 2-3 lines, *key line*>"`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.
User 2026-12-26 ("nai kardena"): no need to show the first Do Bhai / Ghar Ki Kahaniyan video first; post them directly once every check passes.
- Do Bhai: ONLY Instagram afrozmerchant 17841402361889169 + YouTube 172109 (public, made_for_kids false, category 22, no #shorts if
  over 60 s) + FB only if an "Afroz Merchant" facebook_organic page is connected. Caption like the Sabaq post task, first comment
  question, NAYI POST story (post_story.py <file> afroz). Never reply to comments on Afroz.
- Ghar Ki Kahaniyan: Mushtari Cartoons YouTube 214801 (made_for_kids TRUE, category 27, no comment/bell CTA, never reply there),
  Instagram 17841467610315623 (+ first comment, story), Facebook 1544190658774018 (video post if over 90 s).
- Always Windsor get_action_history first; on a timeout verify, never repost.

## Art "real" (full-motion live-action film, user-approved one-offs only)
Ep `"art": "real"` + `pic_style` / `motion_style` / `motion_negative` in the JSON: `tools/motion_story.py` hands over to `tools/real_film.py` (every scene a clip, up to 200 s; `REAL_STAGE=voice|clips|render`, `REAL_REDO=S21,S23`, `REAL_JOB_CAP`; a raised `EL_DAILY_BUDGET` + `EL_NOTE` for the approved spend). See the header of real_film.py. First use: Aakhri Call episode 1 (AC01v2).
