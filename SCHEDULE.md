# 🔒 MASTER SCHEDULE — LOCKED (user 2026-12-18)

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**🗣️ SABAQ TALAFFUZ (user 2027-01-02: "kaafi videos mein sabaq ko sabka bolta hai. Sabaq hamein ye mila is se, ye alfaaz use kiya karo aur talaffuz baar baar check kiya karo"):** Sabaq: always voiced with the talaffuz_dict spelling and checked strictly after every take; lesson line = 'Is kahani se hamein ye sabaq milta hai'. Talaffuz check (talaffuz.py / talaffuz_check.py) is run on EVERY video before upload. (Spelling = सबक WITHOUT the nukta: with सबक़ Laksh says "sabka"; cinema_engine.voice() fixes it for every voice, and both checks print SABAQ WRONG / fail unless the Urdu listener hears سبق or سبک. Urdu lesson line: "اس کہانی سے ہمیں یہ سبق ملتا ہے: ...".)

**🖼️ COVER ON EVERY REEL (user 2027-01-02: "Haan har reel par lagao"; each page and each series has its own fixed look, "sab page pe ek jaisa nahi"):** after `GATE: OK`, for every Instagram reel / video post run `python3 auto/tools/reel_cover.py <mp4> --series <series> --title "<hook, 2-3 short lines, *key line*>" --badge "<SERIES · n>" --out covers/<page>/<id>.jpg --yt` (series names: the SERIES dict at the top of the tool, e.g. sabaq, do-bhai, aakhri-call, trend, asal-kahani, ghar-ki-kahaniyan, cartoons, islamic-story, qasas, seerat, gems, gems-class, trader, money-files, cycles, wafa; page = afroz, cartoons, neki, gems, trader, wafa). The hook is the story's strongest moment in Roman Urdu and follows the page word rules (gems: no fate/health/money claims; trader: no signals or promises; neki: no Arabic unless verified). LOOK at the cover yourself: text readable, face not under the title, women's hair covered, no logos, no real person, no captions burned in. Commit + push it, wait until its raw URL https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/covers/<page>/<id>.jpg returns 200, then pass `cover_url=<raw url>` to instagram_create_video_post. YouTube: after the upload, call youtube_update_video_thumbnail (account, video_id, image_url = the raw URL of covers/<page>/<id>-yt.jpg, 1280x720); this follows EVERY YouTube upload on EVERY channel, each with its own 1280x720 `--yt` thumbnail (Cartoons YT 214801, made for kids, too, in the cartoons style). If YouTube refuses (channel not verified for custom thumbnails / quota), write `yt_thumb: refused (<reason>)` in the plan entry and tell the user in that run's summary; it cannot be forced from our side. Facebook reels have no cover setting. MANDATORY (user 2027-01-02: "thumbnail ke baghair koi video nahi jaayegi"): if the cover step fails, retry once; if it fails again run the same command with `--fallback` (the series style on a clean still from auto/clips/<ID> or auto/cache/<ID>, else a title card in the series colours; it always succeeds). A video never goes out with no cover. Covers never change times, accounts or captions, and never reply to comments.**
**Title = suspense/curiosity hook from the story, never the topic, moral or ending; must be true to the video** (user 2027-01-02: "mauzu nahi daalna, suspense daalna ke banda kholne pe majboor ho jaaye"; e.g. "Bag Kholte Hi | Sab Chup | *Andar Kya Tha?*", not "Sach Bolo"; page word rules still apply). **Badge = series name · running number in posting order (reel_cover.py --badge auto)** (user 2027-01-02: "Do Bhai 1, phir Do Bhai 2 ... Pathar 16, 18, 19"; the number comes from the series plan file via auto/cover_series.json, not the file id; Aakhri Call keeps its episode number).

User's words (2026-12-18): "ये शेड्यूल टास्क में सेव कर लो, बार बार नहीं बदलना चाहिए। अब पूरा कंप्लीट हो गया।"

**RULE FOR EVERY AGENT / SCHEDULED TASK:** this is the final schedule. Do NOT change any time, any account, the number of posts, or a scheduled task's name/prompt/cron on your own (also not the growth agent). Change it ONLY when the user himself asks in his own words, and then update this file in the same commit. Older times in other guides (e.g. the table in RENDER_TASKS.md) are history; THIS file is the truth.

All times are Pakistan time (Asia/Karachi).

## 1. Connected accounts (Windsor.ai) — total 18

| Brand | Instagram | YouTube | Facebook Page |
|---|---|---|---|
| Mushtari Neki | @mushtarieneki 17841442568883333 | 178188 | CHALO NEKI KE TARAF 1531020293434977 |
| Mushtari Wafa | @mushtariewafa 17841473670198525 | 178209 | Wafa-e-Mushtari 107850922254910 |
| Mushtari Trader | @mushtaritrader 17841437644369584 | 178215 | Mushtari Trading Academy 1442612532274194 |
| Mushtari Cartoons | @mushtaricartoon 17841467610315623 | 214801 (made for kids) | Mushtaricartoon 1544190658774018 |
| Mushtari Gems | @mushtarigems 17841415252777362 | 222732 (in use since 2026-12-19) | — |
| Mushtari Perfume | @mushtariperfume 17841457082493521 | — | — |
| Mushtari Fancy Lights | @mushtarifancylights 17841420956014876 | — | — |
| Afroz Merchant (personal) | @afrozmerchant 17841402361889169 | 172109 | personal profile: no auto posting |

**Totals: Instagram 8 · YouTube 6 (all in use) · Facebook 4 = 18 accounts.**

## 2. Daily timeline (every day)

| Time | What | Where it goes | Scheduled task |
|---|---|---|---|
| every 3 h (:38) | TikTok mirror: new Afroz + Gems Instagram reels sent to their TikTok INBOX (user taps Post; TIKTOK.md) | Afroz TikTok + Gemstone TikTok (inbox) | trig_01Jj8QC3L8FEPmRNdQDuhBU3 |
| 2:37 AM | SECURITY AUDIT: repos + websites + Windsor history + scheduled tasks (read-only, SECURITY_AUDIT.md) | none (report to user) | trig_01LFiRwBqBrL66JyyDqC8aax |
| 5:31 AM | Neki: Seerat-un-Nabi (S.A.W) part | Neki IG + YT + FB | trig_015qZjzJD9KH9SvnaSaMNeYn |
| 5:57 AM | Afroz Merchant: Sabaq Kahani (emotional, original, 2D; SABAQ_AUTOMATION.md) | afrozmerchant IG (+ Afroz FB once connected) | trig_0128u3LEnj35oS8v6c36ZuDb |
| ~~7:21 AM~~ | ~~render Kamyabi ki Kahani~~ OFF since 2026-12-24 | — | trig_01MviQK7Tjj1HWohubFLYdE3 (disabled) |
| 9:47 AM | Jumma / Islamic-day check (see §3) | Friday: ALL channels | trig_01HdjZqvjCSEzk3Y685NoFh1 |
| 10:13 AM | Mushtari Cartoons 2D cartoon, MORNING (Ali + Dada Abbu) | Cartoons YT + FB + IG | trig_013ry3vxKYF45S5uAhrEHFuH |
| 12:47 PM | render Sabaq Kahani for next 6 AM (no posting) | — | trig_01BqbjZ6VHSsTiNQjg43viXN |
| 1:23 PM | Comment replies on the morning posts (brand accounts only, no posting) | — | trig_01EQwYY3brgqCNJn1rrJPBpw |
| 2:43 PM | Gems: collection reel (user's own stone videos, GEMS_COLLECTION.md) | Gems IG + YT 222732 | trig_01TGLdZPTKY9Wke5uwHewnNh |
| 3:31 PM | render Neki Qasas (no posting) | — | trig_01NZgudqVy6uwGAkabHrrRvK |
| 4:09 PM | render Family Mini Movie (no posting, FAMILY_AUTOMATION.md) | — | trig_01FDUKZ9wSaH5QtJRHXxw7Qp |
| 4:47 PM | render Wafa (no posting) | — | trig_01U5JMCXU3qEiiffUX7Niabi |
| 5:23 PM | Market Cycle explainer (13-day series from 22 Dec 2026, one global + one PSX video by turns: summary, KSE-100, gold, PSO, silver, HBL, DXY, FFC, bitcoin, Meezan, crude oil, SCB, Sazgar; CYCLES_AUTOMATION.md) | Trader IG + YT + FB only (afrozmerchant dropped 2026-12-24) | trig_016QtqUx81hp37iH84Tpov3W |
| ~~11:41 AM~~ | ~~BOOST: Trial Reel~~ OFF since 2026-12-24 | — | trig_01QQmtpdx3TL9aZnsjpKu5gM (disabled) |
| Sun 12:19 PM | BOOST: weekly analytics report (read-only; BOOST_ENGINE.md part 4) | none (report to user) | trig_019pTmw9tWJBMJVfZ2YBtiC7 |
| Mon 11:17 AM | PSX IPO list on mushtaritrader.com tab 21 (web search, website only) | none (website) | trig_01TSuscLAwFtrg9nErERXKXU |
| 6:13 PM | Mushtari Cartoons 2D cartoon, EVENING (+ renders next morning's) | Cartoons YT + FB + IG | trig_013L4kbHxtMprZgWeQTNRqQR |
| ~~6:29 PM~~ | ~~Kamyabi ki Kahani~~ OFF since 2026-12-24 | — | trig_01TV9sA8ekL19bUrK1X7Raaz (disabled) |
| 6:41 PM | render Trader (no posting) | — | trig_01TAhWcMawVkHb9tmUr9pDvf |
| 6:52 PM | Trader: daily Market Update (ONE picture: BTC, Gold, ETH, Silver, DXY, S&P 500, Nasdaq + liquidations + US events; ~12 s with our own music, before NY session) | Trader IG only | trig_016omXTuejdtnFtY7qTK8DE7 |
| 6:56 PM | Mushtari Cartoons: Family Mini Movie (1.5–2 min, 3D, ~7 PM) | Cartoons YT + FB + IG | trig_01Sp7MNXZrNc4sg5BspxybB5 |
| ~~8:07 PM~~ | ~~render Viral Reel~~ OFF since 2026-12-24 | — | trig_01DKd7yW6yuMA392NxXq3P9f (disabled) |
| 8:13 PM | Trader: Mushtari Money Files (one true money/scam story a day, original script; MONEY_FILES.md) — user approved 2026-12-29 | Trader IG + YT + FB + 1 promo story on afrozmerchant | trig_01LCCxJN3mqAjJT77DpoFUhY |
| 8:21 PM | Promo STORY: best brand reel of the last 48 h with "follow @brand" (PROMO_STORY.md) | afrozmerchant IG story only | trig_01AyMRp5xViMe6bWeWubSYvg |
| 8:40 PM | Neki: Qasas ul Anbiya part | Neki IG + YT + FB | trig_01RtN4xfCjaXALMy5pCPwmY7 |
| ~~9:13 PM~~ | ~~Viral Reel~~ OFF since 2026-12-24 | — | trig_014X42wsPE4tmc6wKxcojXcg (disabled) |
| 9:27 PM | Perfume reel + Fancy Lights reel (1 each) | Perfume IG, Fancy Lights IG | trig_01HaA9mfDYDC964RbwcdBY3W |
| 9:45 PM | Trader: ICT course part | Trader IG + YT + FB | trig_018y3pd6UgF1gP19xhNT1PdQ |
| 9:53 PM | Gems: "Aaj ka Pathar" (one stone a day, in order) | Gems IG + YT 222732 | trig_01TiKjdkeK2w8S8Pn9c6UnUX |
| 10:42 PM | Wafa: shayari (1-2 ashaar, ~15 s) | Wafa IG + YT + FB | trig_01Grhi4Pg6JaBfc6SS5GMReM |
| 11:07 PM | render next day's Seerat (no posting) | — | trig_01B9o7JZdMrVWeM8KNCrJ9oF |
| 11:37 PM | Growth agent: stats + comment replies (read-only, no posting) | — | trig_01CTddjR65XH9J8uk1LxUvZW |

## 3. Weekly / special
- **Every Friday (9:47 AM):** one cinematic Jumma hadith video (Sahih Bukhari) on ALL channels = 6 IG (Neki, Wafa, Trader, Gems, Perfume, Lights) + 3 FB (Neki, Trader, Wafa) + 4 YT (Neki, Wafa, Trader, Cartoons) = 13 posts (Afroz Merchant dropped 2026-12-24). The normal daily posts still go out on Friday.
- ~~Major Islamic days video on the personal accounts~~: OFF since 2026-12-24 (user: only Sabaq on Afroz Merchant).

## 4. Daily totals (normal day)

| Platform | Posts per day | Which |
|---|---|---|
| Instagram | 13 | Neki 2, afrozmerchant 1 (Sabaq only, since 2026-12-24), Cartoons 3 (2 kids + 1 family movie), Trader 2 (ICT part + Market Update), Gems 2 (stone + collection), Perfume 1, Fancy Lights 1, Wafa 1 |
| YouTube | 9 | Neki 2, Afroz Merchant 0, Cartoons 3, Gems 2, Trader 1, Wafa 1 |
| Facebook | 7 | Neki 2, Cartoons 3, Trader 1, Wafa 1 |
| **Total** | **33 posts/day** | from 15 different videos |
| Stories (since 2026-12-21) | 23/day | 15 IG "NAYI POST" teasers (one per IG post) + 7 FB page teasers (one per FB post) + 1 promo story on afrozmerchant |

Friday: 33 + 15 (Jumma) = 48 posts, and 23 + 10 (Jumma teasers: 7 IG + 3 FB) = 33 stories.

**Change 2026-12-20 (user asked):** one Family Mini Movie a day on Mushtari Cartoons YT + FB + IG at ~7 PM (6:56 PM task; render at 4:09 PM). "1 bar bas shaam 7 baje". YouTube made_for_kids FALSE for these. Guide: FAMILY_AUTOMATION.md, plan: auto/family_plan.json.

**Change 2026-12-19 (user asked):** Mushtari Gems YouTube 222732 is now used ("dono pe jainge gems ke post"): the 9:53 PM stone reel goes to IG + YT, one stone a day in order ("ek ek karke daalte jao"), and a new 2:43 PM collection reel from the user's own 18 stone videos (gems/raw) goes to IG + YT.

**Change 2026-12-18 (user asked):** Mushtari Cartoons now TWO a day, morning 10:13 AM + evening 6:13 PM (was one at 2:17 PM), because views are good on FB, IG and YT.

## 5. Fixed rules (unchanged)
- One post per brand per slot; check Windsor get_action_history before every post; never post twice.
- Personal accounts get only (since 2026-12-24): the Sabaq Kahani with Bilal + Abbu (5:57 AM) and its NAYI POST teaser story, the daily promo story (user 2026-12-19), or what the user himself asks.
- Islamic videos never go to Trader/Wafa, except the Friday Jumma video (user's request).
- Voice: Laksh only (VOICE LOCK). Cartoons: 2D cut-out style only (CARTOONS_AUTOMATION.md).

**Change 2026-12-19 (user asked):** daily Mushtari Trader Market Update at 6:52 PM PKT (ready by 7 PM, before the New York session): BTC + Gold + 24h crypto liquidations + headlines as news-style picture cards with music, Trader Instagram only. Instructions: MARKET_UPDATE.md.
**Change 2026-12-21 (user asked):** the Market Update is now ONE picture (7 markets: BTC, Gold, ETH, Silver, DXY, S&P 500, Nasdaq) shown as a ~12 s reel with our own saved music; still Trader IG only. January 2027 USD high-impact calendar poster: `auto/tools/usd_calendar_poster.py` + `trader/calendar/2027-01.json`.

**Change 2026-12-19 (user approved the growth plan, goal 10,000 views a day):** new 1:23 PM comment-reply task (replies only, brand accounts only). Trader ICT parts now go to Instagram and Facebook as the short 50-60 s cut (same file as YouTube). Post counts are unchanged.

**Change 2026-12-19 (user: "Haan story lagao"):** daily 8:21 PM promo story on afrozmerchant Instagram: the best brand reel of the last 48 h with "Is page ko follow karein @brand" and a tappable tag (PROMO_STORY.md). A story is not a post: the post totals stay the same. Trader's Instagram handle is @mushtaritrader (the old "@ushtaritrader" in captions was wrong and is fixed).

**Change 2026-12-21 (user asked: "jo bhi posting ho rahi hai, us ki story bhi laga diya karo, poori nahi"):** every post on every Instagram account (and the brand's Facebook Page where the post went) is followed by ONE short 10 s teaser story with a "NAYI POST" banner (STORIES.md, auto/tools/post_story.py). It replaces the old story JPEG. Stories are not posts: post counts and times are unchanged.

**Change 2026-12-22 (user asked):** 6-day Market Cycle explainer series (40-year charts of Gold, Silver, DXY, Bitcoin since 2016, Crude Oil with wars), one video a day at 5:23 PM PKT to Trader IG + YT + FB and afrozmerchant IG + YT, each with NAYI POST stories. While it runs: +2 IG, +2 YT, +1 FB posts and +3 stories a day; the task switches itself off after the 6th video.

**Change 2026-12-22 (user asked: "Ha sab mein lagao boost engine"):** BOOST ENGINE added (BOOST_ENGINE.md). (1) Daily 11:41 AM Trial Reel on afrozmerchant: +1 IG trial post a day (brands join when they pass 1,000 followers). (2) Every IG post tags afrozmerchant + a sister page. (3) Every IG post gets a question as its first comment. (4) Sunday 12:19 PM weekly analytics report. No other time or account changes.

**Change 2026-12-22 (user asked: "Mushtari Trader pe hi sab upload maro… ek din gold ki, ek din stock exchange ki"):** the 5:23 PM Market Cycle series now has 13 videos (7 Pakistan Stock Exchange videos added between the global ones), same accounts, same time; it now runs until about 3 Jan 2027. No new channels. Everything else unchanged.

**Change 2026-12-22 (user asked):** mushtaritrader.com tab 21 "Pakistan Stock Exchange" (live KSE-100 chart + sector rates via TradingView + IPO list); IPO list refreshed every Monday 11:17 AM. The 6:52 PM Market Update now also shows the KSE-100 close on PSX trading days.

**Change 2026-12-24 (user asked: "Afroz Merchant pe baaki saari post hi na karna, paise bhi zaya hote, bas yahi ek post karo Bilal aur Abbu wali"):** afrozmerchant IG + YT 172109 now get ONLY the 5:57 AM Sabaq Kahani (Bilal + Abbu) and its teaser story. Switched off: Kamyabi ki Kahani (post + render), Viral Reel (post + render), Trial Reel, Market Cycle on Afroz (stays on Trader), Jumma + Islamic-day video on Afroz (Jumma stays on the brand channels). The 8:21 PM promo story (a story, no render cost) stays. Reason: Sabaq ~1,200 views per post, the others 10-200.

**Change 2026-12-24 (user asked: "Mushtari Neki, Mushtari Cartoon aur Afroz Merchant … subah sirf 8 baje hi post hogi aur shaam ko Karachi time 8 baje"):** posting times of these 3 pages (Karachi time; tasks start 7:57 so the post lands at ~8:00):
- 7:57 AM: Neki Seerat (was 5:31 AM, trig_015qZjzJD9KH9SvnaSaMNeYn), Cartoons 2D kids cartoon (was 10:13 AM, trig_013ry3vxKYF45S5uAhrEHFuH), Afroz Sabaq Kahani (was 5:57 AM, trig_0128u3LEnj35oS8v6c36ZuDb).
- 7:57 PM: Neki Qasas (was 8:40 PM, trig_01RtN4xfCjaXALMy5pCPwmY7), Cartoons Family Mini Movie (was 6:56 PM, trig_01Sp7MNXZrNc4sg5BspxybB5).
- The 6:13 PM Cartoons evening kids cartoon no longer posts: it only renders tomorrow's 8 AM cartoon (trig_013L4kbHxtMprZgWeQTNRqQR). Cartoons = 2 posts a day.
- WhatsApp Seerat status pack moved from 5:53 AM to 8:13 AM (trig_01Wki2qRbPkkqusxwET48dv8).
- Other brands (Wafa, Trader, Gems, Perfume, Lights) unchanged for now; the user will give their posting plan.
- Same day, user: "Mushtari Gemstone pe jo pathar wali video hai … ye rakho (Islamic hissa rakho). 4 page pe Facebook, Insta, YouTube jod dena hai." Gems is the 4th focus page: Gems collection reel 7:57 AM (was 2:43 PM, trig_01TGLdZPTKY9Wke5uwHewnNh), Aaj ka Pathar 7:57 PM (was 9:53 PM, trig_01TiKjdkeK2w8S8Pn9c6UnUX), Islamic part kept. Afroz Sabaq now also goes to YouTube 172109 (trig_0128u3LEnj35oS8v6c36ZuDb). Facebook: Gems and Afroz Merchant have no Facebook Page in Windsor yet; add them to the tasks once connected.
- Same day, user: "Raat 8 baje bhi Sabaq Kahani lagao". Afroz Merchant = 2 Sabaq Kahani a day, 7:57 AM + 7:57 PM (trig_0128u3LEnj35oS8v6c36ZuDb, cron 57 7,19), render 12:47 PM + 10:47 PM (trig_01BqbjZ6VHSsTiNQjg43viXN). About 8,500 ElevenLabs credits per story.
- Same day, user (final): "Kahani Afroz Merchant mein subah 8 baje ek jayegi, aur shaam ko 8 baje main ek series bhej raha hoon … script likho aur 2-2 minute ki video banana." Sabaq back to 7:57 AM only (cron 57 7), render 10:47 PM. 8 PM slot on Afroz Merchant = new drama series (to be set up once the user sends it).

**Change 2026-12-24 night (user: "ye paanchon pe jo post hoti hai, us ki story Afroz Merchant pe lagaya karo"):** the promo story task now runs at 12:21 PM, 6:21 PM and 11:21 PM PKT and puts ONE story on afrozmerchant for every new reel of Neki, Cartoons, Gems, Perfume and Trader (not the Market Cycle/PSX series, not Jumma greetings). Wafa and Fancy Lights are no longer promoted on Afroz. See PROMO_STORY.md.

**One-time 2026-12-25 (user: "Haan 12 baje teeno jagah post kar do"):** Quaid-e-Azam Day video specials/QD2026-quaid-day-teen-lafz.mp4 at 12:00 PM PKT on Afroz Merchant (IG + YT), Mushtari Neki (IG + YT + FB) and Mushtari Cartoons (IG + FB + YT, made_for_kids false), with NAYI POST stories. No promo story of the same video on Afroz.

**Change 2026-12-27 (user):** Trend Agent (TREND_AGENT.md): 10:43 AM one trend Short on Afroz YouTube 172109 only; 3:43 PM one trend reel on afrozmerchant Instagram only; different topics; first videos go to the user for approval. Tasks: YouTube trig_019xUbeYq1uPkNSmGUx2vboX, Instagram trig_01GXrVsehFaggF5td7jR4biR. The 11:37 PM growth agent now also reads the 4 Facebook pages and writes auto/trend_picks.json (Neki hook, Wafa theme, Cartoons topic) for the next day.
**Change 2026-12-27 (user: "Haan aise kar do"):** Gems morning 7:57 AM = Pathar Ki Nazakat (stone care, auto/gems_nazakat_plan.json, trig_011JDP3CX6JJ6gwXYw7hHsJi, IG + YT 222732). The Gems collection reel moved to 2:43 PM (trig_01TGLdZPTKY9Wke5uwHewnNh). Aaj ka Pathar stays 7:57 PM.
**Change 2026-12-27 (user sent the 2027 US news calendar: "mushtari trader pe laga dena logo laga ke"):** posted trader/posts/2027-us-news-calendar.jpg on Trader IG (18141165925660921) and FB Trading Academy (1442612532274194_122110669713578932); mushtaritrader.com Calendar tab now has NFP and a 2027 full-year grid with the logo. New daily 5:13 PM task trig_0191t2J4iX3Yq78n8w5QYkwd: story on Trader IG + FB the day before every NFP/CPI/PPI/PCE/FOMC (auto/tools/news_reminder.py). Note: the user's picture differs from the official schedule we use for PPI 16 Sep (official 10 Sep), June PCE (missing in picture, official 25 Jun), FOMC 28 Apr and 28 Jul (missing in picture) and 26-27 Oct (in picture, not in the Fed list); we kept the official dates.

**Change 2026-12-27 (user asked: "jis waqt zyada public active ho us waqt video upload karo" + "Haan sab shift kar do"):** BEST-TIME ENGINE (auto/tools/best_time.py → auto/best_times.json; 45 days of Instagram views per posting hour, each post divided by its page's median, 3-hour Pakistan-time slots, a slot needs 3+ posts). This replaces the 2026-12-24 "8 AM + 8 PM only" rule. New posting times (Karachi):
| Page | Task | Old | New | Why (engine score; 1.0 = page average) |
|---|---|---|---|---|
| Afroz IG | Trend IG reel (trig_01GXrVsehFaggF5td7jR4biR; posts an unposted rendered TI first) | 3:43 PM | 12:13 AM | 3-6 PM worst 0.24; 12-3 AM 1.53 (16 posts) |
| Afroz IG+YT | Do Bhai (trig_01WMrqkgou47hHz8UMvnwyPN) | 7:58 AM | 3:13 AM | 3-6 AM 8.82 (5 posts) |
| Afroz IG+YT | Sabaq Kahani (trig_0128u3LEnj35oS8v6c36ZuDb) | 7:57 PM | 5:43 AM | 3-6 AM; 6 PM-9 PM only 0.58 |
| Afroz IG+YT | Asal Kahani check (trig_01T2BDzHT88PGsCtTq9xUJGv) | 2:13 PM | 10:13 AM | 9-12 AM 1.04 vs 12-3 PM 0.96 |
| Afroz YT | Trend YT Short | 10:43 AM | unchanged; uploads may use publish_at 9 PM | YouTube gives no hour data |
| Gems | Pathar Ki Nazakat (trig_011JDP3CX6JJ6gwXYw7hHsJi) | 7:57 AM | 9:57 PM | 9 PM-12 AM 12.5; 9 AM-12 PM worst 0.2 |
| Gems | Collection reel (trig_01TGLdZPTKY9Wke5uwHewnNh) | 2:43 PM | 11:13 PM | same |
| Gems | Aaj ka Pathar | 7:57 PM | unchanged | 6-9 PM 2.2 |
| Cartoons | 2D cartoon (trig_013ry3vxKYF45S5uAhrEHFuH) | 7:57 AM | 9:57 AM | 9-12 AM 0.93 (7 posts) |
| Cartoons | Ghar Ki Kahaniyan (trig_01B5GW7rEEiNsbrud9PqnQdC) | 8:17 AM + 8:17 PM | 11:17 AM + 9:17 PM | spread out; 9 PM-12 AM 3.44 |
| Cartoons | Family movie | 7:57 PM | unchanged | 6-9 PM 1.73 (best) |
| Neki | Seerat (trig_015qZjzJD9KH9SvnaSaMNeYn) | 7:57 AM | 5:31 AM | 3-6 AM 1.23 (11 posts); 9 AM-3 PM worst |
| Neki | Qasas (trig_01RtN4xfCjaXALMy5pCPwmY7) | 7:57 PM | 9:03 PM | 9 PM-12 AM 2.53 |
| Trader | Market Cycle/PSX (trig_016QtqUx81hp37iH84Tpov3W) | 5:23 PM | 1:43 PM | 3-6 PM 0.65; 12-3 PM 1.15 |
| Trader | Market update 6:52 PM, ICT 9:45 PM | | unchanged | 6-9 PM 1.05, 9 PM-12 AM 1.0 |
| Wafa 10:42 PM, Perfume + Lights 9:27 PM | | | unchanged | already in the best slot (9 PM-12 AM) |
Render tasks, stories, comment replies, reports: unchanged. Weak evidence: Perfume/Lights 14 posts each; content matters more than hour on Afroz. Re-run the engine weekly and suggest (not make) further moves.

**Change 2026-12-27 (user asked: "Perfume aur Light ki posting band kar do … bas Mushtari Cartoon, Afroz Merchant, Mushtari Neki, ye 3 channel pe focus karo, aur Mushtari Trader pe sirf market update … picture form mein"):**
- Perfume + Fancy Lights daily post DISABLED (trig_01HaA9mfDYDC964RbwcdBY3W). Left unposted: Perfume 1 rendered, Lights 16 rendered. Jumma video STILL goes to every brand account incl. Perfume and Lights (user: "nahi, Jumme ki posting rakhna").
- Mushtari Trader: ICT course post (trig_018y3pd6UgF1gP19xhNT1PdQ) and its render (trig_01TAhWcMawVkHb9tmUr9pDvf) DISABLED. The daily 6:52 PM market update is now ONE still picture shown as a ~12 s reel with soft music (user: "picture post ki shakal mein peeche halka halka music"), no zoom; story = the picture. The Market Cycle/PSX series (1:43 PM, 8 videos left) finishes and then turns itself off. The 5:13 PM news-reminder story stays.
- Focus pages: Mushtari Cartoons, Afroz Merchant, Mushtari Neki (no change to their tasks).
- Same day, user: "Mushtari Wafa daily chalega jaise chal raha hai. Sirf Mushtari Fancy Light aur Mushtari Perfume, wo khaali ab Jumme ki sirf posting karna. Jab mera stock aa jayega tab main aur pictures dunga, to phir lagana." → Wafa unchanged. Perfume + Lights = Jumma video only, until the user sends new stock pictures; then ask him before turning the daily task (trig_01HaA9mfDYDC964RbwcdBY3W) back on.
- Same day, user: "jo timing hai wo dekh lena, jis waqt public zyada ho us waqt post karna. Agar aapko lage bhi ki is waqt zyada public active hai tab bhi post kar dena." → EXCEPTION to the rule at the top: the Sunday 12:19 PM weekly analytics task (trig_019pTmw9tWJBMJVfZ2YBtiC7) re-runs the best-time engine and may move POSTING times of the active pages by itself (new slot 5+ posts and score +0.3 or more; 90 min gap per page; render stays 2 h before post; post count, accounts and prompts unchanged), writing each move here. No other agent changes times.

**Change 2026-12-29 (user approved HC01: "Ha theek hai, har 2 din baad lagao"):** new Gems "Pathar Class" (Heera Class 1-10, then Yaqoot, Feroza, Pukhraj, Zamurrad) on Gems IG + YT 222732, one class every 2nd day at ~10:47 PM PKT (trig_014yUBqQUbUziuMoxqgRFhR6; daily task decides post day / render day, GEM_CLASS.md). The daily Aaj ka Pathar, Nazakat and collection reels are unchanged.

**Change 2026-12-29 (user: "Roz ek kahani lagao"):** one Islamic Sabaq Kahani a day on Mushtari Neki IG + FB + YT 178188 at 11:41 PM PKT (Neki's best 9 PM-12 AM slot, 2 h 38 min after Qasas). The same task renders the next day's story (FREE pictures, Laksh voice only). Task trig_01MAQvmKHm9GCpbifffSUZea, guide ISLAMIC_STORY.md, plan auto/islamic_story_plan.json. IS001 posted 2026-12-29 03:16 PKT, so the first new post (IS002) goes out on 2026-12-30. Neki = 3 posts a day.

**Change 2026-12-29 (user: "haan bana do section"):** mushtarigemjewller.com has a "Hamari Videos" section (Gems YouTube videos, filters Aaj ka Pathar / Nazakat / Collection / Pathar Class) read from videos.json. Daily 1:07 AM PKT task trig_016ZGCPV6mWeNo7L8cVkqde4 runs auto/tools/gems_site_videos.py and pushes videos.json (website only, no posting).
**Change 2027-01-01 (user: "jem stone wali website pe video nahi daalna, jo hai wo sahi hai"):** that daily refresh task is DISABLED. The site keeps its current 32 videos; add no more unless the user asks.

## Audit note 2026-12-31 (ids only, nothing changed)
- RENDER: Do Bhai (Afroz) + 2 Ghar Ki Kahaniyan (Cartoons), Plan B, 12:43 AM PKT = trig_01YRZmnqnjATKPZVrMmJuUrB (user 2026-12-26).
- WhatsApp status videos: Qasas + Viral, 9:31 PM PKT = trig_01N8jkxPdfET3EkZFCiXHY1j (user 2026-12-19).
