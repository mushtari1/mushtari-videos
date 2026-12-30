# Mushtari Fight (Mushtari Games)

Original 3D jet game: fly a fighter jet through a winding mountain canyon, shoot down red enemy jets (they fire back),
pass through gold rings, avoid cliffs and water. Round joystick bottom-left, FIRE and BOOST buttons, original music made
in the page with Web Audio (no songs or files of anyone else).

- `index.html` = the game (three.js r128 from cdnjs). Claude artifact "Mushtari Fight".
- Graphics (v1.2): HDR rendering with soft bloom, filmic ACES tone mapping and a warm desert grade; dusty atmospheric haze;
  sky with sun disc, halo and high cloud layer; canyon rock with layered strata, triplanar rock grain, cracks, bump detail and damp
  dark rock at the waterline; river with planar reflections of the canyon (HIGH), flowing ripples, Fresnel, sun glitter and the
  jet's shadow; smooth jet fuselage with panel lines, clear-coat paint and a reflective canopy; soft sun shadow; HDR afterburner
  with shock diamonds and heat haze; explosions made of fireball, smoke and spark particles with a light flash, a short screen
  flash and camera shake; shot-down jets fall burning with a smoke trail; damaged jets (enemy or yours) trail smoke. Aircraft and
  drones only, no people, no gore.
- **Graphics: HIGH / LOW** button on the start and game-over screens (saved). LOW = 0.75 render scale, no reflections, simpler rock
  shading, fewer particles, smaller shadow map, for mid-range phones. First choice comes from screen size and CPU cores; below about
  22 fps on HIGH it switches to LOW by itself. `?gfx=low|high`.
- `vendor/FastNoiseLite.js` = FastNoiseLite 1.1.1 by Jordan Peck (MIT, https://github.com/Auburn/FastNoiseLite), used to make the
  detail-noise texture (rock, water, clouds, smoke). The APK build copies it into the app (offline). Without it the game uses its
  own value noise.
- `Mushtari-Fight.apk` = Android app (full-screen WebView, works offline with its own `android/three.min.js`, MIT licence).
  Package `com.mushtari.fight`, v1.0 (versionCode 1), signed with the same key as Ali ka Quiz.
  Download link: https://github.com/mushtari1/mushtari-videos/raw/main/games/mushtari-fight/Mushtari-Fight.apk
- `android/` = app source + `build_apk.sh`. The signing key is NOT in git (this repo is public). Every update must be signed
  with the same key and raise versionCode, else phones refuse it as an update.

## Credits

- three.js r128, MIT licence.
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (vendor/FastNoiseLite.js, licence header kept).
- Everything else (jets, canyon, shaders, music, sounds) is original and made in code.
