# Trend Agent: Afroz Merchant (user 2026-12-27)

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
