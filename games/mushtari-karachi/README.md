# Mushtari Karachi (Mushtari Games)

Original 3D open-world city game set on Karachi's real road map: walk around, take any car, rickshaw, bike or bus (the driver
gets out, shouts "Arre meri gaari!" and runs away), drive with arcade physics, and have cartoon fist fights (no blood, no
weapons, nobody is badly hurt: people fall, get up dizzy and run). The main roads follow the real city (Shahrah-e-Faisal,
M.A. Jinnah Road, Tariq Road, Saddar, Lyari, Clifton, DHA, Gulshan, Korangi, towards the airport) with Sea View beach (waves,
camels, food stalls), Teen Talwar and Gol Chakkar roundabouts, a flyover, the Bandargah port, a mosque, a stadium ground, a
park and a slow train. AI traffic keeps left, follows the real roads and stops at traffic lights. Day and evening light (street lights and windows glow at evening).
Mini-map (tap it for the full-screen map of the whole city: drag / pinch or +/- to zoom, the game pauses while it is
open), money counter, 10 gold Mushtari coins to collect, a bike parcel delivery with a timer, and a rickshaw race.
Original sound and music made in the page with Web Audio (no songs or recordings of anyone else).

Story mode ("Kahani mode", 6 missions, all original): Faraz arrives at the Bandargah port to work for his uncle Chacha
Rafiq's small company "Rafiq Transport" in Saddar. His friend Bilal drives a rickshaw; the rival is Ghaffar Seth's
"Neela gang" and his strongman Zorawar Pehlwan. Missions: 1 pick up Chacha at the port and drive him to the office,
2 timed delivery to Tariq Road (cargo breaks if you crash too much), 3 bike chase after a bag thief, 4 rickshaw race against
Kaloo, 5 escape three gang cars, 6 fist fight with Zorawar on Sea View beach (fists only). Cutscenes have letterbox bars,
camera shots between the characters and Roman Urdu subtitles (tap = next line, Skip button). Pink beam + pink map line =
story target; the MISSION button opens the mission list. Story progress is saved with the money.

Graphics: gradient sky with sun and haze matched to the fog, drifting clouds, wave-shader sea (fresnel sky reflection,
sun glitter, shore foam), PBR materials with an environment map made from the sky, procedural asphalt/plaster/paver
textures with normal maps, sun shadows that follow the player, and a self-written post-processing pass (bloom, ACES filmic tone mapping, warm grade, vignette, speed blur).
Cars look realistic (people stay cartoon): generic body shapes lofted from cross-sections (sloped bonnet and windscreen,
wheel arches, bumpers, tinted glass, side mirrors, head/tail lights, chrome or black trim), glossy clear-coat paint with
sky reflections, wheels with tyres and alloy rims. 12 vehicle types, no brands, logos or badges: Sedan, Lambi Sedan (long
luxury sedan), Peeli Taxi, Hatchback, Chhoti Gaari, Jeep (SUV), Pickup Dala, Sports Gaari, Van, Rickshaw, two buses and the
motorcycle; each drives a little differently. Traffic uses the same models in many colours; visible vehicles are packed
into shared instanced meshes every frame.
People are friendly 3D cartoon characters (big heads and eyes that blink, soft toon shading with a rim light) with fuller
bodies: shaped torso, sleeves with elbows, mitten hands with fingers, shalwar with folds, shoes; women's dupatta covers the
hair on all sides. Visible people are packed into shared instanced meshes every frame,
so people out of sight cost nothing.
HIGH/LOW switch on the menu and in the game (saved): LOW has no post-processing, no shadows, fewer clouds, simpler car
paint, fewer segments on people and fewer back-row buildings; weak phones
start on LOW automatically.

- `index.html` = the game, one file (three.js r128 from cdnjs, everything else is drawn in code: no images, no other libraries).
- Controls: phone = joystick left, PUNCH / KICK / JUMP / GAARI right, in a vehicle GAS / BRAKE / HAND brake / HORN,
  drag the right side to turn the camera (portrait and landscape). Computer = WASD or arrows, Space jump, J punch, K kick,
  F get in or out, Shift run or handbrake, H horn, mouse drag for the camera.
- Map: the roads, coastline and place names come from OpenStreetMap, © OpenStreetMap contributors, licensed under the
  ODbL (https://www.openstreetmap.org/copyright). The credit is shown on the start menu and on the full-screen map.
  Motorway/trunk/primary/secondary roads around Karachi were downloaded once from the Overpass API, then converted offline:
  rotated so the coast runs east-west, scaled down (about 1 : 6) to a playable size, twin carriageways and dense streets
  merged, lines simplified, crossings joined into junctions, and a smooth coast road added along the Clifton / Sea View
  shore. The result is the `CITY` object near the top of the script (`roads`, `roundabouts`, `areas`, `zones`, `special`,
  `water`); buildings, trees, traffic and people are generated from it in the page. Building shapes are not from OSM.
- Android app: built separately as `Mushtari-Karachi.apk` (the menu's "Android app" link
  points to https://github.com/mushtari1/mushtari-videos/raw/main/games/mushtari-karachi/Mushtari-Karachi.apk, and the
  link is hidden inside the app).
- Test hooks for automated checks: `window.__frames`, `window.__state()` (includes `story` and `q`), `window.__test`
  (enterNearest, teleport, punch, ..., `startMission(n)`, `skipCutscene()`, `tapCutscene()`, `quality(high)`, `mapOpen()`, `mapClose()`, `mapZoom(f, x, y)`,
  `info()`).
- Source is edited as one file; there is no build step.
