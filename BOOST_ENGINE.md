# BOOST ENGINE (user asked 2026-12-22: "aisa koi engine lagao sab ke saath jo video boost ho… sab har jagah Mushtari ho"; approved all 4 parts: "Ha sab mein lagao boost engine")

**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

**🗣️ SABAQ TALAFFUZ (user 2027-01-02: "kaafi videos mein sabaq ko sabka bolta hai. Sabaq hamein ye mila is se, ye alfaaz use kiya karo aur talaffuz baar baar check kiya karo"):** Sabaq: always voiced with the talaffuz_dict spelling and checked strictly after every take; lesson line = 'Is kahani se hamein ye sabaq milta hai'. Talaffuz check (talaffuz.py / talaffuz_check.py) is run on EVERY video before upload. (Spelling = सबक WITHOUT the nukta: with सबक़ Laksh says "sabka"; cinema_engine.voice() fixes it for every voice, and both checks print SABAQ WRONG / fail unless the Urdu listener hears سبق or سبک. Urdu lesson line: "اس کہانی سے ہمیں یہ سبق ملتا ہے: ...".)

**🖼️ COVER ON EVERY REEL (user 2027-01-02: "Haan har reel par lagao"; each page and each series has its own fixed look, "sab page pe ek jaisa nahi"):** after `GATE: OK`, for every Instagram reel / video post run `python3 auto/tools/reel_cover.py <mp4> --series <series> --title "<hook, 2-3 short lines, *key line*>" --badge "<SERIES · n>" --out covers/<page>/<id>.jpg --yt` (series names: the SERIES dict at the top of the tool, e.g. sabaq, do-bhai, aakhri-call, trend, asal-kahani, ghar-ki-kahaniyan, cartoons, islamic-story, qasas, seerat, gems, gems-class, trader, money-files, cycles, wafa; page = afroz, cartoons, neki, gems, trader, wafa). The hook is the story's strongest moment in Roman Urdu and follows the page word rules (gems: no fate/health/money claims; trader: no signals or promises; neki: no Arabic unless verified). LOOK at the cover yourself: text readable, face not under the title, women's hair covered, no logos, no real person, no captions burned in. Commit + push it, wait until its raw URL https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/covers/<page>/<id>.jpg returns 200, then pass `cover_url=<raw url>` to instagram_create_video_post. YouTube: after the upload, call youtube_update_video_thumbnail (account, video_id, image_url = the raw URL of covers/<page>/<id>-yt.jpg, 1280x720); this follows EVERY YouTube upload on EVERY channel, each with its own 1280x720 `--yt` thumbnail (Cartoons YT 214801, made for kids, too, in the cartoons style). If YouTube refuses (channel not verified for custom thumbnails / quota), write `yt_thumb: refused (<reason>)` in the plan entry and tell the user in that run's summary; it cannot be forced from our side. Facebook reels have no cover setting. MANDATORY (user 2027-01-02: "thumbnail ke baghair koi video nahi jaayegi"): if the cover step fails, retry once; if it fails again run the same command with `--fallback` (the series style on a clean still from auto/clips/<ID> or auto/cache/<ID>, else a title card in the series colours; it always succeeds). A video never goes out with no cover. Covers never change times, accounts or captions, and never reply to comments.**
**Title = suspense/curiosity hook from the story, never the topic, moral or ending; must be true to the video** (user 2027-01-02: "mauzu nahi daalna, suspense daalna ke banda kholne pe majboor ho jaaye"; e.g. "Bag Kholte Hi | Sab Chup | *Andar Kya Tha?*", not "Sach Bolo"; page word rules still apply). **Badge = series name · running number in posting order (reel_cover.py --badge auto)** (user 2027-01-02: "Do Bhai 1, phir Do Bhai 2 ... Pathar 16, 18, 19"; the number comes from the series plan file via auto/cover_series.json, not the file id; Aakhri Call keeps its episode number).

**🔎 SEO ON EVERY POST (user 2027-01-02: "mere har page ke saath SEO connect karo"; brand name first, e.g. "Mushtari Gems" search → our page):** applies to every Instagram, YouTube and Facebook post, together with the COVER rule above. It never changes times, accounts or prompts in SCHEDULE.md and never overrides a page's word rules (gems: no fate/health/money claims, no prices; trader: no signals, no guarantees; Afroz: no Islamic extras beyond the rules, no Jumma on Afroz; neki: no Arabic unless verified).
- Caption line 1 = the main search keyword said naturally, Roman Urdu plus the English word people search (e.g. "Feroza stone (Turquoise) ki asli pehchan", "Gold trading Urdu mein: market structure"). Put the brand name (Mushtari Gems / Mushtari Trader / Mushtari Cartoons / Mushtari Neki / Mushtari-e-Wafa) once in the caption.
- 5-8 hashtags: 2-3 broad (#pakistan #urdu #reels), 2-3 niche (#feroza #goldtrading #urducartoon #urdushayari), 1-2 brand (#mushtarigems #mushtaritrader #mushtaricartoons #mushtarineki #mushtariwafa #afrozmerchant). No hashtag stuffing.
- YouTube: title starts with the keyword, under 70 characters, brand name at the end if it fits ("Feroza Stone ki Pehchan | Mushtari Gems"). Description lines 1-2 = the keyword sentence + the brand website link; then the story text; LAST lines = the brand's other pages (Instagram, Facebook, links page). 8-12 tags (keyword, Roman Urdu + English variants, brand name). Always `default_language: "ur"` and `default_audio_language: "ur"` (leave audio out only if nobody speaks). Cartoons stays made_for_kids.
- Website link per brand: Gems https://mushtarigemjewller.com/ · Trader https://mushtaritrader.com/ · Fancy Lights https://mushtarifancylight.com/ · Perfume https://mushtariperfume.com/ · Cartoons https://mushtaritrader.com/links.html#mushtari-cartoons · Neki https://mushtaritrader.com/links.html#mushtari-neki · Wafa https://mushtaritrader.com/links.html#mushtari-e-wafa · Afroz https://mushtaritrader.com/links.html#afroz-merchant. Mushtari TV / Games promos link https://mushtaritrader.com/tv/ and https://mushtaritrader.com/games/.
- Instagram alt_text: instagram_create_video_post has NO alt_text field (checked 2027-01-02), so skip it; the caption's line 1 carries the keyword.
- Facebook: same line-1 keyword and 3-5 of the same hashtags; add the brand website link at the end.

Every POSTING task reads this file and applies parts 2 and 3 to every Instagram post it makes.
Legit growth only: never buy views, followers, likes or comments; no follow/unfollow tricks; no comment spam on other people's posts.

## 1. Trial Reels (daily 11:41 AM PKT task, "BOOST: Trial Reel")
- Instagram only allows Trial Reels on accounts with about 1,000+ followers. On 2026-12-22 only afrozmerchant qualifies (3,376). Brands: Gems 302, Neki 28, Cartoons 16, Wafa 10, Trader 9, Perfume 8, Lights 1. They refused `trial_params` on 2026-12-18.
- **OFF since 2026-12-24** (user: "Afroz Merchant pe bas yahi ek post karo Bilal aur Abbu wali"): no more Trial Reels on afrozmerchant; the task trig_01QQmtpdx3TL9aZnsjpKu5gM is disabled. Old rule kept below for reference.
- So each day: ONE Trial Reel on afrozmerchant (17841402361889169). It re-shares one of its OWN older reels to non-followers. Use only reels from the allowed personal series: Kamyabi ki Kahani (legends/), Viral Reel (viral/), Sabaq Kahani (personal/AS*), Market Cycle (trader/videos/cycle-*). Never brand-only content (Neki/Wafa/Gems/Perfume/Lights/Cartoons) and never Islamic-only content outside the Sabaq series.
- Pick: Windsor get_data instagram on 17841402361889169 (media_id, media_caption, timestamp, media_views, media_reach, media_shares, media_saved; last_30dT). Take the best reel by views + 3x shares + 2x saves that is at least 5 days old, has its mp4 in the repo, and is not in auto/boost_plan.json yet. Map the caption to the plan file to find the mp4.
- Post with instagram_create_video_post: video_url = its raw.githubusercontent.com URL, a NEW short caption (new hook line + same hashtags), trial_params {"graduation_strategy": "MANUAL"} (MANUAL so followers never get a double; the user can share a winner from the app), user_tags per part 2.
- If Instagram refuses trial_params, do not post a normal duplicate: log the error and stop.
- When the weekly report (part 4) sees a brand pass 1,000 followers, add that brand here (its own reels only) and tell the user.

## 2. Cross-tags (user_tags on every Instagram post)
Each tag puts the post in that account's "Tagged" tab and notifies it, so followers flow between our pages.

| Posting account | user_tags |
|---|---|
| Neki (mushtarieneki) | afrozmerchant, mushtariewafa |
| Wafa (mushtariewafa) | afrozmerchant, mushtarieneki |
| Trader (mushtaritrader) | afrozmerchant, mushtarigems |
| Gems (mushtarigems) | afrozmerchant, mushtariperfume |
| Perfume (mushtariperfume) | afrozmerchant, mushtarigems |
| Fancy Lights (mushtarifancylights) | afrozmerchant, mushtariperfume |
| Cartoons (mushtaricartoon) | afrozmerchant, mushtarieneki |
| afrozmerchant: Market Cycle | mushtaritrader |
| afrozmerchant: Sabaq / Jumma | mushtarieneki |
| afrozmerchant: Kamyabi / Viral / promo | (none) |

- Stories: no user_tags unless the story task already sets them (promo_story.py does).
- If a call fails because of a tag, post again ONLY after get_action_history / get_data shows nothing was published, and then without user_tags.

## 3. First comment = a question (every Instagram post, brands and afrozmerchant)
- Right after the post, instagram_create_comment on the new media: one short Roman Urdu question that people can answer in one word, tied to the video (e.g. Trader: "Aap ke hisaab se agla bada move Gold ka upar ya neeche? 👇"; Neki: "Is waqiye se aap ne kya seekha? Ek lafz mein likhein 👇"; Gems: "Aap ka pasandeeda pathar kaunsa hai? 💎").
- Plus one line pointing to the sister page, e.g. "Aur sabaq: @mushtarieneki".
- Rules stay: Gems no prices and no fate/health/money claims; Trader no signals; Cartoons: never ask kids to comment on YouTube (YouTube 214801 is made for kids; this part is Instagram only).
- Never reply to other people's comments on the personal accounts (the comment-reply tasks skip them).

## 4. Weekly report (Sunday 12:19 PM PKT task, "BOOST: Weekly analytics")
- Windsor get_data for the last 7 days vs the 7 days before: Instagram per account (views, reach, shares, saves, follows by post), YouTube per channel (views, engaged views, subscribers if available), Facebook pages, follower counts.
- Find the best hour, length, hook style and topic per brand; check whether tagged/first-comment posts did better; check Trial Reel results in auto/boost_plan.json.
- May edit caption / hook / hashtag / topic guidance in the brand guides and this file. It must NOT change posting times or SCHEDULE.md by itself: it suggests time changes to the user, who decides.
- Append the week to auto/boost_plan.json ("weeks"), commit, push, and send the user a short Roman Urdu report (top post per brand, followers +/-, one suggestion).
