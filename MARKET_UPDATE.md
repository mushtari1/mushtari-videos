# Mushtari Trader: daily Market Update (7 PM PKT, before the New York session)

User's request 2026-12-19: "Mushtari Trader ki Insta par daily ek market update, shaam mein New York session se pehle 7 baje.
Bitcoin aur gold ki jo bhi liquidation hoti hai, news pattern mein, achha sa music laga ke, picture form mein post ho."

Reply/notify in **Roman Urdu**. Target: ONLY Mushtari Trader Instagram (Windsor instagram account `17841437644369584`).
Never the personal accounts (afrozmerchant 17841402361889169, YouTube 172109), never Neki/Wafa/Cartoons/Gems/Perfume/Lights.

## What it is
A ~25 s Reel of news-style picture cards (black/gold, no voice) with the `trader_beat` music:
cover (BTC, Gold, ETH) → Bitcoin price + 24h chart → crypto liquidations 24h (longs vs shorts, BTC share) →
Gold spot + 24h chart → today's 3 headlines + today's US events in PKT → follow / mushtaritrader.com / "financial advice nahi".
Gold has no public liquidation data, so gold shows price, range and chart only (do not invent gold liquidations).

## Steps
1. Attach repo `mushtari1/mushtari-videos` (push) with add_repo, clone to /home/claude/mushtari-videos.
   `pip install --break-system-packages -q numpy pillow` only if missing. Fonts come from `auto/assets/fonts`.
2. **One post per day:** open `auto/market_plan.json`. If today's Pakistan date (Asia/Karachi) is already there with `ig_media`, stop quietly.
   Also call Windsor `get_action_history` and check that no market update was posted to 17841437644369584 today.
3. `cd auto && python3 market_update.py` → writes `trader/market/<date>-market-update.mp4`, `<date>-cover.jpg`, `<date>.json`, `<date>-caption.txt`.
   - Exit code 2 = live prices could not be read: do NOT post anything; tell the user (Roman Urdu) and stop.
   - The liquidation card appears only when two Gemini searches agree; if it is missing, post without it.
   - Look at 3 frames (cover, Bitcoin, news) before posting: numbers readable, nothing cut off, no empty card.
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
