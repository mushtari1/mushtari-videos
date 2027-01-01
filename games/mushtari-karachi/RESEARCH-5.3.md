# Research for Mushtari Karachi 5.3 (and Flight / Jet Fighter): free, legal realism upgrades

Date: 2027-01-01. This is a research note only. No game code was changed and nothing big was downloaded.

## What the game already has (so none of it is suggested again)

The game already has:
- OSM roads, buildings, flyovers and names, plus Google Open Buildings.
- Poly Haven CC0 textures and HDRI.
- The MakeHuman CC0 people, with our own clothes and GPU skinning.
- The amvlab CC BY airliner.
- postprocessing SMAA and ez-tree.
- Our own script-made car bodies (v3, with LOD, tyres and clearcoat paint) and our own landmarks.
- InstancedMesh far buildings, auto graphics levels and dynamic resolution.

Facts found in the code:
- There is **no physics engine**. "ammo" in `index.html` is the pistol's rounds, not ammo.js. Car handling is our own arcade code.
- People are posed in code (`poseWalk`, `poseLoco`, `poseSit`, `poseAct`), not from motion-capture clips. This is the biggest realism gap on foot.
- `vendor/GLTFLoader.js` (r128) already supports `EXT_meshopt_compression`, `KHR_mesh_quantization` and `KHR_texture_basisu`.
  Compressed models and textures can be used **without upgrading three.js**.
- The Android app loads `file:///android_asset/index.html`. Chrome WebView will not load ES-module scripts from `file://`, so any
  ES-module-only library must be bundled into a plain script first (esbuild, MIT). The other way is to switch the app to
  `WebViewAssetLoader`.

Network note: quaternius.com and kenney.nl are blocked in this cloud session, and so are unpkg and the GitHub API. Facts about those
two sites come from search results and their OpenGameArt or itch.io mirrors. Check the licence text inside each zip before use.

## Ranked shortlist (top 12)

| # | Name and link | Licence (as the source states it) | What it gives us | Size | Phone notes | Credit line |
|---|---|---|---|---|---|---|
| 1 | Quaternius **Universal Animation Library** (1 and 2): https://quaternius.itch.io/universal-animation-library , https://quaternius.itch.io/universal-animation-library-2 | "Free to use in personal, educational and commercial projects (CC0 License)". The standard version is free; Pro and Source are paid extras. | 120+ (UAL1) and 130+ (UAL2) motion-captured-style clips on one humanoid rig: idle, walk, jog, sprint, jump, punch, kick, sit, fall, get-up and more (check the exact clip list in the zip). Retarget offline in Blender onto our MakeHuman rig, or use it with #2. | glTF zips, some tens of MB (not checked: site blocked). We ship only the ~15 clips we use, baked and quantized: about 0.3 to 1 MB. | Clips are cheap: keyframes only. Keep our GPU skinning. Sample at 15 to 20 fps and strip unused bones. | None needed (CC0). Nice to have: "Animations: Quaternius (CC0)". |
| 2 | Quaternius **Universal Base Characters**: https://quaternius.itch.io/universal-base-characters | "CC0". Free for personal, educational and commercial use. | 6 rigged bodies (Regular, Teen and Superhero; male and female), 20 hairstyles, on the same rig as #1, so no retargeting. | Standard zip 122 MB (too big to keep on disk: download, extract one body, delete). About 13k tris average. | Too heavy for crowds as shipped. Decimate to about 3-4k tris (near) and 800 (far) with gltfpack `-si`. Keep MakeHuman as the far LOD if needed. | None needed (CC0). |
| 3 | **meshoptimizer / gltfpack** by zeux: https://github.com/zeux/meshoptimizer (npm `meshoptimizer` 1.3.0, `gltfpack`) | "MIT" (npm licence field and repo) | Compresses every vehicle and people glTF (quantize plus meshopt). Lets the game load bigger, nicer models for the same memory. | Decoder 29 KB. gltfpack is an offline tool. | Decoding is very fast, even on a low-end phone. Our r128 GLTFLoader already has `setMeshoptDecoder`. | MIT notice for the decoder in `vendor/licenses/`. |
| 4 | **KTX2 / Basis Universal** textures (Binomial `basis_universal`, used through three r128 `KTX2Loader`): https://github.com/BinomialLLC/basis_universal | "Apache-2.0" | Photo textures stay compressed on the GPU (ETC2/ASTC). About 4-6x less texture memory than today's JPEG to RGBA data URLs. This frees room on 3-4 GB phones for 2k facades and asphalt. | Transcoder wasm plus js about 0.5-0.7 MB (check it when building). | The single best memory win for the Galaxy A05s class (Adreno 610). | Apache-2.0 NOTICE in `vendor/licenses/`. |
| 5 | three.js **CSM** (cascaded shadow maps), the r128 version in `examples/jsm/csm/` (or `three-csm` 4.2.1): https://github.com/mrdoob/three.js/tree/r128/examples/jsm/csm | "MIT" | Sharp shadows near the player and still shadows down the street. Today one 2k map covers everything. | About 35 KB of source (CSM.js plus CSMShader.js). | Each cascade is one more shadow pass: 2 cascades on HIGH, 3 on ULTRA, off on LOW and MED. Shadow casters must use the per-tile merged meshes. | MIT (three.js licence already shipped). |
| 6 | **ambientCG** PBR materials: https://ambientcg.com | "All ambientCG assets are provided under the Creative Commons CC0 1.0 Universal License" (docs.ambientcg.com/license) | More tileable sets Karachi needs: painted plaster, terrazzo, Jaali and breeze-block, tiles, cracked concrete, road markings and asphalt with lines, corrugated sheets, rust, sand. Mix them with our own window grids for facades. | 1k JPG sets about 1-3 MB each as the source. Shipped as KTX2 at 512/1024: about 0.2-0.6 MB each. | Same cost as today's Poly Haven sets. | None needed (CC0). We can add "ambientCG.com (CC0)" to CREDITS. |
| 7 | **recast-navigation-js** by Isaac Mason: https://github.com/isaac-mason/recast-navigation-js (npm `@recast-navigation/*` 0.44.0). It wraps recastnavigation (zlib). | "MIT" (and recastnavigation "zlib") | A navmesh per 1 km tile from the footpaths and crossings, plus a **Crowd** so walkers avoid each other, queue at crossings and flow round stalls. Tile cache obstacles cover parked cars. | `@recast-navigation/wasm` about 2 MB unpacked. ES modules only, so it must be bundled (esbuild). | Run the crowd only for the near ~40-80 agents at 10-15 Hz and keep far walkers on our path lines. Build navmeshes offline per tile so no work is done on the phone. | MIT and zlib notices. |
| 8 | **Jolt Physics JS**: https://github.com/jrouwe/JoltPhysics.js (npm `jolt-physics` 1.1.2) | "MIT" | A real `WheeledVehicleController`, `MotorcycleController` (for bikes and rickshaws), `CharacterVirtual`, and collisions with buildings and kerbs. All of these were checked in its `types.d.ts`. | The single-file `jolt-physics.wasm-compat.js` is 3.2 MB (wasm 2.0 MB). Use the non-multithread build: WebView threads need COOP/COEP. | Fine for 1 player car plus 10-20 nearby cars. Far AI traffic stays on our rail logic. | MIT notice. |
| 9 | **EOX Sentinel-2 cloudless 2016** (ground imagery for Flight, Fighter and the Karachi map view): https://cloudless.eox.at/documentation/license | "for the year 2016, EOxCloudless is licensed under the Creative Commons Attribution 4.0 International License". 2018-2025 are "CC BY-NC-SA 4.0", so **not allowed**. | 10 m true-colour ground for all of Karachi and Sindh: creeks, mangroves, fields and the real colour of the city from the air. | Karachi box about 60 x 45 km at z14 is about 570 tiles of 256 px, roughly 10-15 MB as JPEG and less as KTX2. | Stream it in 2048 px chunks and use it only from the air (it is blurry at street level). | "Sentinel-2 cloudless 2016 by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016 & 2017)", CC BY 4.0. |
| 10 | **ESA WorldCover 10 m** (land cover): https://esa-worldcover.org | CC BY 4.0 (per ESA; check the exact text when downloading) | Classes: built-up, trees, grass, crops, bare, water, **mangroves**. Drives ground shading, tree placement and mangrove areas in all three games. | Karachi crop about 1-3 MB as PNG. | One small lookup texture. | "© ESA WorldCover project / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium". |
| 11 | **Kenney Car Kit 2.0**: https://kenney-assets.itch.io/car-kit (mirror https://opengameart.org/content/car-kit) and **Quaternius LowPoly Cars**: https://opengameart.org/content/lowpoly-cars | Kenney: "Creative Commons CC0". Quaternius cars: CC0 on OpenGameArt. | 45 clean low-poly vehicles (sedan, taxi, police, van, truck, ambulance, fire truck, tractor, debris). **Stylised, not realistic**: use them only for wrecks, debris, far parked props or as shape references. | A few MB zip. | Very cheap (a few hundred tris). | None needed (CC0). |
| 12 | **Sketchbook** by swift502 (three.js third-person playground): https://github.com/swift502/Sketchbook | "MIT license". Archived in Oct 2024. | Reference code for car, plane and helicopter enter and exit, a third-person camera and a state machine with cannon.js. Learn from it; we already have most of this. | Repo only (do not ship). | n/a | Only if we copy code (MIT notice). |

Also checked and useful only as a reference: TNTGame by yomboprime (MIT, three.js vehicles demo), cannon-es 0.20.0 (MIT, 0.77 MB, RaycastVehicle,
weaker than Jolt) and Rapier `@dimforge/rapier3d-compat` 0.21.0 (Apache-2.0, a 4.3 MB single file with the wasm embedded,
`DynamicRayCastVehicleController`). Jolt is preferred because it is smaller in one file, has a motorcycle controller and is actively maintained.

### Realistic car models: an honest answer

There is **no free CC0 or CC-BY pack of realistic Karachi-type cars** (660cc hatch, Karachi-style sedans, Suzuki-style pickups,
W11 minibus, auto-rickshaw).
- No CC0 or CC-BY rickshaw or tuk-tuk was found at all. Every one found is paid (CGTrader, TurboSquid, Unity Store) or "Standard".
- Sketchfab has some CC-BY cars. They need a login to download, most are copies of real branded models (Corolla, Civic and so
  on), and a lot are 50k+ tris. Each one would need its licence checked, the branding removed and the mesh decimated.
- Our own v3 bodies (5.1) are already at the level of the free options.

The realism gain for cars comes from **materials and detail, not new meshes**: dirt and dust masks, number-plate and sticker decals,
rickshaw paint art, interior silhouettes behind the glass, headlight glass, and KTX2 paint-flake normal maps. Ship the meshes with
meshopt.

## Karachi 5.3 plan (biggest realism gain for least work, in order)

1. **Real motion clips for people (Quaternius UAL, CC0)**: 2-3 days, low-medium risk.
   - Retarget about 15 clips onto the MakeHuman rig in Blender (offline):
     - idle (2 kinds), walk, walk-with-bag, jog, run, sit, sit-and-eat
     - punch, kick, hit-react, fall, lie, get-up
     - driving
   - Use a sitting clip with the hands moved to the wheel if there is no driving clip.
   - Bake the clips into `kdata/people.js` as quantized tracks, then drive them with a THREE.AnimationMixer per near person or with our own
     GPU bone texture. Keep the procedural poses only for far LODs and special cases (swimming, aiming).
   - Keep: the MakeHuman bodies, our clothes, the dupatta and chadar rule, BEHOSH stars, crowd counts per quality level.

2. **Compression pipeline: meshopt models and KTX2 textures**: 1-2 days, low risk.
   - This is a one-off `tools/` script, shared with Flight and Fighter.
   - gltfpack on the `kdata/rz/v_*.js` vehicles, `carbodies.js` (4 MB) and the people meshes.
   - KTX2 (ETC1S for albedo, UASTC for normals) for all Poly Haven sets, and later for ambientCG.
   - Keep the data-URL script wrapping so `file://` still works.
   - Expected result: a smaller APK, faster start and much less GPU memory, which makes room for steps 3-5.

3. **Cascaded shadows (r128 CSM)**: 1 day, medium risk (shader hooks).
   - Use 2 cascades on HIGH and 3 on ULTRA. LOW and MED keep the current single map.
   - `csm.setupMaterial()` must run on every receiving material. Our 30 `onBeforeCompile` hooks need a check that they still chain.
   - Keep: the sun path, day-night palette and AO.

4. **Karachi facades and rooftops in one shader**: 2 days, low risk. This is shared with Flight and Fighter.
   - Window grid from the building height (3 m floors) and footprint edge length, drawn in the shader. Per-window random lamp tones at night.
   - Sunshades and grills come from the existing facade looks.
   - Instanced **rooftop clutter** that is typical of Karachi: water tanks (black and white plastic), stair room (mumty), parapet
     wall, dish antennas, solar panels, washing lines.
   - Almost no Karachi OSM building has `roof:shape`, and real Karachi roofs are flat, so this is the real look.
   - Add 4-6 ambientCG CC0 sets (painted plaster, tiles, breeze-block jaali, stained concrete) as KTX2.
   - Keep: the area-type height rules, colonial and glass looks, shop atlas and night lighting.

5. **Pedestrian crowd with recast-navigation (MIT)**: 2-3 days, medium risk (bundling and wasm in WebView).
   - Navmeshes are built offline per tile from the footpath, crossing and market polygons.
   - The live crowd runs only near the player.
   - People cross at zebras, avoid each other and stop at stalls.
   - Keep: the walker counts, the market-street bias and the fleeing logic (as crowd targets).

6. **Better car materials and decals**: 1-2 days, low risk.
   - A dust and dirt mask and rain wetness on paint.
   - Plates and stickers, and rickshaw and W11 truck-art style paint (our own art).
   - A dark interior silhouette, glass reflections from the HDRI, and brake-light bloom.
   - Keep: all 12 v3 bodies, names, LODs and colours.

7. **(Optional, 5.4) Jolt vehicle physics for the player car and bike**: 4-6 days, high risk.
   - Only the player vehicle and near cars. AI traffic stays on rails.
   - Collision uses per-tile merged building boxes and a road heightfield.
   - Only do this if the current arcade handling is a complaint, because the 5.2 handling was just tuned.

Total for steps 1-6: about 9-13 working days.

**Not in 5.3: upgrading three.js r128 to r17x/r188.** It is 2-4 days of work, the risk is high, and on low-end phones it gives little
visible gain. What breaks:
- No UMD `three.min.js` since r160, so we need to bundle.
- Colour management became the default (r152): 44 `sRGBEncoding` uses and 10 `outputEncoding` uses.
- Legacy lights were removed (r155), so every light intensity has to be retuned.
- Shader chunk names changed: `encodings_fragment` became `colorspace_fragment` (5 uses), and 30 `onBeforeCompile` hooks depend
  on chunk names.
- WebGL1 was dropped (r163). This one is fine for us.
- The gain would be BatchedMesh, better shadows and newer loaders. Do it later as its own version with a full test pass.

## The 10 repos from the user's screenshot

| # | Repo | Licence | Fits our three.js WebView APK? | What it would give us | Size |
|---|---|---|---|---|---|
| 1 | Voxel Tools (Zylann/godot_voxel) | MIT | **No.** It is a C++ module for Godot 4 and needs a custom Godot build. It makes voxel terrain (Minecraft or destructible ground), which is not what a real city map needs. | Nothing for our engine. | Large source repo plus a Godot build. |
| 2 | Jolt Physics (jrouwe/JoltPhysics), JS build JoltPhysics.js | MIT | **Maybe (later).** It works as WASM in WebView. It has WheeledVehicleController, MotorcycleController, TrackedVehicleController and CharacterVirtual (checked). Note that we do **not** use ammo.js: there is nothing to replace, only our arcade code. | Real suspension, collisions and bike physics for the player vehicle (plan step 7). | 3.2 MB single file (wasm-compat), or a 2.0 MB wasm plus 1 MB js. |
| 3 | Terrain3D (TokisanGames/Terrain3D) | MIT | **No.** It is a Godot 4 GDExtension only. Karachi is flat, and our terrain is fine. | Nothing for our engine. | n/a |
| 4 | Recast (recastnavigation), JS build recast-navigation-js | zlib / MIT | **Yes.** It is plan step 5. It is ES modules only, so it must be bundled for `file://`. | Navmesh and crowd for people on footpaths and crossings. | About 2 MB wasm. |
| 5 | Effekseer (EffekseerForWebGL) | MIT | **Maybe, low priority.** It has a three.js sample and wasm and asm.js builds, and it warns that old three.js `resetState` has a bug (we are on r128). Effects must be made in the Effekseer editor (desktop). Our smoke, dust and rain are already in code. | Nicer fire, splash and explosion effects. | Runtime about 1 MB (not checked). |
| 6 | ozz-animation | MIT | **No.** It is a C++ runtime. three.js already has AnimationMixer, and our GPU skinning is enough. | Nothing extra. | n/a |
| 7 | FastNoiseLite (JS port) | MIT | **Yes, already used** in Flight and Fighter (`vendor/FastNoiseLite.js`). It can also be used in Karachi for wall stains, road wear and cloud puffs. | Procedural noise textures made at load time. | 134 KB. |
| 8 | Material Maker (RodZill4) | MIT (app) | **Yes, as an offline tool only.** Textures we make with it are our own work. Good for Karachi facade, tile and jaali textures. It runs on a PC, not in the game. | Our own tileable PBR facades. | Desktop app (about 100 MB, not checked). |
| 9 | meshoptimizer (zeux) | MIT | **Yes, high value.** It is plan step 2. Our r128 GLTFLoader already supports it. | Smaller and faster models in all three games. | Decoder 29 KB. |
| 10 | Hazel (TheCherno) | Apache-2.0 | **No.** The README says it is "an early-stage ... engine for Windows" and a learning tool, and Android is "to come". | Nothing. | n/a |

Honest summary for the user: 4 of the 10 help us (meshoptimizer, Recast, Jolt later, FastNoiseLite which we already use). Material
Maker helps only as a PC tool. The other 5 are for Godot or C++ and cannot run in our game. "Downloading them all" would not improve
the game and would fill the disk (about 1.4 GB free).

## Flight + Jet Fighter upgrade plan

Both games run on the same Flight engine:
- three.js r128
- about 112k OSM footprints extruded
- 1 km tiles in `kdata/t/` (1945 tiles, 12 MB)
- SRTM terrarium terrain at 200 m (`kdata/dem.js`)
- pre-rendered day and night map textures (`kdata/maptex.js`, 2.3 MB)
- FastNoiseLite clouds

What makes the city look real from the air, in order:

1. **Ground imagery (the largest gain from the air)**:
   - Use EOX Sentinel-2 cloudless **2016** only (CC BY 4.0). 2018 and later are CC BY-NC-SA, which is not allowed.
   - Cover the Karachi box at z14 (about 8.6 m per pixel at 25 degrees N). That is about 570 tiles, roughly 10-15 MB.
   - Cover a wider lower-Sindh ring at z11-12 (about 2-4 MB).
   - Blend it with our OSM map texture: roads drawn sharp on top, and the night texture unchanged.
   - Fade to our procedural ground below about 300 m altitude, where 10 m pixels look blurry.
   - If the 2016 city is too old (new schemes like DHA City and Bahria Town): make our own cloud-free mosaic from raw
     **Copernicus Sentinel-2 L2A** (free, full and open). Read only the Karachi window of the COG files on AWS Open Data with
     GDAL range reads, about 30-60 MB, then delete. Credit: "Contains modified Copernicus Sentinel data 2025".
   - **Landsat** (USGS, public domain, 30 m, 15 m pan-sharpened) and **NASA Blue Marble** (public domain, 500 m) are fine for the
     far ring and the Pakistan map.
   - **Not allowed**: Esri World Imagery, Google, Bing and Mapbox satellite layers, and EOX 2018+. Google Photorealistic 3D Tiles
     policy forbids "offline use" and caching. Cesium ion's Google and Bing layers have the same terms.
   - The downloads need these hosts allowed in the session network: tiles.maps.eox.at, or the Copernicus or AWS hosts.
2. **Land cover and water**:
   - ESA WorldCover (CC BY 4.0) gives mangrove, water, bare and built masks, so we can draw:
     - mangroves along the creeks and Korangi
     - sandy Clifton and Sea View beaches
     - the dry Lyari and Malir river beds
   - Shoreline foam from a signed-distance texture baked offline from the OSM coastline.
   - Keep the existing water shader (reflections, glitter).
3. **Facades, windows and roofs**:
   - Reuse the shared facade and window shader from Karachi plan step 4: floors from height, windows from edge length, and per-window
     lamp tones at night.
   - This replaces flat canvas facades on the 112k buildings with zero new textures.
   - Roofs:
     - Karachi roofs are flat, so the real look is parapets and water tanks (instanced, near tiles only), not OSM roof shapes.
     - Use OSM `roof:shape` where it exists (rare).
     - Give roofs a per-building random tone from grey, white-washed and rust.
4. **Landmarks**: export the Karachi game's own models to glTF once (meshopt) and load them in Flight and Fighter:
   - Mazar-e-Quaid, Frere Hall, Empress Market, Mohatta Palace, Merewether Tower, Teen Talwar, Do Talwar, Masjid-e-Tooba
   - Bahadurabad gate, the port cranes and the Clifton towers

   These are our own models, so there is no licence issue. From the air these are what people recognise.
5. **LOD and instancing**:
   - Three rings:
     - near tiles: full extrusions with the window shader
     - mid tiles: merged boxes with a window texture atlas
     - far: `blocks.js`
   - Instanced rooftop clutter only in the near ring.
   - Use meshopt-compressed tile geometry so more tiles fit in memory.
6. **Sharper terrain**: keep SRTM (public domain).
   - Near Karachi, rebake it at 30-60 m (terrarium z12 around the city) for the Kirthar hills, the Manghopir ridges and the coast
     cliffs at Cape Monze, about 1-2 MB.
   - Keep 200 m elsewhere.
   - The Copernicus GLO-30 DEM has its own licence with "all rights reserved" wording, so do not use it.
7. **Jinnah International Airport, made real from OSM `aeroway`**:
   - The taxiway centre lines with `width` and the apron polygons.
   - The `terminal` footprint with its real shape, and the `gate`, `jet_bridge` and `parking_position` nodes with parked Baaz airliners.
   - The `holding_position` lines.
   - A control tower model (our own).
   - Taxiway edge lights (blue) and centre lights (green).
   - Share this with the Karachi game, which already has an airport.

**Shared once, used in all three games**:
- the compression tools (gltfpack and KTX2)
- the facade, window and rooftop shader and generator
- the landmark glTF exports
- the ground imagery and land-cover tiles (Karachi uses them for the map view and the far ground)
- the airport `aeroway` import
- the CSM shadow setup (Flight near the ground only)

**Performance budget (Galaxy A05s class: Snapdragon 680 / Adreno 610, 4-6 GB RAM, 1080 x 2400)**:
- Target 30 fps, at a 0.6-0.75 render scale of 1080p with the dynamic resolution we already have.
- At most about 150-250 draw calls and about 300-500k visible triangles.
- Texture memory 150 MB or less (only possible with KTX2), and a JS heap of 300 MB or less.
- 1 shadow map of 1024-2048 on phones (CSM only on HIGH and ULTRA).
- Ground imagery as 2048 px chunks, at most about 9 resident.

**Time for Flight and Fighter**: about 6-9 days in total. The shared pieces are built once and the second game costs about 1 extra day.

## Godot 4 instead of three.js: honest trade-off

- Godot 4 (MIT) can export to Android. The Truck Town demo is MIT (Godot asset library) with VehicleBody3D.
- The APK base is about 20-40 MB. The export templates (all platforms in one `.tpz`) are roughly 1 GB. I could not check the exact
  size, but it is too big for the 1.4 GB of free disk together with the Android SDK and the project.
- Porting means rewriting the whole game (about 2 MB of JS with streaming, missions, shops, boats, planes and police) in GDScript.
  That is months of work.
- On an Adreno 610 the Godot Mobile or Compatibility renderer looks about the same as WebGL2. The realism gain on the target phones
  is small.
- **Verdict: not worth it.** Stay on three.js and spend the time on the plan above.

## What is NOT possible for free and legally (to tell the user honestly)

- No free realistic 3D cars that look exactly like Pakistani makes (Mehran, Alto, Corolla, Civic, Hilux style and so on). Real
  brand shapes, names and logos are not allowed. We keep our own look-alike generic designs.
- No free CC0 or CC-BY auto-rickshaw or W11 bus models exist. We keep and improve our own.
- Mixamo animations and characters, Unity Asset Store, Unreal Marketplace and Sketchfab "Standard" models cannot be used, and
  nothing from GTA or other games.
- Google Earth, Google Maps, Google Photorealistic 3D Tiles, Bing and Esri imagery are online-only and no-offline under their terms,
  so they cannot go inside the APK.
- Sentinel-2 cloudless 2018-2025 (EOX) is non-commercial only. Only the 2016 version, or our own mosaic from raw Copernicus data,
  is allowed.
- Photo-scanned real buildings (Mazar-e-Quaid, Frere Hall and so on) do not exist as free open 3D files. Landmarks stay our own
  models.
- "Unreal or Unity-level" graphics on a Samsung A05s are not possible in any engine. The goal is the best look at 30 fps.
- The Godot, C++ and voxel repos from the screenshot (Voxel Tools, Terrain3D, ozz-animation, Hazel) cannot run inside this game.

## Sources

- Quaternius UAL: https://quaternius.itch.io/universal-animation-library , https://opengameart.org/content/universal-animation-library
- Quaternius Universal Base Characters: https://quaternius.itch.io/universal-base-characters
- Kenney Car Kit: https://kenney-assets.itch.io/car-kit , https://opengameart.org/content/car-kit
- Quaternius LowPoly Cars: https://opengameart.org/content/lowpoly-cars
- three.js CSM docs: https://threejs.org/docs/pages/CSM.html ; three-csm: https://github.com/vtHawk/three-csm
- Rapier vehicle controller: https://rapier.rs/javascript3d/classes/DynamicRayCastVehicleController.html
- JoltPhysics.js: https://github.com/jrouwe/JoltPhysics.js
- recast-navigation-js: https://github.com/isaac-mason/recast-navigation-js
- meshoptimizer: https://github.com/zeux/meshoptimizer
- EffekseerForWebGL: https://github.com/effekseer/EffekseerForWebGL
- Terrain3D: https://github.com/TokisanGames/Terrain3D ; godot_voxel: https://github.com/Zylann/godot_voxel
- Material Maker: https://github.com/RodZill4/material-maker ; Hazel: https://github.com/TheCherno/Hazel
- Sketchbook: https://github.com/swift502/Sketchbook ; TNTGame: https://github.com/yomboprime/TNTGame
- ambientCG licence: https://docs.ambientcg.com/license
- EOX cloudless licence: https://cloudless.eox.at/documentation/license
- Google Map Tiles API policies: https://developers.google.com/maps/documentation/tile/policies
- OSM2World: https://wiki.openstreetmap.org/wiki/OSM2World (LGPL, offline use only, glTF output; little gain, since Karachi has few roof tags)
- Overture buildings licence: https://docs.overturemaps.org/attribution (ODbL; merges OSM, Microsoft and Google footprints we mostly already have)
- Godot Android export: https://docs.godotengine.org/en/4.4/tutorials/export/exporting_for_android.html ; Truck Town: https://godotengine.org/asset-library/asset/2752
- npm registry data (versions, licences, sizes) for three, cannon-es, @dimforge/rapier3d-compat, three-csm, 3d-tiles-renderer,
  @takram/three-atmosphere (MIT, 37 MB, too heavy for low-end), jolt-physics, @recast-navigation/*, meshoptimizer and fastnoise-lite.
