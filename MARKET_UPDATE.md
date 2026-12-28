**🔒 RECHECK GATE BEFORE EVERY UPLOAD (user 2026-12-28: "video banne ke baad recheck ho, saare talaffuz check ho, saare word check ho, phir upload ho"):** after a video is rendered, and again right before ANY upload of it (Instagram reel/post, YouTube, Facebook, and the NAYI POST / promo story of it), run `python3 auto/tools/upload_gate.py <video.mp4>` (it finds the script json itself; pass it as a 2nd argument if it cannot). It runs the RECHECK ENGINE `auto/tools/recheck.py` on the FINAL mp4: video/audio streams, length, loudness, long silences, banned words, and EVERY spoken word lined up with the script (two listeners: Whisper small, then medium when in doubt). Its record goes in auto/recheck/ (commit it). Last line `GATE: OK` → upload. `GATE: BLOCKED …` → upload NOTHING: fix the flagged lines (Devanagari `say` or reword), re-render, run the gate again; if it still fails, tell the user what failed. A video without `GATE: OK` is never uploaded. Names Whisper always mishears go into auto/recheck_rules.json "heard_ok", never lower the limits.**

> **FREE MODE since 2026-12-25 — read FREE_MODE.md first; it wins over every line below.**
> User: "Haan sab muft banao" / "kal se koi bhi 11 Labs ka credit use nahi karna, sab free wali mein banana".
> No ElevenLabs credits and no Gemini money for any video: voices = free OmniVoice, sound effects = Earshot,
> pictures = saved ones or free sd-turbo (places/objects), motion = free camera motion / saved clips, no Veo,
> music = saved tracks, speech check = `auto/tools/stt_check.py` (never ElevenLabs scribe). The engines enforce it
> (FREE_MODE in auto/library.py). A key check that fails no longer stops a render. If a needed picture cannot be
> made free (e.g. a shadow scene), reuse a saved picture ("reuse_img") instead of paying.

**CAPTION HOOK (growth agent 2026-12-23):** line 1 of the Instagram caption is a short QUESTION about the day's biggest confirmed move (e.g. "Bitcoin ek din mein 3.8% upar kyun gaya? 👀"), written from the card's own numbers; the '📊 Market Update | <date> | New York session se pehle' line becomes line 2. No predictions, no signals.

# Mushtari Trader: daily Market Update (7 PM PKT, before the New York session)

> **BOOST ENGINE (2026-12-22):** on every Instagram post also apply BOOST_ENGINE.md parts 2 and 3 (user_tags cross-tags + a question as the first comment).

**📣 NEW-POST STORY (user 2026-12-21): after every post, a 10 s teaser story on the same Instagram account (+ the Facebook Page if posted there): see STORIES.md. It replaces the story JPEG.**


**2026-12-21 final (user: "automatic post kar dena, khud andar koi music laga dena"): auto-post continues, with our own saved music.**

**PSX / KSE-100 (user 2026-12-22: "Pakistan Stock Exchange ki bhi update diya karo Mushtari Trader par"):** on PSX trading days
(Mon-Fri) the agent finds TODAY's KSE-100 closing level and % change with a web search and confirms it in 2 reliable sources
(Business Recorder, Dawn, Express Tribune, Profit, PSX). Then run `python3 market_update.py --kse=<close>,<pct>` (e.g.
`--kse=167273.37,-1.07`). It adds a "PSX KSE-100" bar to the card and a line to the caption. If the close is not confirmed in
2 sources, or it is a weekend/holiday, run without `--kse` (never guess the number). Never scrape dps.psx.com.pk.
**Website PSX rates (user 2026-12-22: "website pe stock ke rates nahi aa rahe"):** in the same run, also
`python3 auto/psx_rates.py /home/user/mushtaritrader --kse=<close>,<pct>,<YYYY-MM-DD>` (leave out --kse if not confirmed; the
last confirmed KSE-100 stays), then commit + push psx/rates.json in the mushtaritrader repo. TradingView's free widgets show no PSX data.

User's request 2026-12-19: "Mushtari Trader ki Insta par daily ek market update, shaam mein New York session se pehle 7 baje.
Bitcoin aur gold ki jo bhi liquidation hoti hai, news pattern mein, achha sa music laga ke, picture form mein post ho."

Reply/notify in **Roman Urdu**. Target: ONLY Mushtari Trader Instagram (Windsor instagram account `17841437644369584`).
Never the personal accounts (afrozmerchant 17841402361889169, YouTube 172109), never Neki/Wafa/Cartoons/Gems/Perfume/Lights.

> **PICTURE + SOFT MUSIC since 2026-12-27 (user: "Mushtari Trader pe sirf market update … daily ek chhoti si market update sirf picture form mein do", then "lekin picture post ki shakal mein peeche halka halka music hona chahiye").**
> The card is posted as a STILL ~12 s reel: no zoom, no movement (market_update.py STILL mode, default; MARKET_STILL=0 brings back the zoom), our saved `trader_beat` music at volume 0.35. Instagram's API cannot put music on a photo post, so this still reel is the "picture post". Story = the cover.jpg as an image story. Mushtari Trader now gets only this daily update (plus the Market Cycle/PSX videos until that series ends, and the news-reminder story); the ICT course is stopped.

## What it is
**Since 2026-12-21 (user: "khali ek picture form mein", then "silver aur DXY", "SP500 aur Nasdaq"): ONE picture card**, shown as a ~12 s Reel
(slow zoom, our own saved `trader_beat` music, no voice). The card has 7 markets: Bitcoin and Gold (price, 24h %, H/L, mini chart),
then two rows of small boxes: Ethereum, Silver, DXY / S&P 500, Nasdaq, 24h crypto liquidations; then today's US events in PKT + up to 3 headlines.
Sources: Binance (BTC, ETH, PAXG chart), api.gold-api.com (gold and silver spot), Yahoo Finance chart API (DXY = DX-Y.NYB, S&P 500 = ^GSPC,
Nasdaq = ^IXIC, silver daily % from SI=F; daily % = last price vs previous close, labelled "aaj"). If Yahoo fails, that box shows "--": still post.
Gold has no public liquidation data, so gold shows price, range and chart only (do not invent gold liquidations).
**Music:** the Instagram API cannot pick Instagram's trending songs, and other people's songs are never used (rule). Always our own saved music.
The old 6-card reel is still in the script (`python3 market_update.py --cards`) only if the user asks for it again.

## Steps
1. Attach repo `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos.
   `pip install --break-system-packages -q numpy pillow` only if missing. Fonts come from `auto/assets/fonts`.
2. **One post per day:** open `auto/market_plan.json`. If today's Pakistan date (Asia/Karachi) is already there with `ig_media`, stop quietly.
   Also call Windsor `get_action_history` and check that no market update was posted to 17841437644369584 today.
3. `cd auto && python3 market_update.py` → writes `trader/market/<date>-market-update.mp4`, `<date>-cover.jpg`, `<date>.json`, `<date>-caption.txt`.
   - Exit code 2 = live prices could not be read: do NOT post anything; tell the user (Roman Urdu) and stop.
   - The liquidation card appears only when two Gemini searches agree; if it is missing, post without it.
   - Look at the picture (`<date>-cover.jpg`, it is the card) before posting: all 7 numbers readable, nothing cut off.
4. Commit the four files + `auto/market_plan.json` (git -c user.name="Claude" -c user.email="noreply@anthropic.com", usual Co-Authored-By/Claude-Session trailer) and push
   (`git -c push.negotiate=true push origin HEAD:main`; on rejection `git pull --rebase` and push again).
   Wait until `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/trader/market/<date>-market-update.mp4` returns 200.
5. Post: Windsor `instagram_create_video_post`, account `17841437644369584`, `video_url` = the raw URL, `share_to_feed` true,
   caption = the text of `<date>-caption.txt` exactly. If the call times out, check `get_action_history` before anything else: NEVER post twice.
6. Add `{"date", "file", "ig_media", "btc", "gold", "liq_total"}` for today to `auto/market_plan.json`, commit, push.
7. Send the user one short Roman Urdu line: posted or not, BTC and gold numbers, liquidation total (or "liquidation data confirm nahi hua").

## Rules
- Numbers only from the script's live sources (Binance public data, gold-api.com, and the twice-checked Gemini search). Never type numbers by hand.
- Education/information only: no buy/sell calls, no targets, no profit promises.
- Weekend: the script says gold/stock markets are closed; still post (crypto runs 24/7).
