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
- Graphics (v2.4): HDR rendering with bloom on the lamps, phone lights and camera flashes; filmic ACES tone mapping and an arena grade
  (cool shadows, warm lamp highlights, vignette, fine grain); dusty haze moving in the spotlight cones; the crowd sits darker in the
  spill light like a real TV arena; canvas mat with fabric detail, scuffs, slight bump and darker contact areas under the ropes and in
  the corners; soft contact shadows under the wrestlers and referee; matte skin (no sweat sheen) with soft pores and a soft rim light;
  smoother, more muscular body shapes (V-shaped torso, fuller arms and thighs) for the same original wrestlers; smooth camera shake
  with a little roll on hits and slams. Non-graphic: no blood.
- **Graphics: HIGH / LOW** button on the start and result screens (saved in `mushtariDangalGfx`, `?gfx=low|high`). LOW = 0.8 render
  scale, no MSAA, 3 bloom levels, 1024 shadows, fewer crowd rows. Phones start on LOW like before; below about 22 fps on HIGH it
  switches to LOW by itself.
- `vendor/FastNoiseLite.js` = FastNoiseLite 1.1.1 by Jordan Peck (MIT, https://github.com/Auburn/FastNoiseLite), used for the detail
  noise (mat, skin pores, beam haze). The APK build copies it in (offline); without it the game uses its own value noise.

## Credits

- three.js r128, MIT licence.
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (vendor/FastNoiseLite.js, licence header kept).
- Wrestlers, arena, crowd, shaders, music and sounds are original and made in code.
