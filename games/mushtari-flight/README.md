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
- Controls: Mobile: round joystick bottom-left (pitch/roll, steers on the ground), throttle slider on the right,
  GEAR, FLAPS, BRAKE (hold), CAM buttons; Tilt steering and "Pitch: Ulta" (pilot style) in the pause menu.
  Computer: W/S pitch, A/D roll, Q/E rudder, Shift/Ctrl or +/- throttle, G gear, F flaps (Shift+F or R = flaps up),
  B brake, C camera, P pause.
- Music and sounds are made in the page with Web Audio (engine, wind, gear, stall horn, tyre screech, crash,
  a calm original menu tune). Nothing copied.
- `index.html` = the whole game in one file. three.js r128 (MIT) from cdnjs, with a local `three.min.js` fallback.
- `Mushtari-Flight.apk` = Android app, built separately (not in this folder yet). Like the other Mushtari games it should
  be a full-screen WebView with its own `android/three.min.js` so it works offline, signed with the Mushtari apps key.
- Test hooks: `window.__frames`, `window.__state()`, `window.__autopilot = true` (takes off / lands by itself).
