# Mushtari Karachi (Mushtari Games)

Original 3D open-world city game in a Karachi-inspired city: walk around, take any car, rickshaw, bike or bus (the driver
gets out, shouts "Arre meri gaari!" and runs away), drive with arcade physics, and have cartoon fist fights (no blood, no
weapons, nobody is badly hurt: people fall, get up dizzy and run). Sea View beach with waves, camels and food stalls,
Teen Talwar Chowk roundabout, Faisal flyover, Saddar market, a mosque, a stadium ground, a park and a slow train. AI traffic
keeps left and stops at traffic lights. Day and evening light (street lights and windows glow at evening).
Mini-map, money counter, 10 gold Mushtari coins to collect, a bike parcel delivery with a timer, and a rickshaw race.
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
textures with normal maps, rounded cars with turning wheels and glowing head/tail lights, sun shadows that follow the
player, and a self-written post-processing pass (bloom, ACES filmic tone mapping, warm grade, vignette, speed blur).
People are friendly 3D cartoon characters (round shapes, big heads and eyes that blink, soft toon shading with a rim
light); women's dupatta covers the hair on all sides. Visible people are packed into shared instanced meshes every frame,
so people out of sight cost nothing.
HIGH/LOW switch on the menu and in the game (saved): LOW has no post-processing, no shadows and fewer clouds; weak phones
start on LOW automatically.

- `index.html` = the game, one file (three.js r128 from cdnjs, everything else is drawn in code: no images, no other libraries).
- Controls: phone = joystick left, PUNCH / KICK / JUMP / GAARI right, in a vehicle GAS / BRAKE / HAND brake / HORN,
  drag the right side to turn the camera (portrait and landscape). Computer = WASD or arrows, Space jump, J punch, K kick,
  F get in or out, Shift run or handbrake, H horn, mouse drag for the camera.
- Map: the city is NOT real map data. It is a hand-made, Karachi-inspired layout kept in one object `CITY`
  (`roads`, `roundabouts`, `buildings`, `parks`, `water`, `areas`) near the top of the script, and the whole world is
  built from that object. Real OpenStreetMap data converted to the same format can replace it later; if that is done, the
  credit "© OpenStreetMap contributors (ODbL)" must be shown in the game. No OSM data is used now.
- Android app: not built yet. It will be built separately as `Mushtari-Karachi.apk` (the menu's "Android app" link
  points to https://github.com/mushtari1/mushtari-videos/raw/main/games/mushtari-karachi/Mushtari-Karachi.apk, and the
  link is hidden inside the app).
- Test hooks for automated checks: `window.__frames`, `window.__state()` (includes `story` and `q`), `window.__test`
  (enterNearest, teleport, punch, ..., `startMission(n)`, `skipCutscene()`, `tapCutscene()`, `quality(high)`).
- Source is edited as one file; there is no build step.
