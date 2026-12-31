# MUSHTARI FIGHT (مشتری فائٹ)

3D cartoon wrestling game (browser + its own Android app, version 2.0). The folder is still `mushtari-dangal` and the
Android package is still `com.mushtari.dangal`, so phones that have the old "Mushtari Dangal" install this as an update.
The app label is now "Mushtari Fight". This is a separate app and is not part of the Mushtari Games hub.

## The game

- 8 original wrestlers, each with a look, stats, a throw, a taunt and a special move:
  SHER KHAN (SHER KI DHAAD lariat), PAHALWAN PASHA (PASHA PATKA spin slam), BIJLI BHAI (BIJLI KADAK flying kick),
  TOOFAN TARIQ (TOOFANI PATAKH double spin slam), DARA DHAMAKA (DHAMAKA DROP ground pound, fills SPECIAL faster),
  CHATTAN CHAUDHRY (CHATTAN CHAKNACHOOR press slam), BABAR BAAZ (BAAZ UDAAN flying body press),
  RAJA RUSTAM (SHAHI CHAKKAR spinning lariat). There is also an original referee who walks around and kneels to count.
- Tournament: pick a wrestler and beat the other 7 in order (the AI gets harder each fight) to win the MUSHTARI FIGHT
  champion belt, which is our own design drawn in code. Titles are counted per wrestler. Each match is best of 3 rounds of 60 s.
- Combat:
  - PUNCH chains jab, cross and uppercut. KICK has more reach, and punch then kick gives a roundhouse knockdown.
  - BLOCK stops most damage. Blocking just before a hit lands is a COUNTER: the attacker staggers and you gain meter.
  - PAKAD throws with a body slam or suplex, and it also works on a blocking opponent. PAKAD next to a fallen wrestler
    is a PIN, and the referee counts 1-2-3. When you are pinned, tap any button fast to kick out.
  - SPECIAL works when the bottom meter is full. It plays a cinematic camera, a name card and slow motion, then pyro
    and confetti.
  - A round is won by 3-count pin, by knockout (dizzy stars) or on the timer.
  - Hit-stop, sparks, impact rings, mat shockwaves, rope wobble and bounce, camera shake and a combo counter ("3x HITS").
- HUD: health bars with a portrait of each wrestler (rendered from the 3D model), a delayed damage bar, a 3-part SPECIAL
  meter at the bottom, a timer, round stars and a pause button.
- Arena: a ring with padded turnbuckles, steps, ropes that wobble, an apron and a mat with our logo. Around it is a
  stadium bowl with about 4000 instanced cheering fans (signs, phones, foam fingers), LED ribbon boards, a big LED
  screen (logo, VS, count, special name), a light truss, moving beams and haze.
- Family friendly: cartoon slapstick, no blood, no weapons, no real wrestlers, names, logos or event names.
  All wrestlers are male.

## Controls

- Phone: left joystick to walk (pull back = block, push up = taunt), with PUNCH, KICK, PAKAD/PIN, BLOCK and SPECIAL
  buttons. "Kaise khelein?" on the menu explains everything in Roman Urdu.
- Keyboard: A/D walk, S block, J punch, K kick, L pakad/pin, Space special, W taunt, P or Esc pause.

## Graphics

- **Graphics: HIGH / LOW** button on the menu and in pause. It is saved in localStorage and can also be set with
  `?gfx=low|high`. Phones start on LOW. If HIGH drops below about 26 fps during a fight, the game switches to LOW by itself.
  - HIGH: HDR render with bloom, ACES tone mapping, arena colour grade, vignette and grain, 2048 soft shadows, and moving spot lights.
  - LOW: direct render with MSAA, ACES, no shadow map (soft blob shadows stay), and a lower pixel ratio.
- Measured in headless Chrome with software WebGL (SwiftShader, so real phones are much faster):
  - LOW at 915x412: about 105 to 125 draw calls and 42k to 54k triangles.
  - HIGH: about 170 to 210 draw calls including shadow and bloom passes, and 135k to 180k triangles.

## Update notice (inside the app only)

The Android app adds ` MGVC/<versionCode>` to the WebView user agent. Only then, on the menu, the page fetches
`https://mushtaritrader.com/games/wrestle/version.json` (no-store, 6 s timeout, at most once every 6 hours, last answer cached).
If its `versionCode` is higher than the app's own, a gold banner "NAYA UPDATE AAYA HAI: v<versionName> · Dabayein" appears.
Tapping it opens the `apk` URL in the phone browser, through `LinkClient.java`, which sends http(s) and .apk links to the browser.
Offline, nothing is shown. Example `version.json`:

```json
{ "versionCode": 7, "versionName": "2.0", "apk": "https://mushtaritrader.com/games/wrestle/Mushtari-Dangal.apk" }
```

## Files

- `index.html`: the whole game (three.js r128 + own code, no images).
- `vendor/three.min.js`: three.js r128, MIT. It is loaded first, with a cdnjs fallback.
- `vendor/FastNoiseLite.js`: FastNoiseLite 1.1.1, MIT, by Jordan Peck. It is used for mat, skin and haze detail noise.
- `icon-512.png`: app icon (gold fist emblem with ring ropes on red, original).
- `android/`: AndroidManifest (versionCode 7, versionName 2.0, INTERNET permission), `MainActivity.java`, `LinkClient.java`,
  icons (mipmaps 48-192 + adaptive `drawable-nodpi/ic_fg.png` 432) and `build_apk.sh`.
  The build needs KEYSTORE and KSP, and the key is NOT in git. It outputs `Mushtari-Dangal.apk`.
  Raise versionCode for every update.
- localStorage keys (prefix `mFight_`): `char`, `level`, `titles`, `gfx`, `mute`, `music`, `updT`, `updJ`.
- Test hooks: `?noauto` stops the automatic LOW switch, `?level=N` starts the tournament at fight N, and `window.__mf`
  is the test helper.

## Credits

- three.js r128, MIT licence.
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (licence header kept in the file).
- Wrestlers, referee, arena, crowd, belt, logo, icon, shaders, music and sounds are original and made in code
  (Web Audio, nothing copied).
