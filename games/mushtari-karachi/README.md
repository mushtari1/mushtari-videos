# Mushtari Karachi (Mushtari Games), version 5

An original 3D open-world city game set on Karachi's real map. The streets, buildings, coast, parks, railway, flyovers
and place names come from OpenStreetMap. The map is streamed in 1 km tiles around the player.

What you can do:
- Walk, run and jump. Take any car, rickshaw, bike or bus (the driver gets out and runs away). Fist fights use PUNCH
  and KICK; people fall, get up dizzy and run, and nobody is killed.
- Fly the plane from Jinnah Airport (the "Airport jao" button on the full map). Fly the helicopters.
- Drive the wooden launch from Keamari Jetty to Manora and back.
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
The pistol exists only inside these missions and is taken back afterwards. Free roam is fists only.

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
- `kdata/g.js` = road network and coast.
- `kdata/people.js` = body meshes.
- `kdata/t/*.js` = 1945 tiles of 1 km.
- `kdata/b/*.js` = 1617 tiles of building footprints from Google Open Buildings v3 (confidence 0.70 and up), only where OpenStreetMap has no building: exact outlines at 0.25 m, rectangles as oriented boxes (about 20 MB). Heights are estimated from footprint size and area type (the dataset has no heights). Near the player every footprint is extruded from its real outline; far away they are drawn as instanced boxes.
- `kdata/rz/*.js` = realism pack data, loaded after the game starts: `v_*.js` vehicle models (glTF), `t_low_*.js` and
  `t_hi_*.js` photo textures, `h_*_512.js` sky light (HDRI). They are plain scripts with data URLs, so they also work
  from file:// in the Android app.
- The Android build must copy `kdata/` (with `t/`, `b/` and `rz/`) next to `index.html` in the assets.
- Sound and music are made in the page with Web Audio.
- Third-party code and assets: three.js r128 with its GLTFLoader and RGBELoader (MIT licence, © 2010-2021 three.js
  authors, included in `index.html`). Textures and sky light (HDRI) are from Poly Haven (https://polyhaven.com), CC0 1.0
  (credits below).
- postprocessing v6.25.0 by Raoul van Rüschen (https://github.com/pmndrs/postprocessing), zlib licence, inlined in
  `index.html` (minified build, licence header kept); used for SMAA anti-aliasing on HIGH.
- ez-tree v1.1.0 by Daniel Greenheck (https://github.com/dgreenheck/ez-tree), MIT licence, generator code (enums, rng,
  branch, options, tree) inlined in `index.html`; its bark and leaf image files are not used (our own canvas leaf texture).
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
