# Mushtari Racer

An original night street racer for mushtaritrader.com and the Mushtari Android app. Ride a yellow/black Mushtari sport bike (default) or drive the yellow coupe through an endless Karachi avenue at night, weaving through traffic, scraping past cars for near-miss bonuses and firing nitro.

Everything is in one file, `index.html`, plus three.js r128 from cdnjs. Open it in any modern browser.

## Controls

| Action | Phone | Computer |
|---|---|---|
| Steer | Big joystick at the bottom centre (drag left/right) | Left/Right arrows or A/D |
| Brake | BRAKE button (bottom left), or pull the joystick down | Down arrow or S |
| Nitro | NITRO button (bottom right) when the meter has charge | Space, Shift, Up or W |
| Pause | Pause button (top left) | P or Esc |
| Sound | Speaker button (top right), or the menu / pause panel | |

The bike or car accelerates by itself (auto-gas).

## Vehicles (menu: SAWARI / VEHICLE)

- **BIKE** (default): our own sport bike design with a rider in a full riding suit and a closed helmet with a dark visor. The bike leans into turns (rider and bike tilt with the steering and the road curve), lifts its front wheel when nitro kicks in, steers more sharply for lane-splitting and has a slightly higher top speed. Passing between two cars at once is a **LANE SPLIT**: that near miss counts double. A crash only makes the bike wobble and slow down; the rider never falls. Camera: lower and closer, with a little roll in the lean and speed lines on nitro. Its own higher-pitched engine sound with a blip on every gear shift.
- **CAR**: the original yellow coupe with black stripes.

The choice is remembered on the device.

## Scoring

- Distance and speed give points continuously.
- Overtake a car: +100.
- Near miss, passing very close at speed: +300 x combo, and the nitro meter refills a little. On the bike, a lane split between two cars counts double.
- Crashing ("TAKKAR!") does not end the run. It slows you down, shakes the camera and resets the combo.
- The timer starts at 45 s. Every CHECKPOINT gantry gives +30 s. The run ends when time runs out ("WAQT KHATAM").
- Your best score is saved on the device (localStorage).

## Themes

- **Raat Barish** (night rain): wet mirror road, rain streaks, street lamps.
- **Shaam** (dusk): warm haze and a low sun.
- **Neon Tunnel** (neon city): long neon-lit tunnels between city blocks.

## Quality

- **HIGH**: full reflections, bloom, light cones, 1700 rain streaks and 14 traffic cars.
- **LOW** ("tez phone ke liye", for slower phones): lower resolution, cheaper reflections and bloom, fewer rain streaks, buildings and cars, and no light cones.

Resolution also adapts automatically. If the frame rate stays under about 22 fps on HIGH, the game switches to LOW by itself.

## Graphics

Planar wet-road reflections with roughness streaks, HDR bloom, ACES tone mapping and a colour grade, fog, emissive building windows and neon signs, instanced rain, light shafts under the street lamps, a speed motion blur and a clear-coat car paint lit by a generated environment map. All buildings, signs, cars and textures are made in code at load time.

## Website / app

- The `#dl` "Download APK" button links to `Mushtari-Racer.apk` in this folder. It is hidden inside the app, which adds `MushtariApp` to its user agent.
- `android/` is a small WebView wrapper (package `com.mushtari.racer`). To build it, run `android/build_apk.sh` with `KEYSTORE=` and `KSP=` set (the key is not in git). It writes `Mushtari-Racer.apk` next to `index.html`. Raise `versionCode` in `AndroidManifest.xml` for every update. The app bundles its own `three.min.js`, so it works offline.
- Icons: `icon-512.png` and `icon-192.png`, rendered from the game with `index.html?icon=1` (512x512). The adaptive-icon foreground is rendered with `?icon=2` (432x432).

## URL options (for testing)

`?v=bike|car`, `?theme=rain|dusk|tunnel`, `?q=low|high`, `?test=1` (fixed resolution plus `window.__test` and `window.__state()` hooks for automated screenshots).

## Credits

- three.js r128, MIT licence (https://threejs.org).
- Everything else is original and procedural: the bike, rider and car designs, city, signs, textures, shaders, music and sound effects (made live with WebAudio). There are no third-party assets, brands or real vehicle designs. No pedestrians, no weapons and no police.

## Next version plan (user reference 2026-12-31: a motorway race concept picture)
Ideas to build, all with our own names only (no real car brands, model names, badges or logos):
- Track: "Motorway Grand Prix" on an M-2 style motorway through the Salt Range hills: 3 lanes each way, concrete median,
  guard rails, tall double street lights, green overhead gantry signs ("M-2 MOTORWAY", "ISLAMABAD / LAHORE" in Urdu + English),
  Pakistan flags on the gantry, dry hills with trees, golden-hour light. 3 laps.
- Grid of 8: Sitara, Raftaar, Shaheen, Badshah, Pahalwan, Bulbul Hatch, Chhotu, Dala (feel as in vehicle_feel spec of Mushtari Karachi).
- HUD: position list top-left (1st..8th, player highlighted), race name + lap 2/3 + lap timer top-centre,
  round minimap bottom-left with coloured dots, speedometer + gear + boost bar + HP bar bottom-right, name tags over rivals with HP.
- Damage: HP drops on hard hits (no fire/blood), smoke when low.
