# Mushtari Racer 2.0

An original racing game for mushtaritrader.com and the Mushtari Android app, with two modes (menu: MODE):

- **MOTORWAY GRAND PRIX** (default, new in 2.0): a 3-lap race against 7 AI rivals on an M-2 style motorway through the dry Salt Range hills at golden hour.
- **STREET RUN**: the original endless night ride through a Karachi avenue on the Mushtari sport bike or the yellow coupe, weaving through traffic for near-miss bonuses.

Everything is in one file, `index.html`, plus three.js r128 (from cdnjs on the web; the app bundles `three.min.js` next to `index.html`). Open it in any modern browser. It also runs from `file://` with relative paths only, so the Mushtari Games hub can copy it to `assets/big/racer/`.

## Motorway Grand Prix

- **Track**: a 3.4 km closed loop with gentle curves and hills. It has 3 lanes each way with a hard shoulder, a concrete median with a barrier, steel guard rails and tall double-arm street lights. It also has two overpass bridges, a checkered start/finish line and start lights. Green overhead gantry signs read "M-2 MOTORWAY", "ISLAMABAD / LAHORE", "KALLAR KAHAR / SALT RANGE" and "LAHORE 120", in Urdu (Nastaliq, drawn on a canvas) and English. Pakistan flags wave on the gantries. Around the road are dry grassy hills with trees, bushes and rocks, plus dust, a low golden sun and long haze. Traffic drives on the other carriageway.
- **Race**: a 3-2-1 countdown with start lights, then 3 laps. The cars are ranked live by distance. "AAKHRI LAP" marks the last lap. After the finish, the results screen shows every car's gap, your time, best lap and HP left. The best race time and best lap are saved on the device (localStorage), per car and overall.
- **AI**: each rival follows a racing line (inside of curves) and brakes ahead of tight corners. Rivals pick a free lane to overtake, use nitro on straights and have their own skill level. Light rubber-banding keeps the pack together. **LEVEL** EASY / NORMAL / HARD sets the rivals' skill.
- **Damage**: hard hits on cars or rails cost HP ("TAKKAR! -N HP"). Heavy cars push light ones around. Below about 30% HP the car smokes. At 0 HP it limps on at low speed ("GAARI ZAKHMI"). There is no fire, no explosion and no blood.
- **HUD**: position list 1st-8th (top left, you highlighted), race name + LAP n/3 + race timer (top centre), round heading-up minimap with coloured car dots (bottom left), speedometer with km/h, gear, nitro ring and HP bar (bottom right). Name tags with HP float over the 3 nearest rivals.

### Cars (menu: GAARI / CAR)

All 8 are our own names and our own procedural designs, with no real brands, models or badges. Each has its own body shape, wheels, lights and stats. The race top speed is balanced so slow cars can still race. The spec below is shown in the menu.

| Car | Type | Drive | Race top speed | Accel | Grip | HP | Mass |
|---|---|---|---|---|---|---|---|
| Sitara | Family sedan | FWD | 189 km/h | 5.9 | 0.86 | 125 | 1280 kg |
| Raftaar | Sporty turbo sedan | FWD | 196 km/h | 7.1 | 0.91 | 115 | 1320 kg |
| Shaheen | Compact SUV | AWD | 189 km/h | 5.7 | 0.84 | 130 | 1550 kg |
| Badshah | Full-size 4x4 | 4WD | 193 km/h | 6.0 | 0.80 | 220 | 2580 kg |
| Pahalwan | 4x4 double cabin | 4WD | 184 km/h | 5.3 | 0.78 | 175 | 2050 kg |
| Bulbul Hatch | 1200cc hatch | FWD | 183 km/h | 5.4 | 0.85 | 100 | 920 kg |
| Chhotu | 800cc old hatch | FWD | 169 km/h | 4.4 | 0.72 | 85 | 650 kg |
| Dala | Cargo pickup | RWD | 165 km/h | 4.1 | 0.68 | 155 | 1350 kg |

Slower classes start further up the grid. Rivals' top speed sits between their own and yours, so every car gives a close race.

### Race controls

| Action | Phone | Computer |
|---|---|---|
| Steer | Big joystick at the bottom centre | Left/Right arrows or A/D |
| Gas | Automatic when **AUTO-GAS** is ON (default). When OFF: the GAS button (bottom right), or push the joystick up | Up arrow or W |
| Brake | BRAKE button (bottom left) | Down arrow or S |
| Nitro | NITRO button when the ring has charge (it fills while racing) | Space or Shift |
| Pause / sound | Buttons at the top right | P or Esc |

Steering has a light assist that follows the road, and the guard rails keep you on the motorway.

## Street Run controls

| Action | Phone | Computer |
|---|---|---|
| Steer | Big joystick at the bottom centre (drag left/right) | Left/Right arrows or A/D |
| Brake | BRAKE button (bottom left), or pull the joystick down | Down arrow or S |
| Nitro | NITRO button (bottom right) when the meter has charge | Space, Shift, Up or W |
| Pause | Pause button (top left) | P or Esc |
| Sound | Speaker button (top right), or the menu / pause panel | |

The bike or car accelerates by itself (auto-gas).

## Street Run vehicles (menu: SAWARI / VEHICLE)

- **BIKE** (default): our own sport bike design with a rider in a full riding suit and a closed helmet with a dark visor. The bike leans into turns (rider and bike tilt with the steering and the road curve), lifts its front wheel when nitro kicks in, steers more sharply for lane-splitting and has a slightly higher top speed. Passing between two cars at once is a **LANE SPLIT**: that near miss counts double. A crash only makes the bike wobble and slow down; the rider never falls. Camera: lower and closer, with a little roll in the lean and speed lines on nitro. Its own higher-pitched engine sound with a blip on every gear shift.
- **CAR**: the original yellow coupe with black stripes.

The choice is remembered on the device.

## Street Run scoring

- Distance and speed give points continuously.
- Overtake a car: +100.
- Near miss, passing very close at speed: +300 x combo, and the nitro meter refills a little. On the bike, a lane split between two cars counts double.
- Crashing ("TAKKAR!") does not end the run. It slows you down, shakes the camera and resets the combo.
- The timer starts at 45 s. Every CHECKPOINT gantry gives +30 s. The run ends when time runs out ("WAQT KHATAM").
- Your best score is saved on the device (localStorage).

## Street Run themes

- **Raat Barish** (night rain): wet mirror road, rain streaks, street lamps.
- **Shaam** (dusk): warm haze and a low sun.
- **Neon Tunnel** (neon city): long neon-lit tunnels between city blocks.

## Quality

- **HIGH**: full reflections, bloom, light cones, 1700 rain streaks and 14 traffic cars.
- **LOW** ("tez phone ke liye", for slower phones): lower resolution, cheaper reflections and bloom, fewer rain streaks, buildings and cars, and no light cones.

In the Grand Prix, LOW also uses fewer trees, bushes, rocks and dust particles. Far trees always use a simpler model, and the terrain is split into tiles so only what is in view is drawn.

Resolution also adapts automatically. If the frame rate stays under about 22 fps on HIGH, the game switches to LOW by itself.

## Graphics

Planar wet-road reflections with roughness streaks, HDR bloom, ACES tone mapping and a colour grade, fog, emissive building windows and neon signs, instanced rain, light shafts under the street lamps, a speed motion blur and a clear-coat car paint lit by a generated environment map. All buildings, signs, cars and textures are made in code at load time.

## Website / app

- The `#dl` "Download APK" button links to `Mushtari-Racer.apk` in this folder. It is hidden inside the app, which adds `MushtariApp` to its user agent.
- **Update check (app only)**: the app adds `MGVC/<versionCode>` to its user agent. On the menu, the page reads `https://mushtaritrader.com/games/racer/version.json` (no-store, 6 s timeout, at most once every 6 hours; the last answer is cached in localStorage). If that file's `versionCode` is higher, a gold banner shows "NAYA UPDATE AAYA HAI: v<versionName> · Dabayein". Tapping it opens the `apk` URL in the phone's browser. The banner also says "Download ke baad file par tap karein → Install (Update). Aap ka data mehfooz rahega." When offline, nothing is shown. The check is skipped on the website and inside the Mushtari Games hub (path contains `/big/`). After publishing a new APK, raise `versionCode` in `version.json` on the website.
- `android/src/.../LinkClient.java` keeps `file://` pages in the WebView and opens http(s) links and `.apk` files in the browser. It is a top-level class because d8 34 fails on inner and anonymous classes. The manifest has the INTERNET permission for the update check. Version 2.0 is versionCode 3.
- `android/` is a small WebView wrapper (package `com.mushtari.racer`). To build it, run `android/build_apk.sh` with `KEYSTORE=` and `KSP=` set (the key is not in git). It writes `Mushtari-Racer.apk` next to `index.html`. Raise `versionCode` in `AndroidManifest.xml` for every update. The app bundles its own `three.min.js`, so it works offline.
- Icons: `icon-512.png` and `icon-192.png`, rendered from the game with `index.html?icon=1` (512x512). The adaptive-icon foreground is rendered with `?icon=2` (432x432).

## URL options (for testing)

`?mode=gp|street`, `?v=bike|car`, `?theme=rain|dusk|tunnel` (these two open Street Run), `?q=low|high`, `?test=1` (fixed resolution plus `window.__test`, `window.__gp` and `window.__state()` hooks for automated screenshots and simulation, e.g. `__gp.car('dala'); __gp.start(); __gp.sim(30, true)`). The chosen mode, car, auto-gas and level are remembered on the device.

## Credits

- three.js r128, MIT licence (https://threejs.org).
- Everything else is original and procedural: the bike, rider and all car designs, the city and the motorway, the signs (the Urdu text uses the phone's own Nastaliq/Arabic font, with no font files), the flags, textures, shaders, music and sound effects (made live with WebAudio). There are no third-party or CC0 assets, brands, logos or real vehicle designs. No pedestrians, no weapons, no police and no betting.
