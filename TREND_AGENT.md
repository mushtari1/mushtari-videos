# Trend Agent: Afroz Merchant (user 2026-12-27)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

User: "YouTube pe daily search karo algorithm mein kaun sa video sab se zyada viral aur search ho raha hai, usi topic par video bana ke daily ek sirf YouTube pe daalo. Afroz Merchant pe bhi. Kis post pe zyada views, kis pe zyada likes, analyze karo, topic chuno, phir video banao." And: "Insta ka bhi aise hi … Insta ke program ke hisaab se chalega, zaroori nahi jo Insta pe chal raha ho wahi YouTube pe chale."

Two separate daily videos, two separate topics:
| Slot (PKT) | Account | Research source |
|---|---|---|
| 10:43 AM | Afroz Merchant YouTube 172109 only (Short, not on IG) | YouTube search + Google Trends PK + our own YT views/likes |
| 3:43 PM | afrozmerchant Instagram only (reel, not on YT) | our own IG reels views/likes/shares/saves (Windsor) + Google Trends PK |

## Research (every run, write it into auto/trend_plan.json)
1. Google Trends PK daily: `curl -s https://trends.google.com/trending/rss?geo=PK` (title, approx_traffic, news title).
2. YouTube (YT slot only): for 3-5 candidate topics, read `https://www.youtube.com/results?search_query=<q>&sp=EgIIBA%253D%253D` (this week) and `…&sp=CAMSAhAB` (by views); parse ytInitialData videoRenderer title/viewCountText/publishedTimeText with `python3 -I`, files in a new scratchpad dir. A topic is "hot" when recent Urdu/Hindi videos got many views fast. Use only titles and view counts as signals: never copy a script, title, picture or idea structure of another channel.
3. Our own numbers (Windsor): YT 172109 video_title, views, likes (28 days); IG 17841402361889169 media_caption, media_views, media_like_count, media_shares, media_saved (30 days). Find which TOPIC and HOOK got the most views and the most likes.
4. Choose ONE topic per slot that is (a) searched/hot and (b) fits what our audience likes. Instagram has no public search data, so the IG choice leans on our own IG numbers.

## Evidence at start (IG afrozmerchant, 30 days)
- First-person emotional sabaq kahani (Abbu, honesty, halal): 1,197 to 1,391 views, 67 to 115 likes each (best by far).
- Kamyabi biographies (Bezos, Musk, Disney…): 21 to 199 views, 0 to 3 likes. Facts/space: 23 to 270. Drama episodes: 85 to 419.
- Google Trends PK 2026-12-27: cricket, football, weather, "china lab grown diamonds".

## Topic rules (all old rules still apply)
- No sports results, politics, celebrity gossip, tragedies of real private people, or news we cannot check. A trend may be the hook for an original story or an explainer (e.g. "lab grown diamond sasta kyun?" as a business lesson).
- No real person's likeness, logos, other people's voices/songs. Original script only. Facts from a source you read (write it in "sources").
- No Islamic recitation by TTS; any hadith/ayah only after reading it from $S/hadith or the Quran API.
- No market-cycle/PSX content on Afroz. No buying views.

## Video
- 45-75 s, cinema_engine (auto/trend/<id>-<slug>.json, G009 format), FREE pictures, Laksh voice only, talaffuz check + 12-frame sheet before posting. Output trend/<id>-<slug>.mp4.
- Caption line 1 = the strongest moment; never reuse a line 1 used on the same account in 24 h.
- Budget: voice only (about 1-2k credits); stop if `python3 auto/library.py budget` says the day is used up.

## Approval
New kind of video: auto/trend_plan.json has "approved": {"youtube": false, "instagram": false}. While false, render and SEND to the user, do not post. When the user says ok, set it true; from then on post directly (YouTube: made_for_kids false, #shorts in title; Instagram: reel + first comment).

## Brand trend picks (user 2026-12-27: "Facebook ke chaaron pages bhi check karo; Neki ki kaun si videos zyada like, wahi post karo; shayari kaun si pasand, wahi; Cartoons bachche kaun se dekh rahe hain, Islamic hi, jo trend pe number 1 ho, wahi daily daalo")
Every night the growth agent writes auto/trend_picks.json for the NEXT day: {"date", "neki": {...}, "wafa": {...}, "cartoons": {...}, "evidence": [...]}. The Neki, Wafa and Cartoons render tasks read it first and take that topic/hook (still original scripts, all Islamic and brand rules unchanged; this changes only WHICH topic and hook, not the number of posts or the times).
- Neki: rank posts by Facebook reach (likes read 0 on our pages) + IG views + YT views. Start evidence (FB 30 days): Qasas Hood/Aad cliffhangers 2,517 and 1,935 reach, Rajab moon 1,655, Seerat Khadija (RA) 1,161, Ghar-e-Hira 852. Keep the "… magar …" cliffhanger hook.
- Wafa: rank shayari posts the same way. Start evidence: "Ye sher sirf wahi samjhega jo akela raha ho" 262, Urdu ghazal 347, "Tootay khwab…" 232. Hook form "Ye sher sirf wahi samjhega jo …".
- Cartoons (Islamic kids): `python3 -I auto/tools/yt_search.py "islamic cartoon urdu" "islamic stories for kids urdu" "bachon ki islamic kahani"` gives this week's top videos with views. Take the TOPIC that leads (e.g. 2026-12-27: lying/jhoot ki saza, Allah par bharosa, namaz ya mobile, Bismillah, bimari ka bahana) and write our OWN story with our own characters; never their title, characters, pictures or plot.
- Facebook Cartoons page reach is ~0 (19 in 30 days): note it in the report, do not change posting.


## Cover
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series trend --title "<hook, 2-3 lines, *key line*>" --badge "Trend · <n>" --out covers/afroz/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.