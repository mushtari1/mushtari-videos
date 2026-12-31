# Mushtari Games

"13 khel, ek app" (13 games, one app): a pack of original casual mini-games for mushtaritrader.com and the Mushtari Android app. It is made for Pakistani families, kids included. The text is in simple Roman Urdu with some English.

Open `index.html` in any modern phone or desktop browser. The core (menu, HUD, panels, sound, music, particles) is in `index.html`. Each game is its own file in `js/`.

Only Gola Daud and Mushtari Bhaag use three.js r128, loaded from cdnjs when you open that game. Bhaag also uses the three.js r128 GLTFLoader (`js/vendor/GLTFLoader.js`, MIT licence, (c) 2010-2021 three.js authors), bundled locally. Everything else is Canvas 2D. All the art, cards, pictures, music and sound effects are drawn or generated in code, so the pack has no image or audio files.

## The games

| # | Game | File | What you do |
|---|---|---|---|
| 1 | **Mushtari Pinball** | `js/pinball.js` | Neon flipper table with real 2D physics. Three big banded **Jupiter planets** are the bumpers (the middle one says MUSHTARI), with two small moons orbiting it. Every planet hit wobbles and flashes, plays a deep "boing" with a slightly different pitch, throws star sparkles and gives +250 ("MUSHTARI +250"). Hit all three to light **MUSHTARI x2** for 20 seconds; a moon gives +500. Also: plunger, slingshots, orbit lane, 3 rollover lanes (multiplier up to x5), 3 drop targets for the JACKPOT, ball save and 3 balls. The left and right halves of the screen are the flippers. Since 1.6 the flippers and plunger are chrome with red rubber edges, and amber and cyan insert lights chase down towards the flippers. |
| 2 | **Jodo Puzzle** | `js/puzzle.js` | Sliding-tile puzzle at 3x3, 4x4 or 5x5. Pictures drawn in code: Karachi Shaam (skyline at sunset), Masjid Raat (a mosque silhouette at night, no people), Truck Art and Jawahar (gemstones). Tap or swipe tiles. Has a move counter, a timer, a peek at the full picture and a numbers toggle. |
| 3 | **Mushtari Solitaire** | `js/solitaire.js` | Classic Klondike patience with the full 52-card deck. Draw 1 or Draw 3. Drag and drop, or tap a card to send it to the best place (double tap: to a foundation). Undo, hint, AUTO finish, score and timer, optional Vegas-style points (points only, no money). 3 tables (green felt, blue velvet, truck-art wood) and 3 card backs (gem pattern, Mushtari Jupiter, truck art). The classic bouncing-cards win. Replaces Makdi Patta (Spider), which was removed in 1.1; its old best score in localStorage is simply unused. |
| 4 | **Gola Daud** | `js/roller.js` | 3D ball rolling on an endless sky track: gaps, holes, moving blocks, narrow and zig-zag parts, jump arrows and gems. The speed rises and the sky changes every 400 m. Steer by dragging (or tilt), and tap or swipe up to jump. Since 1.5 the track is polished marble with real sky reflections and soft real-time shadows (HD). It has four stone zones (Sang-e-Marmar, Registan, Shaam, Zamurrad) in muted natural colours, and the moving blocks are wooden crates with iron frames. The ball also lands correctly on slow phones, where a long frame used to make it fall through. |
| 5 | **Do Hisse** | `js/splitter.js` | Coloured balls fall towards colour gates. Hold to split a ball into its two colours, then release so each half drops into its matching gate. Twists: a "MAT TODO" solid ball must not be split, and an "ULTA" ball must be tapped first to swap its sides. Levels speed up and add gates. |
| 6 | **Phal Kaato** | `js/fruit.js` | Fruit is tossed up: mango, watermelon, orange, banana, pomegranate, apple and a rare golden mango. Swipe to slice them into halves with juice splashes. A missed fruit or a sliced "kharab tamatar" (rotten tomato) costs a life. Combos for several fruits in one swipe. No knife is shown, only the swipe trail. |
| 7 | **Ammi ka Kitchen** | `js/kitchen.js` | Time-management cooking with **26 desi dishes** that unlock day by day (list below). One control rule: tap a thing to pick it up, then tap a glowing place to put it down (dragging works too, and taps in the gaps go to the nearest box). Stations: patila, tawa, karahi, degchi, tandoor, takhta (chopping/rolling board) and lassi jug, each drawn in code with gas flames, oil bubbles, steam and smoke. Tap a busy station to chop or roll, and tap when "HILAO!", "PALTO!" or "GHUMAO!" appears; tap a dish on the counter for "SAJAO" garnish steps. Food burns if left too long. Customers have patience bars, give tips, sometimes order two dishes (combo bonus), and quick serving builds a "JALDI JALDI" streak. Coins earned in play buy upgrades in Ammi ki Dukaan: faster stove, second takhta, second karahi, auto chai, more patience, low flame (burns later), longer counter. The women customers wear a hijab or dupatta that covers their hair. Since 1.5 hot dishes waiting on the counter give off curling steam; lassi, sharbat, chaat and gol gappay do not. |
| 8 | **Mushtari Ludo** | `js/ludo.js` | Classic Ludo on a felt table: wooden board with grain, a truck-art border and big outlined safe stars. A real 3D dice that tumbles and lands on the rolled face, with clacks. Tokens hop square by square with a squash and a wood knock; movable tokens glow, get a bouncing arrow, and show where they would land (tap the token or that spot). With only one real move the token moves by itself. Captures fly the token home with a "dhishoom" sound; reaching home sets off fireworks. A turn banner, and a thinking ring for the computer. Rules: a 6 is needed to leave home and gives another turn, three 6s lose the turn, a capture or reaching home gives another turn, exact roll to finish. You vs 1 to 3 computer players, or pass-and-play for 2 to 4 people. Since 1.5 the board is lacquered sheesham-style wood: the grain is generated per pixel and shows through the colours. It has a brass inlay line, a varnish sheen, a soft drop shadow on the felt and muted lacquer colours. The gotis are glossy pawn pieces. |
| 9 | **Mushtari Blocks** | `js/blocks.js` | 8x8 board on a deep-blue starry background with soft cells, and glossy bevelled gem blocks in 6 colours. A crown shows the best score. Pieces lift smoothly with a shadow and snap to the nearest free spot; rows and columns that would clear glow while you drag. Clears pop into sparkles with screen shake on big clears, and combo texts SHABAASH!, KAMAAL!, ZABARDAST! and MUSHTARI COMBO! with a rising-pitch sound. Some blocks carry a star gem (+50 when cleared). A "Jagah kam hai" warning near the end. Fair mix: every new set has pieces that fit, early sets are small, and two giant pieces never come together. Since 1.5 the blocks are cut jewels (ruby, emerald, sapphire, topaz, amethyst, aquamarine) with a glowing table facet, facet lines and reflection streaks. |
| 10 | **Mushtari Rung** | `js/rung.js` | Court Piece (Rung) for 4 players: you and your partner (Saathi) vs 2 computer players. 5 cards are dealt, and the player to the dealer's right picks the trump (rung). Then everyone gets 13. Follow suit; the highest trump wins, otherwise the highest card of the suit led. **Seedha**: the first team to 7 tricks wins the hand (1 point), all 13 is a COURT (3 points). **Sar** (optional): tricks pile up until one player wins two in a row. The match is to 3, 5 or 7 points. The computer plays without signals: it plays winners, ducks low and trumps when void. |
| 11 | **Mushtari Moti** | `js/moti.js` | Marble-chain shooter. A chain of glossy gem marbles (Yaqoot, Zamurrad, Neelam, Pukhraj, Jamuni, Feroza) rolls along a track towards the swirling "Kaala Ghar". The Jupiter cannon turns to your finger: drag to aim (dotted guide), let go to fire; tap Jupiter to swap with the next marble. 3 or more of one colour pop; if the colours either side of the gap match, the front part pulls back and pops again for chain combos (SHABAASH, ZABARDAST, MUSHTARI COMBO). Power marbles: BIJLI (lightning shot through a line), BAM (blast), ULTA (chain rolls back), DHEEMA (slow), RANG (any-colour shot). 35 levels in 5 places (Clifton, Thar, Hunza, Mangrove, Raat ka Shehar), 5 track shapes, 3 stars per level (by how close the chain got to the Kaala Ghar), level map with locks. No scarab or Egyptian theme. Since 1.5 each marble is a brilliant-cut gem seen from above: 8 star facets and 16 girdle facets, each shaded by its angle to the light. |
| 12 | **Mushtari Lafz** | `js/lafz.js` | Word search. 8 Roman Urdu packs (Phal, Janwar, Khana, Rang, Shehar, Ghar, Aasman, Khel) and 8 English packs (Fruits, Animals, Space, Sea, School, Kitchen, Colours, Weather), 10 puzzles each, grids from 8x8 up to 12x12. Early puzzles hide words only across and down; later ones add diagonals and backwards. Drag from the first to the last letter. Coins: +5 per word, +20 per puzzle; a hint (25 coins) makes a word's first letter glow. "Aaj ka puzzle": a new 10x10 puzzle every day (same for everyone), +50 coins, with a day streak. Puzzles are generated from a fixed seed, so a level is always the same. |
| 13 | **Mushtari Bhaag** | `js/daud.js` | 3D endless runner on 3 lanes. Swipe left/right to change lane, up (or tap) to jump, down to slide. Jump the fruit thela, slide under the "JHUK KE!" banner, change lane for the truck-art trucks. Coins (with an arc over carts), power-ups Chumbak (magnet), Udan Joote (high jump), Dhaal (shield) and Coins x2. A new place every 800 m: Purana Bazaar, Sahil, Khet, Pahaar, Raat ka Shehar (sky, fog, backdrop and roadside props change). Runners: Bilal, or Zara in a hijab. A friendly Chacha with a broom chases you; bump into something twice and he catches you ("Phir bhaago!"). Since 1.4 the runners and Chacha are realistic skinned 3D models (about 7 heads tall, sculpted faces, hands with fingers, cloth folds; Bilal in a light-grey shalwar kameez with a waistcoat, Zara in a teal abaya with a matching hijab that covers all her hair, ears and neck, Chacha in a kurta, waistcoat and topi). They were made for this app by a Blender script (`tools/bhaag_chars.py`) with Run, Jump, Slide, Fall, Idle and Wave animations, quantized with gltf-transform, and stored as base64 GLB in `js/bhaag_models.js` (loaded only when Bhaag opens). Also new in 1.4: realistic asphalt with cracks and repair patches, weathered plaster and brick shop fronts, faded signboards and awnings, and softer lights. Since 1.5 the camera never goes inside a truck: it lifts above any truck next to it (for example during a lane change), a truck hit while the Dhaal shield is on bursts away instead of being run through, and Chacha is only shown once he is in front of the camera. If the models fail to load, the 1.3 runners are used: jointed procedural people built in code (tapered limbs with knees, elbows and ankles, hands, faces with eyes and brows, a kameez that sways, shoes) with a run cycle plus jump, slide and fall poses. Zara's hijab covers all her hair, ears and neck and drapes over her shoulders. Bazaar shop fronts are canvas textures with our own made-up shop names, windows and awnings, and there are glowing string lights. Also new in 1.3: soft shadows, a gradient sky dome, shiny coins, sparkles and foot dust, and a Graphics HIGH/LOW button on the select screen. If a phone runs slower than about 26 fps on HIGH, the game switches to LOW for that session. Static meshes are merged to keep draw calls low on phones. |

`js/cards.js` holds the shared card faces and backs (our own design), used by Mushtari Solitaire and Mushtari Rung. Every card game uses all 4 suits. The default is the easy 4-colour deck: ♠ Hukum black, ♥ Paan red, ♦ Eent blue, ♣ Chiryi green. Solitaire settings can switch to classic 2 colours (♠ ♣ black #111, ♥ ♦ red #d81b2c); the setting (`mg_cards_4c`) is shared with Rung. The corner index is a big rank (about 40% of the card width) with the suit directly under it, plus a small suit beside the rank, so a card overlapped in a Solitaire column still shows rank and suit. No game has betting, chips or money.

### Ammi ka Kitchen: the 26 dishes

| Day | New dishes |
|---|---|
| 1 | Chai, Anda Fry, Paratha |
| 2 | Omelette, Doodh Patti |
| 3 | Samosa, Pakora (combo orders start) |
| 4 | Halwa Puri, Lassi |
| 5 | Roti, Seekh Kabab |
| 6 | Biryani, Gulab Sharbat (a rose sharbat; no brand name) |
| 7 | Bun Kabab, Roll Paratha |
| 8 | Chicken Tikka, Naan |
| 9 | Chicken Karahi, Kheer |
| 10 | Nihari, Chaat |
| 11 | Haleem, Gulab Jamun |
| 12 | Daal Chawal, Gol Gappay |
| 13 | Jalebi |

Each dish has 1 to 3 steps (for example Biryani: kaato on the takhta, degchi with two HILAO, then SAJAO). Each day's menu has 3 to 6 dishes and always includes the newest ones.

## Shared features

- Home menu with big colourful cards and animated previews drawn in code.
- Best score per game, saved on the device (localStorage, keys `mg_*`).
- Back button, pause, sound and music toggles, a master volume slider (menu and pause panel), and a how-to card the first time each game is opened.
- Sound on phones: the AudioContext is unlocked on the first touch of any kind (pointer, touch, mouse or key). Low notes get extra harmonics so small phone speakers can play them, and a limiter keeps the mix loud without clipping. In the app the phone's volume buttons control the media volume.
- Original music generated live with WebAudio, with a different style for each game, plus sound effects.
- Particles, screen shake, vibration (in the app) and floating score text.
- Targets 60 fps. Canvas resolution is capped at 2x the device pixel ratio.
- Since 1.5:
  - A splash screen with the app icon and a loading bar.
  - A short fade between the menu and a game.
  - Buttons shrink a little when pressed and give a 10 ms vibration.
  - The game-over card shows 0 to 3 animated stars with a chime each, and the score counts up. A win or a new record also throws confetti.
  - An **HD / LITE** button on the menu sets the graphics for every game. LITE caps the canvas at 1.25x, halves the particles, and turns off real-time shadows in Gola Daud. It also sets Mushtari Bhaag to LOW.
- No ads, no purchases, no logins, no brands or real people.

## Website / app

- The `#dl` "Download APK" button links to `Mushtari-Games.apk` in this folder. It is hidden inside the app, which adds `MushtariApp` to its user agent.
- `android/` is a small WebView wrapper (package `com.mushtari.games`, label "Mushtari Games", sensorPortrait).
  - Build: run `android/build_apk.sh` with `KEYSTORE=` and `KSP=` set (the key is not in git). It writes `Mushtari-Games.apk` next to `index.html`.
  - The script copies `index.html` and `js/`. It also points three.js at the bundled `three.min.js`, so the app works fully offline.
  - Updates: raise `versionCode` in `AndroidManifest.xml` for every update (1.1 is versionCode 4, 1.2 is versionCode 5, 1.3 is versionCode 6, 1.4 is versionCode 7, 1.5 is versionCode 8).
  - **In-app update button.** The app adds `MGVC/<versionCode>` to its user agent. On the menu (at most every 6 hours) the page fetches `https://mushtaritrader.com/games/all/version.json` (`{"versionCode", "versionName", "apk", "notes"}`) with a 6-second timeout. If the website's `versionCode` is higher, a gold "NAYA UPDATE AAYA HAI" banner appears; tapping it opens the APK link, which `HubClient.java` hands to the phone's browser to download, and a short panel explains how to install it. "Update check karein" in the footer checks now. Offline, nothing is shown. On the website (no `MGVC`) there is no check.
  - **Release step:** every time a new APK is shipped, bump `versionCode` and `versionName` (and `notes`) in `games/all/version.json` on the website, after the new APK is uploaded.
  - Keep every Java class top-level in its own file: d8 34.0.0 crashes on inner or anonymous classes here.
  - Test build: `android/build_apk.sh --unsigned` builds and aligns without signing, then deletes the build folder.
- Icons: `icon-512.png` and `icon-192.png` are rendered from `index.html?icon=1` (512x512). The adaptive-icon foreground (`android/res/drawable-nodpi/ic_fg.png`) is rendered with `?icon=2` (432x432).

## URL options (for testing)

- `?g=<id>` opens a game directly. The ids are `pinball`, `puzzle`, `solitaire`, `roller`, `splitter`, `fruit`, `kitchen`, `ludo`, `blocks`, `rung`, `moti`, `lafz` and `bhaag`.
- `?test=1` skips the how-to cards.
- `window.__mg` exposes the game list and the UI state for automated tests.

## Credits

- three.js r128, MIT licence (https://threejs.org).
- Everything else is original and procedural: the game designs, pictures, card faces, board, characters, music and sound effects. There are no third-party assets, brand names or copied level designs.
