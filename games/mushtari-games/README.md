# Mushtari Games

"10 khel, ek app" (10 games, one app): a pack of original casual mini-games for mushtaritrader.com and the Mushtari Android app. It is made for Pakistani families, kids included. The text is in simple Roman Urdu with some English.

Open `index.html` in any modern phone or desktop browser. The core (menu, HUD, panels, sound, music, particles) is in `index.html`. Each game is its own file in `js/`.

Only Gola Daud uses three.js r128, loaded from cdnjs when you open that game. Everything else is Canvas 2D. All the art, cards, pictures, music and sound effects are drawn or generated in code, so the pack has no image or audio files.

## The games

| # | Game | File | What you do |
|---|---|---|---|
| 1 | **Mushtari Pinball** | `js/pinball.js` | Neon flipper table with real 2D physics. It has a plunger (hold, then release), 3 pop bumpers, slingshots, an orbit lane, 3 top rollover lanes (light all three for the next multiplier, up to x5), 3 drop targets for the JACKPOT, ball save and 3 balls. The left and right halves of the screen are the left and right flippers (BAYAN / DAYAN). |
| 2 | **Jodo Puzzle** | `js/puzzle.js` | Sliding-tile puzzle at 3x3, 4x4 or 5x5. Pictures drawn in code: Karachi Shaam (skyline at sunset), Masjid Raat (a mosque silhouette at night, no people), Truck Art and Jawahar (gemstones). Tap or swipe tiles. Has a move counter, a timer, a peek at the full picture and a numbers toggle. |
| 3 | **Makdi Patta** | `js/spider.js` | Spider patience with 1, 2 or 4 suits and 10 columns. Deal from the stock (5 deals) and complete K to A runs of one suit. Drag and drop, or tap a card to auto-move it. Has undo and hints. |
| 4 | **Gola Daud** | `js/roller.js` | 3D ball rolling on an endless sky track: gaps, holes, moving blocks, narrow and zig-zag parts, jump arrows and gems. The speed rises and the sky changes every 400 m. Steer by dragging (or tilt), and tap or swipe up to jump. |
| 5 | **Do Hisse** | `js/splitter.js` | Coloured balls fall towards colour gates. Hold to split a ball into its two colours, then release so each half drops into its matching gate. Twists: a "MAT TODO" solid ball must not be split, and an "ULTA" ball must be tapped first to swap its sides. Levels speed up and add gates. |
| 6 | **Phal Kaato** | `js/fruit.js` | Fruit is tossed up: mango, watermelon, orange, banana, pomegranate, apple and a rare golden mango. Swipe to slice them into halves with juice splashes. A missed fruit or a sliced "kharab tamatar" (rotten tomato) costs a life. Combos for several fruits in one swipe. No knife is shown, only the swipe trail. |
| 7 | **Ammi ka Kitchen** | `js/kitchen.js` | Time-management cooking: anda fry, chai, paratha, pakora, samosa and biryani, with dishes unlocking by day. Chop (tap), fry, stir ("HILAO!"), plate and serve the cartoon customers before their patience runs out. Food burns if left too long. Coins per order and a daily coin target. The women customers wear a hijab or dupatta that covers their hair. |
| 8 | **Mushtari Ludo** | `js/ludo.js` | Classic Ludo on our own board with a truck-art border. 4 colours, glossy tokens and a 3D dice. A 6 is needed to leave home and gives an extra turn; three 6s lose the turn. Capture by landing on a token, safe star squares, home column. Modes: you vs 1 to 3 computer players, or pass-and-play for 2 to 4 friends on one phone. |
| 9 | **Mushtari Blocks** | `js/blocks.js` | 8x8 board with 3 random block pieces at a time. Drag a piece (it is lifted above your finger, with a ghost preview that snaps to the grid). Full rows or columns clear with a burst. Combo bonus for several lines at once, streak bonus for clearing on consecutive moves, and +300 for an empty board. The game ends when no piece fits. Glossy gem colours: ruby, emerald, sapphire, topaz, amethyst and aquamarine. |
| 10 | **Mushtari Rung** | `js/rung.js` | Court Piece (Rung) for 4 players: you and your partner (Saathi) vs 2 computer players. 5 cards are dealt, and the player to the dealer's right picks the trump (rung). Then everyone gets 13. Follow suit; the highest trump wins, otherwise the highest card of the suit led. **Seedha**: the first team to 7 tricks wins the hand (1 point), all 13 is a COURT (3 points). **Sar** (optional): tricks pile up until one player wins two in a row. The match is to 3, 5 or 7 points. The computer plays without signals: it plays winners, ducks low and trumps when void. |

`js/cards.js` holds the shared card faces and backs (our own design), used by Makdi Patta and Mushtari Rung. No game has betting, chips or money.

## Shared features

- Home menu with big colourful cards and animated previews drawn in code.
- Best score per game, saved on the device (localStorage, keys `mg_*`).
- Back button, pause, sound and music toggles, and a how-to card the first time each game is opened.
- Original music generated live with WebAudio, with a different style for each game, plus sound effects.
- Particles, screen shake, vibration (in the app) and floating score text.
- Targets 60 fps. Canvas resolution is capped at 2x the device pixel ratio.
- No ads, no purchases, no logins, no brands or real people.

## Website / app

- The `#dl` "Download APK" button links to `Mushtari-Games.apk` in this folder. It is hidden inside the app, which adds `MushtariApp` to its user agent.
- `android/` is a small WebView wrapper (package `com.mushtari.games`, label "Mushtari Games", sensorPortrait).
  - Build: run `android/build_apk.sh` with `KEYSTORE=` and `KSP=` set (the key is not in git). It writes `Mushtari-Games.apk` next to `index.html`.
  - The script copies `index.html` and `js/`. It also points three.js at the bundled `three.min.js`, so the app works fully offline.
  - Updates: raise `versionCode` in `AndroidManifest.xml` for every update.
  - Test build: `android/build_apk.sh --unsigned` builds and aligns without signing, then deletes the build folder.
- Icons: `icon-512.png` and `icon-192.png` are rendered from `index.html?icon=1` (512x512). The adaptive-icon foreground (`android/res/drawable-nodpi/ic_fg.png`) is rendered with `?icon=2` (432x432).

## URL options (for testing)

- `?g=<id>` opens a game directly. The ids are `pinball`, `puzzle`, `spider`, `roller`, `splitter`, `fruit`, `kitchen`, `ludo`, `blocks` and `rung`.
- `?test=1` skips the how-to cards.
- `window.__mg` exposes the game list and the UI state for automated tests.

## Credits

- three.js r128, MIT licence (https://threejs.org).
- Everything else is original and procedural: the game designs, pictures, card faces, board, characters, music and sound effects. There are no third-party assets, brand names or copied level designs.
