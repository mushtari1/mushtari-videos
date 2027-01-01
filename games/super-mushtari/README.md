# SUPER MUSHTARI (سپر مشتری)

An original 2D run-and-jump game for kids (browser + its own Android app, version 1.0). Mushtari, a cheerful kid in a teal
kurta and a purple embroidered topi, runs across six places in Pakistan, collects glowing sitare and reaches the
decorated **Mushtari Darwaza** at the end of each level. Everything (characters, tiles, backgrounds, music, sounds) is our
own design, drawn and generated in code. Family friendly: no weapons, no blood, no death animation.

Not on the website yet: the user tests it first.

## Files

- `index.html`: the whole game (plain canvas 2D, no libraries, about 70 KB). Open it in any modern browser; it also runs from `file://`.
- `Super-Mushtari.apk`: the signed Android app (package `com.mushtari.supermushtari`, versionCode 1, versionName 1.0, landscape).
- `android/`: app sources and `build_apk.sh` (aapt2, javac, d8, zipalign, apksigner; no Gradle).
- `icon-192.png`, `icon-512.png`: app icons (Mushtari's face on an 8-point sitara), drawn by the game's own code (`SM.icon`).
- `promo/test-screens.jpg`: one screenshot per level at phone landscape 915x412.

## Levels

| # | Name | Place | Special |
|---|---|---|---|
| 1 | Karachi ki Chhatein | Karachi gali and rooftops, kites in the sky | rooftop gaps, water tanks, clothes lines, goats and crows |
| 2 | Sea View ka Saahil | Sea View beach | walking camel platforms over the sea, tidal puddles, mango carts |
| 3 | Lahore ka Bazaar | Lahore bazaar with domes and minarets | shop awnings, tonga platforms, many mango carts |
| 4 | Pahari Pul | Northern mountains | wooden rope bridges, hanging wooden lifts, mountain goats |
| 5 | Registan ke Teele | Desert dunes | stepped dunes, camel caravan platforms, oasis puddles |
| 6 | Raat ki Roshni | A night town with lanterns | glowing lamp posts, lantern strings, everything mixed |

Each level has a chai dhaba checkpoint in the middle. Level 1 is open; each finished level unlocks the next.

## How it plays

- **Sitare** (8-point geometric stars): 10 points each. The score card gives 1 to 3 stars: 3 for 90% of the sitare, 2 for 60%, 1 for finishing.
- **Aam** (mango): +1 jaan (life), up to 9.
- **Power-ups** (they come back 10 s after you take them):
  - **Patang** (kite, 18 s): hold jump in the air to glide slowly.
  - **Chappal-speed** (12 s): faster run and a slightly higher jump.
  - **Chai**: a shield that takes one hit.
- **Harmless "enemies"**:
  - naughty goats walk, look ("!") and charge. Jump on them and they get dizzy and trot away (+50).
  - crows fly around and swoop down at Mushtari. Jump on them and they fly off (+50).
  - runaway mango carts roll at you. Jump over them, or bounce off their top.
- **Puddles** slow Mushtari down and splash. **Tonga, camel and lift platforms** go back and forth over gaps and stop for a moment at each end.
- **A hit**: Mushtari is pushed back and loses one of 3 hearts. The push never throws him into a pit, and there is no push while he rides a platform.
- **Dobara koshish**: after 3 lost hearts or a fall, the text "Dobara koshish!" shows. Mushtari starts again at the last chai dhaba with full hearts and one jaan less.
- **Chai dhaba**: reaching it fills the hearts again.
- **Game over**: when all jaan are gone, the "Koi baat nahi!" card offers the level again.
- **Level end**: at the Mushtari Darwaza there are confetti and "Shabaash!", then the score card (sitare, score, time and 1 to 3 stars) with Agla level / Dobara / Menu. A time bonus is added.

## Controls

- Phone (landscape): left and right buttons at the bottom left and a big jump button at the bottom right. Multi-touch works, so you
  can run and jump together. A touch anywhere on the right side also jumps. In portrait a "Phone ko ghumaiye" screen shows.
- PC keyboard: arrows or A/D to walk; Space, Up, W, Z or K to jump; P or Esc to pause; M to switch music; Enter for the next button on cards.
- The pause button (top right) opens a menu with Jari rakho, Music On/Band, Awaaz On/Band, Level dobara and Menu. The game also pauses when the app goes to the background.
- The Android back button pauses a level or closes a menu. On the title screen it closes the app.

## Saving

Progress is saved in localStorage under `superMushtari1`: unlocked levels, the best stars, sitare and score per level, and the music and sound switches.

## Sound

All sound is made live with WebAudio, with nothing downloaded:

- original chiptune-style tunes, one per level, each in its own raag-style scale (Bhairav, Bilawal, Kafi, pahadi pentatonic, a Hijaz-like scale, Yaman).
- a square/triangle lead, a triangle bass and dholak-like drums from noise and sine drops.
- sound effects: jump, sitara, mango, power-up, stomp, bounce, hit, splash, shield, checkpoint, goat bleat, crow caw, win and retry.

## Performance

- The view is 360 logical units high (12 tiles of 30). The canvas pixel ratio is capped at 2 and at about 1.3 million pixels.
- Fixed 60 Hz physics steps.
- The sky and the two parallax layers are drawn once per level into off-screen canvases.
- Tiles come from a small atlas and are drawn only for the visible columns, on whole pixels.
- Only things near the screen are updated or drawn, and the particle count is capped.

## Build the APK

```bash
cd android
KEYSTORE=/path/to/mushtari-apps.jks KSP=<password> bash build_apk.sh   # writes ../Super-Mushtari.apk
bash build_apk.sh                                                       # without a key: ../Super-Mushtari-unsigned.apk
```

The signing key is not in git. It is the same Mushtari key as the other games. Raise `versionCode` in `AndroidManifest.xml` for every update.
The app needs no permissions and works fully offline.

## Tested (headless Chromium, Playwright)

- Every level at 915x412 with no page errors.
- A keyboard-driven bot beats all 6 levels using real key presses, with no cheats.
- Touch buttons were tested with CDP touch events: walk, and walk plus jump together.
- About 60 fps in headless software rendering with the pixel ratio at 2.6 (capped to 1699x765).
