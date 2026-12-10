# Daily Mushtari Trader ICT Part (runs 8 PM PKT)

Notify/reply in **Roman Urdu**.

## 0. Setup
```
apt-get update -q && apt-get install -y -q fonts-noto-core
pip install --break-system-packages -q edge-tts
```
Attach repo `mushtari1/mushtari-videos` (push) with add_repo; clone to /home/claude/mushtari-videos.

## 1. Pick the part
`auto/trader_plan.json` → first part with status `scripted` (script already at `auto/trader/<id>-*.json`) or `todo`.

## 2. Write script (if todo)
Create `auto/trader/<id>-<slug>.json` in the same format as `auto/trader/001-market-structure.json`:
- title card + 10-11 scenes + outro; total 65-88 s (must be MORE than 60 s, and ≤ 88 s for Facebook Reels).
- `say` = Urdu script narration with trading terms in English/Latin; `sub` = Roman Urdu subtitle (≤ 25 words).
- `chart` presets: uptrend, downtrend, bos, choch, order_block, bearish_ob, fvg, liquidity, sellside, premium_discount, killzone, entry, mitigation, displacement, text, list (with `items`). Use the part's suggested charts; `label` = short ALL-CAPS headline.
- Accurate standard ICT definitions; no profit promises, no signals; include one homework line; outro teases next part (big1 "NEXT: PART N", big2 = next title).
- handle `@mushtaritrader`, subtitle "ICT Smart Money Concepts".

## 3. Render
`cd auto && python3 trader_engine.py trader/<file>.json ../trading/<id>-<slug>.mp4` → check length ≥ 60 s; look at a few frames (`--stills`).

## 4. Publish + post
Commit + push (`git -c push.negotiate=true push origin HEAD:main`).
URL `https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/trading/<file>.mp4`
Windsor.ai Instagram: connector `instagram`, action `create_video_post`, account `17841437644369584`, share_to_feed true.
Windsor.ai YouTube (Mushtari Trader channel ONLY): connector `youtube`, action `upload_video`, account `178215`, privacy public, category 27, made_for_kids false, title "ICT Part N: <Title> (Urdu) | Mushtari Trader #shorts", description = caption text + "Website: mushtaritrader.com". If Windsor returns a daily upload limit error, skip YouTube and report it. Never post to YouTube 172109 or 178188/178209.
Windsor.ai Facebook Page "Mushtari Trading Academy": connector `facebook_organic`, account `1442612532274194`, action `create_reel` (video_url + description = same caption). Video must be ≤ 90 s for Reels; if longer, use `create_video_post` instead.
Caption (Roman Urdu): "ICT Part N: <Title>" + 3-5 key points + "Kal Part N+1: ..." + "⚠️ Educational purpose only. Not financial advice." + hashtags (#ICT #SmartMoneyConcepts #SMC #ForexUrdu #TradingUrdu #PriceAction #Forex #TradingEducation #MushtariTrader + topic tag).

## 5. Comments
Reply briefly in Roman Urdu to genuine comments from last 48 h on this account (thank, answer simple concept questions). Never give buy/sell signals or financial advice; hide obvious spam/scam comments (hide_comment).

## 6. Finish
Mark the part `posted` in trader_plan.json (date + ig media id), commit, push. Send the user a short Roman Urdu summary.
After part 020 is posted: tell the user the course is complete and ask what to do next (do not post anything new).
