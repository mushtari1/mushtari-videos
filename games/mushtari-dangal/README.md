# Mushtari Dangal

3D wrestling fighting game (browser + Android). One original player wrestler fights five original opponents
(Tez Toofan, Kaala Cobra, Bijli Khan, Pahaar, Laal Sher) in a ring with ropes, spotlights and a crowd.

- Controls: round joystick (walk, pull back = block), PUNCH, KICK, PAKAD (lift and slam), SPECIAL (when the blue meter is full).
  Keyboard: A/D walk, S block, J punch, K kick, L grab, Space special.
- Best of 3 rounds, 60 s timer, the ladder progress is kept in localStorage `mushtariDangalLevel`.
- Music and sound are made in the page (Web Audio), nothing copied.
- `Mushtari-Dangal.apk`: package com.mushtari.dangal, signed with the Mushtari apps key (same as Mushtari Fight / Ali Quiz).
  Build: `android/build_apk.sh` (needs KEYSTORE and KSP; the key is NOT in git). Raise versionCode for every update.
- three.js r128 (MIT) is loaded from cdnjs on the web; the app has its own copy so it runs offline.
