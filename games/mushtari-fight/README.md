# Mushtari Fight (Mushtari Games)

Original 3D jet game: fly a fighter jet through a winding mountain canyon, shoot down red enemy jets (they fire back),
pass through gold rings, avoid cliffs and water. Round joystick bottom-left, FIRE and BOOST buttons, original music made
in the page with Web Audio (no songs or files of anyone else).

- `index.html` = the game (three.js r128 from cdnjs). Claude artifact "Mushtari Fight".
- `Mushtari-Fight.apk` = Android app (full-screen WebView, works offline with its own `android/three.min.js`, MIT licence).
  Package `com.mushtari.fight`, v1.0 (versionCode 1), signed with the same key as Ali ka Quiz.
  Download link: https://github.com/mushtari1/mushtari-videos/raw/main/games/mushtari-fight/Mushtari-Fight.apk
- `android/` = app source + `build_apk.sh`. The signing key is NOT in git (this repo is public). Every update must be signed
  with the same key and raise versionCode, else phones refuse it as an update.
