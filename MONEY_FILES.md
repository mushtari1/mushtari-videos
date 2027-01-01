# Mushtari Money Files (مشتری منی فائلز) — daily on Mushtari Trader

User 2026-12-29: sample MF001 Double Shah approved ("Ha sai hai karo post"). The 3 Instagram links he sent
(@thedarkmoneyfiles, @the_kissax, reel DhhmuP3RHb5) are the STYLE reference for Mushtari Trader: true money,
scam and market-crash stories told like a thriller. NEVER use their transcripts, clips, audio, pictures or
wording: research the case ourselves and write an ORIGINAL Urdu script.

## Where
ONLY Mushtari Trader: IG 17841437644369584 (reel + first comment + NAYI POST story), YT 178215
(public, made_for_kids false, category 27, "#shorts" only if 60 s or shorter), FB Mushtari Trading Academy
1442612532274194 (create_reel if 90 s or shorter, else create_video_post). Never Afroz, never any other brand.
AFROZ STORY (user 2026-12-29: "jab Mushtari Trader pe post ho to Afroz Merchant pe story bhi dale, daily ki ek"): after each Trader post, ONE promo story on Afroz IG 17841402361889169 made with `python3 auto/tools/promo_story.py <mp4> trader stories/promo/<date>-trader-<id>.mp4` (tag @mushtaritrader). Story only, never a feed post or YouTube on Afroz.
One episode a day, 8:13 PM PKT (trig in SCHEDULE.md). Plan: auto/money_files_plan.json.

## Truth rules
- Only well-documented cases with a court verdict, official finding or the person's own admission. Facts from
  2+ reliable sources (Wikipedia + the news/court sources it cites, Dawn, BBC, Reuters, SEC/DOJ pages), listed
  in "sources"; write unclear numbers as "taqreeban" or leave them out. No guesses about living people beyond
  the record (defamation). Say "taleemi video, financial advice nahi".
- NEVER show a real person's face or likeness: places, objects, documents (no readable text), money, screens.
- No logos of companies/banks; no readable text or numbers in pictures.
- End with a clear sabaq for the viewer (how to spot the trap) + a comment question.

## Format (copy auto/money_files/MF001-double-shah.json)
handle @mushtaritrader, voice Laksh, voice_speed 1.0 (never faster), music "suspense" 0.2, series
"مشتری منی فائلز", part "فائل نمبر <n>", subs true, 12-15 scenes, length [70, 110]. Every scene: Urdu `text`,
`roman`, Devanagari `say` with nukta (talaffuz rule), `hl`, `img` (FREE pictures: sd-turbo / saved), move, fx,
sfx. Outro: big1 "مشتری منی فائلز", big2 = case name, line "اگلی فائل جلد", comment question.
Steps: python3 auto/library.py budget → cd auto && python3 talaffuz_run.py money_files/<id>-<slug>.json →
python3 cinema_engine.py money_files/<id>-<slug>.json ../trader/money_files/<id>-<slug>.mp4 (must show
LENGTH OK and no "voice fitted ... x1.1+": shorten lines instead) → 12-frame sheet you look at →
python3 tools/upload_gate.py ../trader/money_files/<id>-<slug>.mp4 money_files/<id>-<slug>.json (only GATE: OK).

## Caption
Line 1 = the shock hook. "Mushtari Money Files · File No. <n>: <CASE>", 5-6 bullet facts, "📌 Sabaq: …",
the question, "Follow @mushtaritrader — har file ek naya sabaq", sources line + "Taleemi video, financial
advice nahi", 6-8 hashtags (#MoneyFiles #Scam #<case> #FinancialAwareness #MushtariTrader …).
user_tags afrozmerchant + mushtarigems. First comment: "Agli Money File kis scam par ho?" style question.

## STYLE of the 3 reference reels (user 2026-12-29: "teenon reels isi style ki banana")
The reference reel (@thedarkmoneyfiles DhhmuP3RHb5) is a SHORT illustrative scam story (a found crypto wallet
with a big USDT balance behind two locks), in mixed Roman Urdu + English, that cites security reports and ends
with a yes/no question (#ScamAlert). So the plan alternates two kinds:
- kind "trick": one of today's scam tricks told as a short story about an ordinary person ("misaal ki kahani",
  say so once on screen/caption), every step of the trick, then "aise bachein" (3 points) and a yes/no question.
  Facts about the trick from 2+ security sources (FIA/PTA/SBP advisories, Kaspersky, ESET, Chainalysis, FTC).
  45-75 s, fast cuts, suspense music, one big hook word on screen in the first second.
- kind "case": a real documented case (rules above), 70-110 s.
Never copy their wording, pictures, voice or audio.


## Cover
- **Cover (SCHEDULE.md COVER):** after `GATE: OK` run `python3 auto/tools/reel_cover.py <mp4> --series money-files --title "<hook, 2-3 lines, *key line*>" --badge "Money Files · <n>" --out covers/trader/<id>.jpg --yt`, look at it, push, raw URL 200, then `cover_url` on instagram_create_video_post and youtube_update_video_thumbnail with the `-yt.jpg` after the YT upload. If the cover fails, post without it and say so.