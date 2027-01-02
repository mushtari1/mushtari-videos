# Mushtari Karachi (Mushtari Games), version 5.4 (Android versionCode 14)

An original 3D open-world city game set on Karachi's real map. The streets, buildings, coast, parks, railway, flyovers
and place names come from OpenStreetMap. The map is streamed in 1 km tiles around the player.

What you can do:
- Walk, run and jump. Take any car, rickshaw, bike or bus (the driver gets out and runs away). Fist fights use PUNCH
  and KICK; people fall, get up dizzy and run, and nobody is killed.
- Fly the plane from Jinnah Airport (the "Airport jao" button on the full map). Fly the helicopters.
- Drive the wooden launch from Keamari Jetty to Manora and back, or one of the other boats (launch, speedboat, rowing
  "Kashti") at Keamari, Manora, the fishing harbour, Native Jetty, Sea View and Do Darya: GAARI near a boat = KASHTI baitho.
- Swim: on foot in deep water you swim (JUMP = a strong stroke); at a quay, jetty or shore edge you climb out by
  yourself. No drowning: when the TAIRAAKI bar runs out you are put on the nearest shore.
- Pick up money lying where people walk (notes on footpaths, and sometimes from a knocked-out pocket) and spend it.
- Shop at road-side shops (KHAREEDO): General Store (snacks and drinks for energy), Medical Store (first aid),
  Kapra House (outfits, saved), Rang wala (drive in and repaint your car) and the Hathiyar Dukaan (pistol and rounds).
- Eat at every food place from OpenStreetMap (KHANA button, each dish has its own price and eating line). This includes
  Burns Road, the Boat Basin food street, the Bolton Market kachori stalls, chai dhabas and juice stalls.
- Do odd jobs (KAAM), collect coins, deliver parcels and race rickshaws.
- The police chase you if you hit people with a vehicle (they never shoot). Hide in the marked places.

Story and missions (all original): the 6-mission story "Kahani mode" (Faraz, Chacha Rafiq, Bilal), then:
- "Godown ke Daku": a mission-only toy pistol; the daku are knocked out ("behosh"), there is no blood.
- The plane rings and the helicopter rescue, which takes the patient to Civil Hospital Karachi. Real hospital names only
  ever appear in a positive role.
- "Samandar ki Sair": by boat to Manora and back.
- "Bank ka Daka": a generic invented bank with a plain "BANK" sign. It is placed away from all real banks in the OSM
  data. You knock out the guards with fists or the mission pistol, take the bag, escape the police and reach the garage.
  If you are caught you pay a fine and the mission fails.
In these missions the mission pistol is handed out and taken back afterwards.
Free roam (v4.3): a toy-style pistol can be bought at a Hathiyar Dukaan. It only knocks people out ("BEHOSH", stars
over the head, they get up after a while and run off): no blood, nobody dies. Shots bring the police, who never shoot.
It cannot be used near any masjid (every mosque in the OpenStreetMap data has a respect zone: "Masjid — ehtiraam
karein") or on the airport apron, and it is put away during story missions and jobs. Hathiyar Dukaans are never placed
near a masjid.

## Map and names
- Map data: © OpenStreetMap contributors, ODbL (https://www.openstreetmap.org/copyright). The credit is shown on the
  start menu and on the full map. This covers roads, road names, building footprints and levels, coast, parks, rail,
  bridges, place names, and the names and positions of food places.
- Extra building footprints: Google Open Buildings v3 (https://sites.research.google/open-buildings/), CC BY 4.0 (and ODbL),
  credited as "Google Open Buildings (CC BY 4.0)" next to the OSM credit on the start menu and on the full map.
- Landmarks are our own simple models (no copied 3D files): Mazar-e-Quaid, Frere Hall, Empress Market, Mohatta Palace,
  Merewether Clock Tower, Teen Talwar, Do Talwar, Sindh High Court, Quaid-e-Azam House, Masjid-e-Tooba (outside only),
  the Clifton cricket ground, the Clifton and II Chundrigar towers (generic, no names), the port cranes, the fish harbour
  boats and the old Native Jetty truss bridge. Real names appear only for public places and independent food places.
- Chain food places keep their real OSM positions with our own invented names (Murghi Masti, Burger Bhai, Pizza Pyala,
  Chai Khana, Shake Shahi); no brand names, colours or logos.
- Building heights use the OSM levels or height. Where there is none, the height comes from the area type (Saddar, old
  city and Lyari dense; Clifton taller; DHA and PECHS houses with boundary walls and gates; Korangi and SITE sheds;
  Gulshan and North Nazimabad flats). Looks are per type: glass towers, colonial stone fronts, hospitals in white with
  a red cross board and an ambulance bay, balconies with grills, water tanks and AC units.
- Real names are used only for public places: hospitals, schools, colleges, mosques (outside only), government
  offices, police stations (map label only), parks, markets, stadiums, stations, named towers and plazas, landmarks.
  They appear as map labels and as plain-text boards with no logos.
- Food places: independent local restaurants carry their real OSM name in plain text. Chains, franchises, brands, banks
  and petrol brands are filtered out and get invented generic names; other shops stay generic. Food places only ever
  appear positively.
- Three spots were named by the owner: Siddiqui Boss Biryani (Shah Faisal, position approximate), Jiddah Halwa Puri
  (Boat Basin) and Charming Snack (Khaliquzzaman Road).
- No Google Earth or Google Maps data is used. No brand logos, real car model names or real people.

## Version 5.4 (joystick fix, every parked car enterable, real OSM shops, Karachi facades, free)

- Joystick: stick RIGHT now always turns RIGHT on screen for the plane (in the air and taxiing), the helicopter and the
  boat. In 5.3 these three turned the wrong way (the car was already right). Headless test: hold right for 2 s and check
  that the new heading points to the old screen-right, for all five vehicles.
- Parked cars: every parked car can be entered. 5.3 had only 2 or 3 real cars of each type to swap into a parking spot,
  so in a dense row like Boat Basin the 4th car of a type said "Koi gaari paas nahi". The pool is bigger now, and when it
  runs out the car taken longest ago is reused. Headless test at Boat Basin: 14 of 14 cars in a row entered (5.3: 11 of 14).
- Real shops and places from OpenStreetMap (`kdata/poi.js`, about 400 KB, 32,500 entries): every shop, bank, ATM,
  restaurant, cafe, fast food, petrol pump, pharmacy, school, college, hospital, clinic, masjid, post office, police and
  (in Clifton) office and park at its real position, Karachi-wide. In 3D (MEDIUM and up) each one becomes a glass shop
  front with a board on the wall of its building that faces the nearest street. Boards carry generic category words only
  (Bank, ATM, Medical Store, Restaurant, Cafe, Petrol Pump, School, Hospital, Masjid, Super Store, Mobile Shop ...), in
  Urdu and English, never a brand, chain or company name, even where OSM has one. On the full map and the minimap a small
  category icon marks each one (banks, ATMs, petrol, schools, hospitals and masjids from far out, all others when
  zoomed in, with their category word when zoomed right in). Names are kept only for public places (parks, Clifton masjids).
- Facades: a procedural Karachi facade on every apartment, old Saddar front and bungalow: plaster in Karachi colours (off
  white, cream, pale yellow, pista green, sky blue, faded pink, grey cement), windows with depth (reveal by parallax,
  frames, dark glass with a sky reflection, curtains), green, brown and blue shutters (some open, some closed), grilles,
  sills and concrete chajjas, painted split AC boxes with drip stains, rain streaks from the sills and the roof edge,
  grime at the foot, a few lit windows by day and many at night. Closed shop shutters in their own paint. LOW keeps it
  flat and cheap.
- Shop signs: the shop boards and awnings use their own sign atlas (5.3 sampled the wrong atlas, so boards showed stripes).
- Rooftops (HIGH and ULTRA): mumty stair rooms, water tanks (black, blue, white, concrete, some on steel stands), dish
  antennas, solar panels, washing lines, TV masts, tin shades, charpais and junk, AC units; calmer roof colours.
- Streets (HIGH and ULTRA): concrete poles with overhead wires, junction boxes and service drops to the buildings.
- Atmosphere: a stronger sun and a warmer, dustier haze by day.
- Honest status: Clifton streets, footprints and the real shop positions come from OSM; building heights are OSM levels
  where tagged, else estimated by area (Open Buildings v3 has outlines, no heights). Facade looks, rooftops and shop fronts
  are procedural, not photo-exact copies of the real buildings.

## Version 5.3 (real motion for people, smaller vehicle models, sharper shadows, Karachi rooftops, free)

- People move with real motion clips: the Quaternius Universal Animation Library 1 and 2 (CC0), retargeted offline onto our
  MakeHuman rig (`kdata/anim.js`, 19 clips, 20 fps, about 50 KB). Walk, jog and sprint blend on the same step phase by the
  real ground speed, so the feet keep pace; standing people idle, fold their arms, talk or take a phone call; seated people
  sit, chat and drink; drivers hold the wheel; fighters raise a guard and throw a jab or cross; a BEHOSH knockout is a real
  fall on the back and a real get-up; the player swims a front crawl and carries boxes in both hands. The rig gained 8 angles
  (pelvis tilt and roll, thigh spread, upper-arm twist, ankles) packed into one extra instance attribute.
- Far crowds (over 26 m, 40 m on HIGH/ULTRA, 14 m on LOW) keep the cheap code poses, which now also have hip sway, pelvis
  roll and heel-toe ankles. `?clips=0` in the URL turns the clips off for testing.
- Vehicle models are compressed with meshoptimizer's gltfpack (MIT, `EXT_meshopt_compression`, float data kept): the 12
  models went from 11.7 MB to 5.6 MB (the `kdata/rz` folder from 22 MB to 14 MB). The decoder (`vendor/meshopt_decoder.js`)
  is a plain script, so it loads from `file://` in the app.
- Cascaded sun shadows: HIGH adds one sharp 2048 cascade (18 m) near the camera over a wider 2048 sun map (110 m, was one
  4096 map over 80 m, so shadow memory halves); ULTRA has a near and a middle cascade over a 4096 sun map (160 m). LOW and
  MEDIUM keep the single map. One global lights-chunk patch picks the sharpest map per pixel, so every onBeforeCompile hook
  works as before.
- Karachi rooftops: stair rooms (mumty) with a door and sometimes a tank on top, dish antennas, solar panels on houses,
  washing lines with clothes, AC outdoor units; merged into each tile's props mesh, so no new draw calls.
- Kept: women and girls always in a dupatta or scarf, BEHOSH only and no blood, police never shoot, no guns at any masjid.

## Version 5.2 (fixes: bridges, air and boat controls, missions, parked cars, free)

- Flyovers and bridges: every vehicle (car, bike, rickshaw, bus, AI traffic) drives under every overpass. Low decks over a
  road are lifted to at least 6.6 m above it with smooth ramps, pillars are never placed on a road below, side walls only
  block at deck height, and bridges use plain concrete (no stretched shop and facade textures). Driving on top still works.
  Mission 1 (Chacha ko Saddar office pahunchao) is drivable end to end again, so missions 2 to 7 unlock one by one.
- Plane: starts with 60% auto-throttle, joystick up/down also sets throttle on the runway, lift-off at about 110 km/h with
  the joystick up. TEZ / AAHISTA / UPAR / NEECHE / UTRO work with touch (held buttons, multi-touch). Helicopter: hold UPAR
  (or push the joystick forward) to lift off. Boat: starts at 45% power, slides along the shore instead of sticking.
- New low-poly models: a Karachi launch (pointed bow, curved painted hull, plank deck, cabin with canopy, benches, tyre
  fenders, flag), a trainer plane (rounded body, canopy, dihedral wings, prop disc, green/white MUSHTARI livery) and a
  helicopter (rounded body, tail boom and rotor, skids, rotor blur).
- Pistol missions: the pistol is held in the right hand, FIRE locks on to the nearest target within about 26 m in a 35
  degree cone (red crosshair on the target); a hit target lies BEHOSH with dizzy stars (no blood). Police never shoot,
  no pistol near a masjid. Bank ka Daka: clearer hints, bigger pickup radius, gentler guards. The FIRE button fits on a
  412 px wide phone screen, and the ring timer no longer covers the MUSIC / AWAAZ buttons.
- Mission list: locked missions show a lock and "Pehle mission N poora karo", finished ones a tick and "Dobara khelo".
  Saves from 5.1 keep their progress (finished free missions are now saved too).
- Cars: the car you drive is about 45% faster (top speed about 110 to 185 km/h by class) with quicker pick-up, a little more
  grip, calmer steering at speed and the camera pulling back at speed. AI traffic keeps its old speeds.
- Any parked car anywhere on the map (Boat Basin food street, street kerbs, car parks) can be taken with GAARI; the GAARI
  button lights up when a car is in reach.
- Player face: the back of the head no longer shows a dark mask-like patch.

## Version 5.1 (new cars and landmarks, free)

- New car bodies (v3) for every car: Shaheen (family sedan), Raftaar (low fastback sedan), Badshah (crossover SUV),
  Dala (double-cabin pickup), Pahalwan (big 4x4 SUV), Chhotu (660cc city hatch), Bulbul (sporty hatch), Jeeta (mini
  loader) and the police Shaheen. Our own designs: no makes, badges or logos; plates read MUSHTARI.
- Every wheel now has a real black rubber tyre (sidewall, rounded shoulder, tread) around a smaller rim; proper wing
  mirrors; dark tinted side glass; clean wheel arches.
- Near cars use the full body; far traffic uses a light LOD body (about 5,000 triangles, one draw call).
- Traffic colours follow real Karachi streets: mostly white, silver, black and grey, some maroon and blue.
- Do Talwar rebuilt from the real monument: two tall white marble slabs, each with one curved sword-like outer edge,
  in a turquoise fountain pool inside a low pink-stone octagonal basin on a white platform.
- Teen Talwar rebuilt: three fluted white pillars (the middle one taller) with pointed tops and flared feet joined by
  pointed arches on one base; the old word plaques are gone.
- Bahadurabad Chowrangi: golden-yellow gateway with a flat roof edge and four slim corner minarets; warm gold at night.
- Airport terminal: the green canopy band and the roof bands are now blank (no letters).
- The minibus, rickshaw and bike are unchanged.

## Version 5.0 (graphics update, free)
- Sky and light: a new Karachi palette for the day cycle: a dusty, slightly milky day sky, a gold golden hour (no more pink
  and purple), a deep blue night. A new game starts in the warm late afternoon. Sun shadows, HDRI light, ACES tone mapping, bloom and the warm grade stay as in 4.3.
- Shops: every shop front in the facade atlas was redrawn: a shutter drum on top, half-raised shutters, shelves with rows of
  goods per kind of shop (general store, cloth house with hanging fabric, electronics, shoes, sweets, toys), a counter and one
  tube light; closed shops show ribbed painted shutters with a padlock. Shop names stay our own generic ones.
- Night: lit rooms now come in many lamp tones and never burn white; open shops glow with a dim warm light. Office glass
  is softer too.
- Do Talwar and Teen Talwar (our own models at their OpenStreetMap positions): flood-lit at night by ground lamps with faint
  light beams and pools of light; the islands are mowed grass with a low hedge ring, flower beds and, at Do Talwar, palms.
- People: 40 more people on the streets on MED and HIGH (LOW keeps the 4.3 numbers), and new walkers prefer market streets
  (Saddar, the old city, Tariq Road and PECHS) and main roads.
- ULTRA graphics (new, for flagship phones such as an S23 Ultra and strong PCs): up to 2x pixel ratio, 1.5x shadow area,
  a longer draw distance (tiles to 1200 m, far fog pushed out), denser grass and bushes, more street props, more people
  and a longer detailed-vehicle range. It is picked on a first run only when the phone has 8 GB+ memory, 8+ cores and a
  high-end GPU (Adreno 730 and up, Mali-G7xx / Immortalis, Xclipse, Apple, desktop GPUs); the graphics button now cycles
  LOW > MED > HIGH > ULTRA.
- Auto graphics: on a first run the game starts on ULTRA (flagships) or HIGH; ULTRA steps down to HIGH under ~27 fps, and
  HIGH steps down to MED (then LOW) if the phone stays under ~20 fps even at the lowest dynamic resolution, with a message.
  A choice in the menu is always kept.
- The menu shows "v5.0". All 4.3 gameplay (missions, swimming, boats, police boat, airport, shops, BEHOSH knockouts, masjid
  respect zones, OSM road names and credits) is unchanged.

## Version 4.3
- Cars: the Mushtari Racer car module (`cars.js`, Blender bodies in `carbodies.js`, extra models in `vehicles.js`) for
  traffic, parked cars and police, with our own invented names and plates.
- Airport: passengers with rolling cases and luggage trolleys at departures (on the deck) and arrivals (under it);
  taxis and cars stop at both kerbs on one-way loops, drop people off and pick them up.
- Airliners: the gates and a regular take-off from runway 07 use the "Baaz" airliner shell from Mushtari Flight
  (3D aircraft model by amvlab, CC BY 4.0, modified; `models/baaz.js`). LOW keeps the simple drawn airliner.
- Buildings: each building gets one of several facade looks (concrete sunshades over every floor, pilasters and floor
  bands, alternate painted floors, damp stains) and its own shade of paint, on top of the photo textures. LOW turns
  this off.
- Money and shops: notes on the street, a saved wallet and inventory (`localStorage`), road-side shops with KHAREEDO
  menus, the Rang wala paint shed, and the free-roam pistol (rules above).

## Version 4.2.1 (water fix)
- Cars, rickshaws and bikes stop at the water's edge (an invisible kerb along every quay and shore). If one still ends
  up in deep water: "Gaari paani mein gir gayi". You get out and swim, and the car comes back on the nearest road;
  the mission goes on.
- Mission and GPS routes use the main road network only (no straight lines over the harbour). Short trips on dry land
  go straight. If a target is across water, the GPS says to take a boat.
- MISSION panel: "PHANS GAYE?" puts you (and your car) on the nearest road.
- A POLICE patrol boat follows you on the water while the police are after you. It never shoots; if you stop next to
  it you are fined, as on land.

## People and vehicles
- People are made from the MakeHuman base mesh (CC0), with our own clothes and GPU skinning. Women and girls always wear
  a dupatta or chadar that covers the hair at the front, sides and back.
- Vehicles are generic shapes with no brands or badges: cars, a jeep, a pickup, vans, rickshaws, decorated buses, bikes,
  the plane, the helicopters and boats. The two moored cargo ships are generic too.
- Road traffic, parked cars, police pickups and the player's car use 12 original 3D models: small hatch, tall hatch,
  compact sedan, fast sedan, crossover SUV, large SUV, double-cab pickup, dala, minibus, rickshaw, motorbike and police
  pickup. They were made for this game by script, with invented plates and no real brands, badges or model copies.
  The W-11 style buses stay drawn in code. Each model has a detailed near version and a simple far version, spinning
  and steering wheels, and head, tail and siren lights.

## Graphics
- Quality LOW / MED / HIGH (button on the menu and in game). HIGH is the default on every device (phones get 2k shadows,
  no speed blur). HIGH adds half-resolution ambient occlusion, SMAA, two-level bloom and near ez-tree trees. The pixel ratio is
  capped at 1.5 and drops automatically (dynamic resolution, down to 62%) while the frame rate is under ~28 fps.
  LOW and MED stay as a fallback.
  - LOW: no shadows or post effects, short car detail range, no grass.
  - MED: shadows, bloom on neon at night, dusk god rays, light anti-aliasing, grass and bushes in parks.
  - HIGH: 1024 photo textures with roughness maps, larger shadow maps, more grass, longer detail range.
- Photo textures (asphalt, worn asphalt, footpath pavers, plaster, stained plaster, brick, sandstone, shutters, concrete,
  rusty roofs) are placed with world coordinates on roads, footpaths, walls and roofs.
- Photo sky light (HDRI) by day and at dusk; at night the reflections come from the game's own sky. ACES tone mapping.
- BARISH / SOOKHA button: monsoon rain with grey sky, wet roads and puddles.
- Trees and grass move in the wind. Smoke rises at BBQ, karahi and roll stalls. Dust trails behind fast vehicles.

## Files
- `index.html` = the game: three.js r128 plus everything drawn in code.
- `CREDITS.md` = all third-party data, code and assets with their licences.
- `kdata/g.js` = road network and coast.
- `cars.js`, `carbodies.js` (full v3 bodies), `carbodies-lod.js` (light LOD bodies), `vehicles.js` = Mushtari Racer car module, car bodies and extra vehicle models (v5.1). Sources: `promo/cars-v3/src`.
- `models/baaz.js` = the Baaz airliner shell (amvlab, CC BY 4.0, modified); `vendor/` = glTF loader and licence texts.
- `kdata/people.js` = body meshes.
- `kdata/t/*.js` = 1945 tiles of 1 km.
- `kdata/b/*.js` = 1617 tiles of building footprints from Google Open Buildings v3 (confidence 0.70 and up), only where OpenStreetMap has no building: exact outlines at 0.25 m, rectangles as oriented boxes (about 20 MB). Heights are estimated from footprint size and area type (the dataset has no heights). Near the player every footprint is extruded from its real outline; far away they are drawn as instanced boxes.
- `kdata/rz/*.js` = realism pack data, loaded after the game starts: `v_*.js` vehicle models (glTF), `t_low_*.js` and
  `t_hi_*.js` photo textures, `h_*_512.js` sky light (HDRI). They are plain scripts with data URLs, so they also work
  from file:// in the Android app.
- The Android build must copy `kdata/` (with `t/`, `b/` and `rz/`), `cars.js`, `carbodies.js`, `carbodies-lod.js`, `vehicles.js`, `models/`
  and `vendor/` next to `index.html` in the assets (`android/build_apk.sh` does this; without KEYSTORE it builds unsigned).
- Sound and music are made in the page with Web Audio.
- Third-party code and assets: three.js r128 with its GLTFLoader and RGBELoader (MIT licence, © 2010-2021 three.js
  authors, included in `index.html`). Textures and sky light (HDRI) are from Poly Haven (https://polyhaven.com), CC0 1.0
  (credits below).
- postprocessing v6.25.0 by Raoul van Rüschen (https://github.com/pmndrs/postprocessing), zlib licence, inlined in
  `index.html` (minified build, licence header kept); used for SMAA anti-aliasing on HIGH.
- ez-tree v1.1.0 by Daniel Greenheck (https://github.com/dgreenheck/ez-tree), MIT licence, generator code (enums, rng,
  branch, options, tree) inlined in `index.html`; its bark and leaf image files are not used (our own canvas leaf texture).
- Airliner shell: 3D aircraft model by amvlab (https://github.com/amvlab/aircraft-models), CC BY 4.0, modified
  (renamed "Baaz", repainted, re-oriented and scaled); licence text in `vendor/licenses/`.
- Everything else is original (sky, clouds, water, ambient occlusion, colour grade and dynamic resolution are our own code).
- Test hooks: `window.__frames`, `window.__test` (begin, eval, teleport, quality, startMission, skipCutscene,
  quitMission, enterNearest, exit, qlevel, rain).

## Credits: Poly Haven (CC0 1.0, public domain)
Textures (resized and repacked; plaster and shutter in greyscale):
- clean_asphalt "Clean Asphalt" by Dimitrios Savva
- asphalt_02 "Asphalt 02" by Rob Tuytel
- concrete_pavers "Concrete Pavers" by Amal Kumar
- brushed_concrete "Brushed Concrete" by Dario Barresi and Dimitrios Savva
- plaster_grey_04 "Plaster Grey 04" by Rob Tuytel
- concrete_wall_003 "Concrete Wall 003" by Dimitrios Savva and Rico Cilliers
- red_brick "Red Brick" by Rob Tuytel
- sandstone_blocks_08 "Sandstone Blocks 08" by Rob Tuytel
- painted_metal_shutter "Painted Metal Shutter" by Charlotte Baglioni, Rico Cilliers and Dario Barresi
- rusty_corrugated_iron "Rusty Corrugated Iron" by Charlotte Baglioni

HDRIs:
- abandoned_tank_farm_03 (day) by Sergej Majboroda
- cedar_bridge_sunset_2 (dusk) by Dario Barresi
- cobblestone_street_night (night) by Greg Zaal and Jenelle van Heerden
