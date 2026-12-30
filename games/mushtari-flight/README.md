# Mushtari Flight Simulator (Mushtari Games)

Original 3D flight simulator in the browser. Fly from a coastal airport: a long runway with markings (centre line,
threshold bars, touchdown zone, numbers 36/18), taxiways, apron, a glass terminal with jet bridges, a control tower with a
rotating beacon, hangars, parked planes, fuel trucks, a windsock, runway / taxiway / approach lights and PAPI glide path
lights. Around it: a city skyline (windows light up at night), the sea, hills, roads, trees and clouds.

- Two original planes, both in the Mushtari green and gold colours (no text, no logos, no real airline or maker):
  **Bada Jahaz** (twin-engine airliner, takeoff about 140 kts) and **Chhota Jahaz** (single-prop trainer, about 60 kts).
- Time of day: Din / Shaam / Raat.
- Missions: 1 Takeoff (to 1000 ft), 2 Shehar ki Sair (3 city beacons, then land), 3 Landing (from 5 km out, PAPI,
  touchdown V/S scored), 4 Free Flight Rings (10 gold rings). Stars and best scores are kept in localStorage
  (`mushtariFlightStars`, `mushtariFlightBest`, settings in `mushtariFlightSettings`).
- Flight model: lift grows with speed², stall with nose drop and STALL horn, flaps (3 steps, lower stall speed), gear
  (drag; landing with gear up = crash), brakes, nose-wheel steering, ground effect. Hard landing, wing or building hit = crash.
- Cameras: chase, cockpit (round instruments: airspeed, attitude, altimeter, V/S, heading, throttle/flaps/gear lights), tower.
- Controls: Mobile: round joystick bottom-left (pitch/roll, steers on the ground; small dead zone and a gentle curve), a big
  throttle lever on the right (v1.2: drag it from wherever the thumb lands, no jump; a short tap glides it there; MAX = 100%;
  raising it on the ground lets go of the brake), GEAR, FLAPS, BRAKE (hold), CAM buttons. Takeoff (v1.2): a coach at the
  bottom says what to do next (throttle pulses, an arrow on the stick at rotation speed); any clear pull near Vr lifts the nose
  at a steady rate, the tail can no longer strike the runway just after lift-off, and the nose-up attitude is softly limited; Tilt steering and "Pitch: Ulta" (pilot style) in the pause menu.
  Computer: W/S pitch, A/D roll, Q/E rudder, Shift/Ctrl or +/- throttle, G gear, F flaps (Shift+F or R = flaps up),
  B brake, C camera, P pause.
- Music and sounds are made in the page with Web Audio (engine, wind, gear, stall horn, tyre screech, crash,
  a calm original menu tune). Nothing copied.
- Graphics (v1.1): HDR rendering with soft bloom, filmic ACES tone mapping and a gentle colour grade per time of day; atmospheric
  perspective (distant land fades blue into the haze); a sky with sun disc, Mie halo, horizon haze and a high cloud layer; lit,
  noise-shaped cumulus clouds; terrain with world-space detail noise, slope rock, dry patches and bump detail; sea with planar
  reflections, fine ripples, Fresnel and sun glitter (no moire far away); HDR runway, approach and city lights that glow at dusk/night;
  clear-coat aircraft paint with panel lines and a reflective canopy; soft (PCF) shadows.
- City (v1.2): about 9,500 buildings on HIGH (4,200 on LOW) on avenues, streets, pavements and zebra crossings: plaster and
  brick homes with shops (invented generic signs only), concrete offices with ribbon windows, glass towers with setbacks, round
  and octagonal towers and four original landmark towers; parapets, stair rooms, water tanks, AC units, roof gardens, helipads
  and masts with red lights; parks and boulevard trees; building shadows on the streets (HIGH). Facades are canvas textures made
  in code, merged into one mesh per material; night windows are lit per window in the shader and fade smoothly far away.
- **Graphics: HIGH / LOW** toggle (menu and pause). HIGH = MSAA, water reflections, 2048 soft shadows, 5 bloom levels, two-layer clouds.
  LOW = 0.8 render scale, no reflections, 1024 shadows, 3 bloom levels (for mid-range phones). The first choice is made from the
  screen size and CPU cores; if the frame rate stays below about 22 fps on HIGH, the game switches to LOW by itself. `?gfx=low|high`.
- `index.html` = the whole game in one file. three.js r128 (MIT) from cdnjs, with a local `three.min.js` fallback.
- `vendor/FastNoiseLite.js` = FastNoiseLite 1.1.1 by Jordan Peck (MIT, https://github.com/Auburn/FastNoiseLite), used to generate the
  detail-noise texture (terrain, clouds, water). The game falls back to its own value noise if the file is missing. The APK build
  copies it into the app, so it works offline.
- `Mushtari-Flight.apk` = Android app, built separately (not in this folder yet). Like the other Mushtari games it should
  be a full-screen WebView with its own `android/three.min.js` so it works offline, signed with the Mushtari apps key.
- Test hooks: `window.__frames`, `window.__state()`, `window.__autopilot = true` (takes off / lands by itself).

## Credits

- three.js r128, MIT licence.
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (vendor/FastNoiseLite.js, licence header kept).
- Everything else (planes, airport, city, shaders, sounds) is original and made in code.
