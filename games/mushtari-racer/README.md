# Mushtari Racer 3.1

## New in 3.1 (free update)

- New car bodies (v3): Shaheen (family sedan), Raftaar (low fastback sedan), Badshah (crossover SUV), Pahalwan (big
  4x4 SUV), Dala (double-cabin pickup), Bulbul (sporty hatch), Chhotu (660cc city hatch), Jeeta (mini loader) and the
  police Shaheen. Our own designs: no makes, badges or logos. Each car's physics now follow its body class.
- Every wheel now has a real black rubber tyre (sidewall, shoulder, tread) around a smaller rim; wing mirrors; dark
  tinted side glass.
- Far cars switch to a light LOD body (about 5,000 triangles) to keep the frame rate up.
- Traffic colours follow real Pakistani roads: white, silver, black, grey, maroon and blue.
- The old Sitara name is gone: the free family sedan is now the Shaheen.
- Garage: Shaheen, Chhotu, Bulbul and Jeeta are free; Badshah (Rs 210,000), Dala (260,000), Raftaar (320,000) and
  Pahalwan (450,000) are bought with the wallet. A car bought in 3.0 stays owned as the same kind of car (with its upgrades).

## New in 3.0 (free update, no ads, no in-app purchases)

- **Game wallet (Rs)**: you earn game rupees from races (1st Rs 30,000 ... 9th Rs 4,000, x0.7 / x1 / x1.4 for EASY / NORMAL / HARD, +Rs 5,000 for a race with no damage, +Rs 5,000 for a new record, Rs 1,000 for a DNF), missions (Rs 8,000 + Rs 4,000 per star) and Free Drive trips (coins x 100). The wallet starts at Rs 60,000 plus your old coins. It is game money only: it cannot be bought, sold or cashed out.
- **Garage**: Sitara, Chhotu, Bulbul and Dala are free; Shaheen (Rs 180,000), Jeeta (210,000), Pahalwan (260,000), Raftaar (320,000) and Badshah (450,000) are bought with the wallet. Locked cars show a lock and cannot start a race. Each owned car has 4 upgrades with 3 levels: ENGINE (+3% top speed per level), TURBO (+8% pickup), TYRES (+4% grip) and BODY (-12% damage). Bikes, rickshaws and buses stay free.
- **Apni number plate**: type your own plate (A-Z, 0-9, space, dash; 2-8 characters). It shows on the front and back of your car in the race. Abusive words (English and Roman Urdu / Hindi, also with number swaps like 4 for A) are refused. PURANI PLATE goes back to the car's own plate.
- **Damage per part**: ENGINE, AGLA BUMPER, PICHLA BUMPER, LIGHTS, WINDSCREEN and PAINT / DENT. Front hits hurt the bumper, lights and engine; rear hits the back bumper; side hits and rails the paint. Effects: dull and rough paint, a cracked windscreen, dim and flickering headlights at night, engine smoke above 55% engine damage, and less top speed and pickup. A DAMAGE box on the race HUD shows every part. Damage is saved per car until you repair it.
- **Repair bill and Tow & Repair**: the results screen lists the damage with a price per part and a **Repair bill** (bigger cars cost more). REPAIR KARAO opens the WORKSHOP at the **Bhera Service Area**. If HP reaches 0 in a race, a **TOW & REPAIR** button appears: the tow truck (Rs 3,500) takes the car to the workshop. With too little money, the cheapest parts are fixed first.
- **Time of day** (menu WAQT): DIN (midday), SHAAM (golden hour, default) and RAAT (night with lit street lights and light pools on the road, headlight beams, lit signboards and tail lights on traffic).
- **Motorway**: a toll plaza with booths, raised barriers and "KALLAR KAHAR TOLL PLAZA" signs; a service area on the left with a petrol / diesel / CNG canopy, the "BHERA SERVICE AREA" restaurant, a small masjid, a WORKSHOP · TOW & REPAIR building with a tow truck, parked cars and a tall sign; new green gantries ("BHERA · PINDI BHATTIAN · SERVICE AREA 500 m", "ISLAMABAD 145 · LAHORE 230", "TOLL PLAZA 500 m"); painted trucks and coaches on the other carriageway.
- **Graphics**: real sun shadows from cars, bridges, gantries, rails and (on HIGH) trees; FXAA anti-aliasing; road and hills with real CC0 photo textures (Poly Haven asphalt, dry ground, rock face on steep cuts) with normal and roughness maps; a new MEDIUM quality between LOW and HIGH. The automatic choice is HIGH on computers, MEDIUM on phones with 6 GB+ memory, LOW on others, and slow phones step down HIGH > MEDIUM > LOW by themselves.
- **Raftaar** is now a 2-door sporty coupe (RWD) with a rear wing, rebuilt in Blender.
- **CAMERA** button (or key C) in the race: PEECHE SE (behind), DOOR SE (far) and BUMPER CAM.
- Progress (wallet, cars, upgrades, plate, damage) is saved on the device in localStorage (`mrEco3`). There is no online play in 3.0 (it needs a server).


An original racing game for mushtaritrader.com and the Mushtari Android app, with four modes (menu: MODE):

- **MOTORWAY GRAND PRIX** (default, new in 2.0): a 3-lap race against 8 AI rivals on an M-2 style motorway through the dry Salt Range hills at golden hour.
- **MISSIONS** (new in 2.2): 17 jobs with 1-3 stars and coins (see below).
- **FREE DRIVE** (new in 2.2): an open map with a full-screen map, GPS route and day / dusk / night (see below).
- **STREET RUN**: the original endless night ride through a Karachi avenue on the Mushtari sport bike or the yellow coupe, weaving through traffic for near-miss bonuses.

The game code is in `index.html`. It loads, with relative paths: three.js r128 (from cdnjs on the web; the app bundles `three.min.js` next to `index.html`), `vendor/GLTFLoader.js`, `vendor/FXAAShader.js`, `textures.js` (CC0 textures as data URIs), `vehicles.js`, `carbodies.js`, `carbodies-lod.js` and `cars.js`. Keep these files next to `index.html` (the hub copy too). Open it in any modern browser. It also runs from `file://` with relative paths only, so the Mushtari Games hub can copy it to `assets/big/racer/`.

## Motorway Grand Prix

- **Track**: a 3.4 km closed loop with gentle curves and hills. It has 3 lanes each way with a hard shoulder, a concrete median with a barrier, steel guard rails and tall double-arm street lights. It also has two overpass bridges, a checkered start/finish line and start lights. Green overhead gantry signs read "M-2 MOTORWAY", "ISLAMABAD / LAHORE", "KALLAR KAHAR / SALT RANGE" and "LAHORE 120", in Urdu (Nastaliq, drawn on a canvas) and English. Pakistan flags wave on the gantries. Around the road are dry grassy hills with trees, bushes and rocks, plus dust, a low golden sun and long haze. Traffic drives on the other carriageway.
- **Race**: a 3-2-1 countdown with start lights, then 3 laps. The cars are ranked live by distance. "AAKHRI LAP" marks the last lap. After the finish, the results screen shows every car's gap, your time, best lap and HP left. The best race time and best lap are saved on the device (localStorage), per car and overall.
- **AI**: each rival follows a racing line (inside of curves) and brakes ahead of tight corners. Rivals pick a free lane to overtake, use nitro on straights and have their own skill level. Light rubber-banding keeps the pack together. **LEVEL** EASY / NORMAL / HARD sets the rivals' skill.
- **Damage**: hard hits on cars or rails cost HP ("TAKKAR! -N HP"). Heavy cars push light ones around. Below about 30% HP the car smokes. At 0 HP it limps on at low speed ("GAARI ZAKHMI"). There is no fire, no explosion and no blood.
- **HUD**: position list 1st-9th (top left, you highlighted), race name + LAP n/3 + race timer (top centre), round heading-up minimap with coloured car dots (bottom left), speedometer with km/h, gear, nitro ring and HP bar (bottom right). Name tags with HP float over the 3 nearest rivals.

### Cars (menu: GAARI / CAR)

All are our own names and our own designs (v3 bodies modelled in Blender), with no real brands, models or badges. Each has its own body shape, wheels, lights and stats. The race top speed is balanced so slow cars can still race. The spec below is shown in the menu.

| Car | Type | Drive | Race top speed | Accel | Grip | HP | Mass |
|---|---|---|---|---|---|---|---|
| Shaheen | Family sedan | FWD | 189 km/h | 5.9 | 0.86 | 125 | 1280 kg |
| Raftaar | Sporty fastback sedan | FWD | 196 km/h | 7.1 | 0.91 | 115 | 1320 kg |
| Badshah | Crossover SUV | AWD | 190 km/h | 6.1 | 0.83 | 135 | 1600 kg |
| Pahalwan | Big 4x4 SUV | 4WD | 193 km/h | 6.0 | 0.80 | 220 | 2580 kg |
| Dala | 4x4 double cabin | 4WD | 184 km/h | 5.3 | 0.78 | 175 | 2050 kg |
| Bulbul | Sporty hatch | FWD | 183 km/h | 5.4 | 0.85 | 100 | 920 kg |
| Chhotu | 660cc city hatch | FWD | 169 km/h | 4.4 | 0.72 | 85 | 650 kg |
| Jeeta | Mini loader | RWD | 165 km/h | 4.1 | 0.68 | 155 | 1350 kg |

Slower classes start further up the grid. Rivals' top speed sits between their own and yours, so every car gives a close race.

### Vehicle classes (2.2)

The garage has tabs: **GAARI** (the 9 cars), **BIKE**, **RICKSHAW**, **BUS / WAGON**, **DALA** and **SAB KI RACE** (a mixed field). Every class races 3 laps against its own field.

| Vehicle | Class | Notes |
|---|---|---|
| Toofan | Bike | 2-stroke style commuter bike, rider with helmet. It leans in turns |
| Cheetah | Bike | Sport bike with fairing. It leans in turns and lifts the front wheel on nitro |
| Rangeela | Rickshaw | 3-wheeler with a rounded canopy, centre headlamp and mudguards. It rolls more in turns |
| Musafir | Minibus | 7.5 m city minibus |
| Sawari | Bus | 10.6 m long bus, a stretched version of the same model |
| Jeeta | Car | Crossover SUV (the 9th car) |

The cars come from `carbodies.js` (full v3 bodies; far cars use the light LOD bodies in `carbodies-lod.js`; meshes built with Blender's Python API by our own script and packed as base64) and `cars.js` (paint, lights, glass, wheels and the instanced wheel and shadow system). The bike, rickshaw and bus models are original Blender models (our own procedural pack, edited by our script: riders, rickshaw canopy and lamps, bike fairing), stored as binary glTF in `vehicles.js` (base64) and read with `THREE.GLTFLoader().parse`, so they work from `file://`. Stats (top speed, acceleration, grip, HP, mass, suspension) come from per-vehicle data tables in `index.html`.

### Race map

The **NAQSHA** button (left side of the race HUD) opens a full-screen map of the track with every car as a coloured dot, its position and name; your car is the yellow arrow. The race pauses while the map is open.

### Race controls

| Action | Phone | Computer |
|---|---|---|
| Steer | Big joystick at the bottom centre | Left/Right arrows or A/D |
| Gas | Automatic when **AUTO-GAS** is ON (default). When OFF: the GAS button (bottom right), or push the joystick up | Up arrow or W |
| Brake | BRAKE button (bottom left) | Down arrow or S |
| Nitro | NITRO button when the ring has charge (it fills while racing) | Space or Shift |
| Pause / sound | Buttons at the top right | P or Esc |

Steering has a light assist that follows the road, and the guard rails keep you on the motorway.

## Missions

17 missions, opened one by one (the first 3 are open; each next one needs at least 1 star on the one before). Every mission gives 1-3 stars and coins (25 + 40 per new star, saved on the device). Kinds:

- **Race** (several classes, the last one is a 3-lap Badshah race) and **start from last place**.
- **Distance against the clock** and **time trial** (stars by time).
- **Passenger stops**: stop inside the glowing zone at each STOP sign. **Cargo**: deliver without heavy hits.
- **Elimination**: the last car drops out every 30 s.
- **Escort**: follow the police car (it only drives ahead, nothing else) and stay close.
- **Checkpoints**: reach each gate before the timer runs out; every gate adds time.
- **Draft**: drive close behind other cars for a set time.

The top line of the HUD shows the mission goal and progress. The results screen shows the stars, coins and a NEXT MISSION button.

## Free Drive

An open map with no race and no timer, using the vehicle chosen in the garage:

- **Places**: a city grid with a bazaar street (shops with awnings and invented shop signs), a motorway with two interchanges, a **toll plaza** (barriers lift as you come near), a **service area** (petrol canopy, restaurant, parking), **GT Road** with tree avenues across a **river bridge**, and a winding **hill road** up to **Pahari Choti**. Traffic drives on the left and picks a new road at each junction.
- **NAQSHA (map)**: tap NAQSHA or the minimap. Drag to move, pinch (or mouse wheel) to zoom. Tap any point to set it as the destination, or use the quick buttons (Toll Plaza, Service Area, Bazaar, Darya ka Pul, Pahari Choti, Motorway Pul). The A* GPS route shows as a green line on the map and the minimap.
- **GPS box** (top): arrow, next turn ("BAAYEIN MUREIN" / "DAAYEIN MUREIN" / "SEEDHA") with distance, km left and ETA. Leave the route and it makes a new one ("NAYA RASTA"). At the destination: "MANZIL PAR POHNCH GAYE!" plus coins.
- **Buttons**: CAMERA (behind, far, driver view), DIN / SHAAM / RAAT (day, dusk, night with lit windows, street lights and headlights), HORN.
- Off the road the vehicle is slower; water slows it a lot. Buildings, poles, trees and traffic block you and hits cost HP (it slowly comes back when you drive clean). Brake to a stop and keep holding BRAKE to reverse.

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

- **MEDIUM** (3.0): 1024 px shadows, FXAA, CC0 textures, a little fewer trees and effects than HIGH.
- **HIGH**: full reflections, bloom, light cones, 1700 rain streaks and 14 traffic cars.
- **LOW** ("tez phone ke liye", for slower phones): lower resolution, cheaper reflections and bloom, fewer rain streaks, buildings and cars, and no light cones.

In the Grand Prix, LOW also uses fewer trees, bushes, rocks and dust particles. Far trees always use a simpler model, and the terrain is split into tiles so only what is in view is drawn.

Resolution also adapts automatically. If the frame rate stays under about 22 fps, the game steps down HIGH > MEDIUM > LOW by itself.

## Graphics

Planar wet-road reflections with roughness streaks, HDR bloom, ACES tone mapping and a colour grade, fog, emissive building windows and neon signs, instanced rain, light shafts under the street lamps, a speed motion blur and a clear-coat car paint lit by a generated environment map. All buildings, signs, cars and textures are made in code at load time.

## Website / app

- The `#dl` "Download APK" button links to `Mushtari-Racer.apk` in this folder. It is hidden inside the app, which adds `MushtariApp` to its user agent.
- **Update check (app only)**: the app adds `MGVC/<versionCode>` to its user agent. On the menu, the page reads `https://mushtaritrader.com/games/racer/version.json` (no-store, 6 s timeout, at most once every 6 hours; the last answer is cached in localStorage). If that file's `versionCode` is higher, a gold banner shows "NAYA UPDATE AAYA HAI: v<versionName> · Dabayein". Tapping it opens the `apk` URL in the phone's browser. The banner also says "Download ke baad file par tap karein → Install (Update). Aap ka data mehfooz rahega." When offline, nothing is shown. The check is skipped on the website and inside the Mushtari Games hub (path contains `/big/`). After publishing a new APK, raise `versionCode` in `version.json` on the website.
- `android/src/.../LinkClient.java` keeps `file://` pages in the WebView and opens http(s) links and `.apk` files in the browser. It is a top-level class because d8 34 fails on inner and anonymous classes. The manifest has the INTERNET permission for the update check. Version 2.0 is versionCode 3; 2.2 is versionCode 7; 3.0 is versionCode 8.
- `android/` is a small WebView wrapper (package `com.mushtari.racer`). To build it, run `android/build_apk.sh` with `KEYSTORE=` and `KSP=` set (the key is not in git). It writes `Mushtari-Racer.apk` next to `index.html`. Raise `versionCode` in `AndroidManifest.xml` for every update. The app bundles its own `three.min.js`, so it works offline.
- Icons: `icon-512.png` and `icon-192.png`, rendered from the game with `index.html?icon=1` (512x512). The adaptive-icon foreground is rendered with `?icon=2` (432x432).

## URL options (for testing)

`?mode=gp|street|mis|free`, `?v=bike|car`, `?theme=rain|dusk|tunnel` (these two open Street Run), `?q=low|high`, `?test=1` (fixed resolution plus `window.__test`, `window.__gp` and `window.__state()` hooks for automated screenshots and simulation, e.g. `__gp.car('dala'); __gp.start(); __gp.sim(30, true)`). The chosen mode, car, auto-gas and level are remembered on the device.

## Credits

See `CREDITS.md` for the full list (3.0 adds CC0 textures from Poly Haven and the three.js FXAA shader).


- three.js r128 and its `GLTFLoader.js` (examples/js, in `vendor/`), © 2010-2021 three.js authors, MIT licence (https://threejs.org). The licence text is in `vendor/licenses/LICENSE-three.txt`.
- Everything else is original: the bike, rider and all car designs, the car bodies (built by our own Blender Python script), the bike, rickshaw and bus models (our own procedural Blender models; their textures are generated by script), the city, the motorway and the Free Drive map, the signs (the Urdu text uses the phone's own Nastaliq/Arabic font, with no font files), the flags, textures, shaders, music and sound effects (made live with WebAudio). Since 3.0 the road and hill textures are CC0 photos from Poly Haven (see `CREDITS.md`); there are no downloaded models and no brands, logos or real vehicle designs. No pedestrians, no weapons and no betting. The police car only drives ahead in the escort mission.
