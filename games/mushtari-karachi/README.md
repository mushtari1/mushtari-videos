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

## Files
- `index.html` = the game: three.js r128 plus everything drawn in code.
- `kdata/g.js` = road network and coast.
- `kdata/people.js` = body meshes.
- `kdata/t/*.js` = 1945 tiles of 1 km.
- The Android build must copy `kdata/` (with `t/`) next to `index.html` in the assets.
- Sound and music are made in the page with Web Audio.
- No code or assets from other repositories are used.
- Test hooks: `window.__frames`, `window.__test` (begin, eval, teleport, quality, startMission, skipCutscene,
  quitMission, enterNearest, exit).
