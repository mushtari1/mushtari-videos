# Mushtari Flight Simulator (Mushtari Games)

## v2.4: the real Karachi below, clearer picture

- **Real Karachi buildings**: on top of the 112,000 OpenStreetMap buildings, about 1.76 million more real footprints from
  **Google Open Buildings v3** (CC BY 4.0), the same `kdata/b/` tiles as Mushtari Karachi. Each is an oriented box at its real
  place and size, with its floor count for the height, drawn with GPU instancing (one draw call per 1 km tile) and the same
  facade windows and lit night windows as the OSM buildings. Near roofs (HIGH) get black, white and blue water tanks.
  - LOD: LOW draws them only in the near ring (900 m, no very small ones), MEDIUM in a 1.2 km ring, HIGH also in the middle
    ring up to 2.5 km. Further out, every roof is in the baked ground (below), and the old far blocks stay for the skyline.
- **Aerial-style ground for Karachi** (`kdata/ground.js`, a 4096 px JPEG, about 4.7 MB): baked offline from the OSM map texture,
  the OSM roads and railway at their real widths (from Mushtari Karachi's `kdata/g.js`), and every OSM and Open Buildings
  footprint as a roof with a soft contact shadow, on dusty ground with low-frequency noise. It replaces the 2048 px map
  texture on the terrain (LOW uses it at 2048 px). EOX Sentinel-2 imagery could not be downloaded from this build machine
  (the host is blocked), so no satellite photo is used.
- **Clearer air**: the day haze is about 60% thinner (night and dusk too), with a crisper colour grade and more contrast
  between sunlit and shaded walls. Window glass is darker, so buildings read as buildings from the air.
- **Sharper picture**: three graphics levels, **LOW / MEDIUM / HIGH** (button cycles; MEDIUM is the default on phones that report
  4 GB RAM or less). HIGH renders at up to 2.5x device pixels with MSAA and 16x anisotropic filtering; MEDIUM and HIGH add
  **SMAA** anti-aliasing from pmndrs postprocessing v6.25.0 (zlib), the same build Mushtari Karachi vendors
  (`vendor/postprocessing-smaa.js`). If the frame rate drops, HIGH falls back to MEDIUM and MEDIUM to LOW.
- **Landmarks**: new **Do Talwar** (Clifton) and the **container port** (blue gantry cranes and stacked containers, no names
  or logos), next to Mazar-e-Quaid, Frere Hall, Teen Talwar, Port Grand, Do Darya, Sea View, Clifton and Manora. Take-off is
  still from Jinnah International Airport.
- Karachi building colours are more like the real city (weathered plaster, grey concrete) and roofs are greyer.
- Joystick check (tested headless): stick right turns the plane right (heading clockwise seen from above) in the chase,
  cockpit and tower views, in the air and while taxiing on the runway; keyboard D too. Re-run with `node tests/stick-right.js`
  (Playwright + Chromium; exit code 1 if any direction is reversed).
- The web download button now points to `https://mushtaritrader.com/games/flight/Mushtari-Flight.apk?v=13`.
- Android `versionName` 2.4 (`versionCode` 13).

## v2.3: realistic clouds

- **Realistic clouds**:
  - Cumulus are clusters of soft "puff" impostors, all in one instanced draw. The puff atlas is generated at load with
    FastNoiseLite (MIT, `vendor/FastNoiseLite.js`): billowy cells (inverted Worley fBm) carved by simplex fBm.
  - Each puff is lit by the sun with light baked through the cloud. On the phone, the optical depth towards the sun and the
    sky is summed over the other puffs, so the tops are bright, the far side and the flat base are darker grey, and the
    dense centres are a touch darker (Beer-powder). There is a silver lining towards the sun (Henyey-Greenstein), sky
    ambient on top and ground bounce below, then the same height fog as the terrain.
  - It works for day, dusk (warm tops, grey-violet shadows) and night (dim moonlit grey) from the existing time of day.
  - Puffs dissolve smoothly as the camera comes close (no hard billboard edges, no popping), and far clouds fade out before
    they are recycled.
  - Flying through a cloud gives a soft whiteout, coloured like the lit cloud. It is a layer under the HUD, with no extra
    draw call.
  - High cirrus filaments in patches, and a thin haze layer just above the horizon, on the sky dome.
  - LOW graphics uses 14 clouds of 13 puffs at 0.78x size; HIGH uses 34 clouds of 26 puffs. Switching takes effect at once.
- Android `versionName` 2.3 (`versionCode` 12).

## v2.2: clearer turns with the on-screen joystick

- The sign chain was measured and is correct: stick right banks the plane right and the heading increases on the HUD, the
  compass and the minimap. What looked like "right goes left" was a weak, sinking turn followed by a quick roll back to level.
  The changes below make the right turn strong and obvious.
- **Steady mode turns hold height.** In a bank the nose comes up by the extra angle of attack for lift = weight / cos(bank),
  and with the pitch stick centred a small flight-path hold keeps the turn level. Roll-in is quicker.
- **Turn assist** (steady mode only): at full stick the heading swings an extra 3 deg/s (Chiriya) to 5 deg/s (Koonj, Uqaab)
  on top of the coordinated rate, together with the flight path (no skid); big jets also answer the roll stick a little quicker. Chiriya turns about 15 deg/s at 45 deg of bank.
- **Gentle release:** a centred stick rolls the wings back to level at up to 14 deg/s (about 2.5-3 s), not with a snap.
- **Chase camera** trails the heading a little (up to 10 deg), so in a turn the plane's nose is seen swinging the way the
  stick was pushed. The horizon still leans only about 30% of the bank.
- **AUTO** is cancelled by any deliberate stick input (more than 15%), with an "AUTO band" message.
- **Tilt** (still Off by default) is worked out from the gravity direction for every screen angle (0, 90, 180, 270), so
  holding the phone upright or turning it round no longer flips the tilt; a new neutral is taken when the screen turns.
- Android `versionName` 2.2 (`versionCode` 11).

## v2.0: realistic airliners, steady controls, Azaad Uraan extras

- **Realistic airliners**: Baaz, Koonj and Uqaab now use real 3D airliner shapes: 3D aircraft models by amvlab
  (CC BY 4.0, github.com/amvlab/aircraft-models), modified.
  - We gave them our own names and repainted them in the Mushtari Air livery (green, white and gold, "MUSHTARI AIR" titles on
    both sides, registrations AP-MSH / AP-MSK / AP-MSU), with no third-party branding. They are also re-oriented and scaled.
  - They are stored offline as plain .js data in `models/baaz.js`, `models/koonj.js` and `models/uqaab.js` (0.5-0.85 MB each),
    with clear-coat PBR paint and environment reflections.
  - Our own retractable gear, nav lights, strobes and landing lights are kept on them. If a model file is missing, the old
    procedural plane is used.
  - Licence: `vendor/licenses/amvlab-aircraft-models-CC-BY-4.0.txt`. The credit is on the main menu.
  - Chiriya and Koel are still our own procedural models.
- **Steady controls (default)**:
  - The joystick sets a bank angle and the plane holds it in a coordinated turn (yaw follows bank). Max bank: Chiriya 45°,
    Koel 35°, Baaz 33°, Koonj / Uqaab 30°.
  - Let go and the wings level by themselves within about 2 s. Pitch is held to a set attitude, about +20° / -15° for airliners.
  - Dead-zone 10%, expo curve, smoothing.
  - **Stunt: On** in the settings (off by default) gives free 360° rolls.
- **Titli**: a new red-white-gold aerobatic stunt plane. It does free rolls and loops, and its smoke trail is on by default.
- **Azaad Uraan extras**:
  - The chase camera leans into turns and widens its view with throttle and speed; a small shake near top speed.
  - White vapour from the wingtips in hard turns and pull-ups; contrails behind jet engines above about 25,000 ft.
  - **SMOKE** button for a smoke trail.
  - Gold rings to chase: each ring is +100 sikke and a new one appears ahead.
  - Landing bonus on any runway: under 180 ft/min "Makhan jaisi landing!" +1,500; under 360 +700; under 650 +200.
- No fighter jets in this app: those are in the separate **Mushtari Jet Fighter** app.
- **Update button**: the app checks `https://mushtaritrader.com/games/flight/version.json` and shows "NAYA UPDATE AAYA HAI"
  when there is a newer versionCode.
- Android `versionName` 2.0 (`versionCode` 9). The APK build copies `models/` and `vendor/licenses/` into the app.

## v1.5: realistic graphics (HIGH)

All new looks are made in code (shaders and canvas textures). No new downloads, no outside textures or models.

- **Sky and light**: physically based sky (Rayleigh, Mie and ozone single scattering, baked on the phone into a small lookup
  table a few rows per frame), sun position for Karachi in late December by time of day, a real sun disc, a sunset that turns
  the sky orange and pink, a moon at night. Sun, sky light, haze and cloud colours all come from the same atmosphere.
- **Haze / aerial perspective**: height fog that is thick in the valleys and thin up high, takes the sun's colour towards the
  sun and fades blue first. The water uses the same haze.
- **Clouds**: volumetric-looking cumulus made of lit instanced puffs (one draw call, sorted back to front), with self-shadow, a
  silver lining against the sun and a darker base; a cloud layer and cirrus streaks in the sky. LOW has fewer puffs.
- **Water**: sky reflection from the new sky, sun glitter path, shallow shelf colour near the coast, surf foam along the
  shoreline and white caps.
- **Terrain**: farmland patchwork (fields with tree lines) in the plains, layered rock, gullies and scree on mountain slopes,
  a snowline that is lower on north faces and streaked down gullies, rock outcrops through the snow, big ridge normals;
  close-range grass and dirt detail around Karachi; street-light sparkle in the lit parts of Karachi at night.
- **Planes**: glossy clear-coated paint with smooth window glass, wing skin with panel seams and rivet lines, landing
  light beams at dusk and night. The fuselage title "MUSHTARI AIR" now reads correctly on both sides.
- **Airports**: lighter, weathered grey asphalt with tyre rubber in the touchdown zones (Jinnah and the Pakistan airports); Pakistan
  airports get a glass terminal facade whose windows light up at dusk and night, a curved roof, jet bridges, a hangar and apron
  flood-light masts.
- Android `versionName` 1.5 (`versionCode` 6). The APK is not rebuilt or signed here.

## v1.4: fly anywhere in Pakistan

- **The whole country** around Karachi, from Gwadar to K2 (lon 60.4 to 78.2, lat 23.2 to 37.4):
  - Heights come from the same open SRTM-derived terrain tiles (Mapzen / Tilezen "terrarium", AWS Open Data) on a 1.2 km grid.
    Low-poly quadtree terrain tiles with skirts stream around the plane, with finer levels and ridge detail in the mountains and
    fog with the distance. The Karachi data stays as it was and blends into the country data at its edge.
  - The coast, rivers (Indus, Jhelum, Chenab, Ravi, Sutlej, Kabul, Swat, Gilgit, Hunza), lakes and dams (Tarbela, Mangla,
    Manchar, Keenjhar, Hamal, Chashma), borders, provinces and towns come from Natural Earth (public domain).
  - Colours are painted in code from height, slope and simple regions: Kirthar, Sulaiman, Salt Range, Murree hills, Hindu Kush,
    Karakoram and Himalaya with a snowline; Thar, Cholistan, Thal and Kharan sand; the green Indus belt and Punjab farmland.
    Towns are simple instanced blocks with lit windows at night, plus Minar-e-Pakistan and the Faisal Mosque (simple original
    models). Everything is in `kdata/pk.js` (about 4 MB). No Google data is used.
- **Airports** at their real places, with believable runway headings and lengths, markings, edge, approach and taxiway lights and
  PAPI: Hyderabad, Sukkur, Multan, Faisalabad, Lahore, Islamabad, Peshawar, Quetta, Gwadar, Skardu, Gilgit. Murree has a
  helipad. Skardu, Gilgit and Quetta runways follow their valleys. Every runway can be landed on.
- **Thin air**: air density falls with height, so take-off runs are longer at Quetta and Skardu, and the HUD shows indicated
  speed.
- **Naqsha** zooms out to the whole of Pakistan with the border, provinces, city dots, airports, the Murree helipad and peaks.
  Tap a city or an airport, or pick one from the list, to set the destination.
- **Manzil autopilot** (AUTO button or Z): pick an airport on the map, take off and press AUTO. It climbs to a cruise height that
  clears the terrain on the route, flies there, comes down onto a 3 degree path behind the runway and gives the plane back about
  9 km (small planes) or 16 km (airliners) out, with flaps set. Moving the stick turns it off.
- **Fast time** (x1 / x4 / x16 / x64, button or T): only above 10,000 ft and away from the destination. It returns to x1 by
  itself.
- **New missions**, each with a reward in rupees ("Kamai", saved on the phone) that scales with the stars:
  6. Karachi se Lahore: take off from Jinnah, use the autopilot and fast time, then land at Lahore yourself.
  7. Islamabad landing: from over the Margalla hills, through rings onto the Islamabad runway.
  8. Skardu approach (hard): down the valley between high mountains in thin air.
  9. Gwadar coast: rings along the Makran coast and the hammerhead, then land at Gwadar.
- Map credits: © OpenStreetMap contributors (ODbL), Natural Earth, SRTM.

## v1.3: Karachi map and five planes

- **Karachi**: the world is now the real city, built from OpenStreetMap data (© OpenStreetMap contributors, ODbL). It includes
  the coastline and the Arabian Sea, Manora, Keamari and the harbour, the creeks, and the Lyari and Malir river beds. The roads
  are drawn as a map texture that glows at night. About 112,000 building footprints are extruded to their mapped or estimated
  heights, with the v1.2 facade and roof detail. There are also parks, trees and mosques with domes.
- **Streaming**:
  - The 1 km data tiles (`kdata/t/*.js`) load around the plane.
  - Near tiles are fully detailed and mid tiles are plain blocks. Far away, 100 m low blocks (`kdata/blocks.js`) fade into the haze.
  - LOW uses smaller radii.
- **Terrain heights** come from open SRTM-derived terrain tiles (Mapzen / Tilezen "terrarium" tiles on AWS Open Data), downsampled
  to 200 m (`kdata/dem.js`).
- **Ground and sea**: the coast outside the OSM sea polygons comes from Natural Earth 10m land (public domain). Day and night map
  textures and sea masks are pre-rendered images in `kdata/maptex.js`.
- **Jinnah International Airport** is at its real place and heading. Main runway 07R/25L (OSM way 7930084, about 3.4 km) and the
  parallel 07L/25R are both included. The game frame is turned so that the runway runs along z; the HUD, map and compass show the
  true heading.
- **Labels**: area names, major roads and landmarks float over the city when you are near them (`kdata/labels.js`, names from
  OSM).
- **Landmarks** (simplified original models, exteriors only): Mazar-e-Quaid, Frere Hall, Teen Talwar, Port Grand, Do Darya,
  Sea View, Clifton Beach and Manora lighthouse.
- **Full map (NAQSHA)**:
  - Open it by tapping the minimap or pressing M.
  - The map is north-up and shows the plane. Drag or pinch to move and zoom, or use the + / - buttons.
  - Tap anywhere, or pick a landmark from the list, to set a destination. A guidance marker and the distance then show in the
    HUD. The OSM credit is on the map screen.
- **Missions**:
  1. Takeoff.
  2. Karachi ke Nishan: Mazar-e-Quaid, Frere Hall and Sea View, then land.
  3. Landing on 07R.
  4. Karachi Rings: Mazar-e-Quaid, Clifton, Sea View, Port Grand, then back to Jinnah and land.
  5. Karachi Sair: free flight from Jinnah. Fly anywhere and land back, with stars for landmarks seen and for the landing.
- **Five planes** (generic types, invented names, MUSHTARI AIR livery in white, green and gold, with an original fin emblem;
  no maker names or real logos):
  - **Chiriya**: single-engine high-wing trainer, 11 m span, 4 seats, fixed gear. Twitchy and easy.
  - **Koel**: twin turboprop regional airliner, high wing, T-tail, 27 m span, 70 seats.
  - **Baaz**: narrow-body twinjet with sharklets, 36 m span, 180 seats.
  - **Koonj**: long-haul wide-body twinjet with raked wingtips and six-wheel main bogies, 65 m span, 350 seats.
  - **Uqaab**: double-deck four-engine super-jumbo, 80 m span, 550 seats. It has a full-length upper deck with two window rows,
    22 wheels and wingtip fences. It is heavy and slow to respond.
- **Models** are built in code:
  - Elliptic-section fuselage with nose and tail cones, and a livery painted in code: cockpit windows, cabin windows, doors and
    the name.
  - Airfoil-section wings, belly and flap-track fairings, winglets.
  - Nacelles with intake lip, fan face, core and exhaust plug; turboprop propellers.
- **Moving parts**: flaps (with aft travel), slats, ailerons, elevators and rudder follow the controls. The gear legs swing up and
  down.
- **Lights**: nav, strobe, beacon, landing and logo lights. Screen-space heat shimmer behind the engines on HIGH.
- **Triangle counts**: about 8k (trainer) to 20k (super-jumbo) triangles on HIGH, and about half that on LOW.
- **Flight model per type** (`PLANES`): rotation rate, stall speed (Vr / Vapp), thrust, drag, roll/pitch/yaw rates, inertia,
  engine spool, flap angle, ceiling and thrust lapse. Air density falls with height. Tail-strike angle, gear height and span
  come from the model.
- **Cockpit**: each type has its own eye point. The jets and the turboprop get glass screens; the trainer has round gauges. Each
  type has its own speed and V/S scales.
- **Picker**: menu cards (name, class, span, seats, engines, difficulty) with turntable previews rendered from the real models.
  The choice is saved in `mushtariFlightSettings.plane`.
- The APK build copies `kdata/` (about 15 MB) into the app, so the map works offline.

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

- Map data © OpenStreetMap contributors, ODbL 1.0 (roads, buildings, land use, names, coastline in the city).
- Extra building footprints: Google Open Buildings v3, CC BY 4.0 (and ODbL). See CREDITS.md.
- SMAA: postprocessing v6.25.0 by Raoul van Rüschen (pmndrs), zlib licence (vendor/postprocessing-smaa.js).
- Terrain heights: SRTM-derived Terrarium tiles (Mapzen / Tilezen, via AWS Open Data); coastline outside the city: Natural Earth (public domain).

- three.js r128, MIT licence.
- Baaz, Koonj and Uqaab: 3D aircraft models by amvlab (CC BY 4.0, https://github.com/amvlab/aircraft-models), modified (renamed, repainted, re-oriented, scaled). Licence in vendor/licenses/.
- FastNoiseLite 1.1.1, MIT licence, (c) Jordan Peck and contributors (vendor/FastNoiseLite.js, licence header kept).
- Everything else (the other planes, airport, city, shaders, sky, clouds, water, terrain and runway textures, sounds) is original and made
  in code. v1.5 adds no outside assets.
