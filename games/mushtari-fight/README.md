# Mushtari Jet Fighter (Mushtari Games)

v2.1 (versionCode 5): clearer turns with the on-screen joystick.
- Stick right always banked and turned right (measured); the turn is now easier to see. The chase camera follows only about
  30% of the jet's bank (fully in steep or inverted flight and near the vertical, so loops and rolls still work), so the jet
  is seen banking right instead of the ground spinning.
- Steady turns keep the nose up (no sink), and a centred stick levels the wings gently (up to 30 deg/s).
- The flight-sim part has the same changes as Mushtari Flight 2.2: turns that hold height, a turn assist, a gentle release,
  a chase camera that trails the heading, AUTO cancelled by any stick input above 15%, and tilt from the gravity direction for
  every screen angle (Off by default).

v2.0 (versionCode 4): the whole app is now a 3D jet fighter game on the Mushtari Flight engine (real Pakistan terrain from
OpenStreetMap data, day / dusk / night skies). The app opens straight into the hangar. The only enemy is the
imaginary **Kaali Fauj**: unmanned drones and drone bombers. There are no people and no real country's forces.

- **3 jets** (original designs, not copies of real aircraft), each with its own look, paint and stats:
  - **Shaheen**: balanced, free.
  - **Tez Parwaz**: fastest, 6,000 sikke.
  - **Baaz-e-Toofan**: heavy, more missiles and flares, 12,000 sikke.
  Paint schemes can be chosen in the hangar. Coins come only from winning missions.
- **Mushtari Nagar**: a big imaginary city in open desert, about 75 km from any real town.
  - Downtown towers, three stepped supertalls, a TV tower, a stadium with floodlights and a mosque with four minarets.
  - A river with 4 bridges (cable-stayed, two arches, one deck), two highways and street grids.
  - At night: lit windows, street lamps, moving car lights and red aviation lights.
  - City rules: missiles and cannon only hit drones. A miss vanishes harmlessly; buildings, the mosque and people on the
    ground are never damaged. If **you** clip a building, it counts as a crash: you eject and come down by parachute.
- **17 missions.** The 5 city missions are:
  - **Skyline ka Peecha**: drones hide between the towers.
  - **Neechi Parwaz**: 14-gate low-level slalom over the highway, the river, a bridge arch and the TV tower.
  - **Shehar ka Aasman**: at night, protect the city sky from drones coming from all sides.
  - **Jhund ko Roko**: at dusk, intercept a big swarm before the city edge.
  - **Raat ki Neechi Parwaz**: the slalom again, at night.
  The older missions are unchanged: coast, desert, mountains, escort, radar strike and so on.
- **Controls (v2.0 steady controls)**:
  - The joystick sets a bank angle (up to 75°) and holds it in a steady, coordinated turn; let go and the wings level by
    themselves in about 1 s. Dead-zone 10% with an expo curve.
  - **Stunt: On** in Settings gives free 360° rolls.
  - MISSILE (lock-on), CANNON, FLARE, CAM and AB (afterburner) buttons, plus the throttle.
- Effects: an additive afterburner glow with shock diamonds, wingtip vapour in hard turns, smoke and fireballs on shot-down
  drones. Drones only, no gore.
- **Update button**: the app checks `https://mushtaritrader.com/games/fight/version.json`. If that has a higher `versionCode`,
  a "NAYA UPDATE AAYA HAI" banner shows in the hangar. Saved coins and jets are kept.
- `index.html` = the game, generated from the Mushtari Flight engine plus the fighter modules.
  `kdata/` = terrain and map data (plain .js files, offline). `music/fighter.mp3` = our own track.
- `android/` = app source + `build_apk.sh`.
  - Package `com.mushtari.fight`, label "Mushtari Jet Fighter", INTERNET permission (update check).
  - The WebView user agent carries `MushtariApp/1.0 MGVC/<versionCode>`; `LinkClient` opens outside links in the browser.
  - The signing key is NOT in git (this repo is public). Every update must be signed with the same key and raise
    versionCode, or phones refuse it as an update.

## Credits

- three.js r128, MIT licence (android/three.min.js).
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (vendor/FastNoiseLite.js, licence header kept).
- Terrain and map data (c) OpenStreetMap contributors, ODbL.
- Everything else (jets, drones, city, shaders, music, sounds) is original and made in code.
