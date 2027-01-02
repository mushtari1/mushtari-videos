#!/bin/bash
# Builds Mushtari-Flight.apk from ../index.html (no Gradle). The web page loads three.js from cdnjs; the app gets its own
# copy (three.min.js r128, MIT licence) so it works offline. Needs Android SDK build-tools 34 + platform 34 in $SDK,
# and the signing key (NOT in git): KEYSTORE=<path to mushtari-apps.jks> KSP=<its password>. Raise versionCode for every update.
set -e; SDK=${SDK:-/opt/android-sdk}; BT=$SDK/build-tools/34.0.0; JAR=$SDK/platforms/android-34/android.jar
cd "$(dirname "$0")"; rm -rf build; mkdir -p build/classes build/assets
sed 's#https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js#three.min.js#' ../index.html > build/assets/index.html
grep -q 'src="three.min.js"' build/assets/index.html; cp three.min.js build/assets/
mkdir -p build/assets/vendor && cp ../vendor/FastNoiseLite.js build/assets/vendor/ && cp ../vendor/postprocessing-smaa.js build/assets/vendor/   # FastNoiseLite (MIT) for terrain / cloud / water noise
cp -r ../kdata build/assets/kdata   # Karachi map data (OpenStreetMap, ODbL) + terrain / map textures: plain .js files, offline
test -f build/assets/kdata/dem.js && test -f build/assets/kdata/maptex.js && test -d build/assets/kdata/t && test -f build/assets/kdata/ground.js && test -f build/assets/kdata/obidx.js && test -d build/assets/kdata/b   # v2.4: baked ground + Google Open Buildings (CC BY 4.0)
mkdir -p build/assets/brand && cp ../brand/logo.svg build/assets/brand/   # menu logo
cp -r ../models build/assets/models && test -f build/assets/models/baaz.js   # Baaz / Koonj / Uqaab 3D models (amvlab, CC BY 4.0, repainted)
cp -r ../vendor/licenses build/assets/vendor/licenses
$BT/aapt2 compile --dir res -o build/res.zip
$BT/aapt2 link -o build/base.apk -I $JAR --manifest AndroidManifest.xml -A build/assets build/res.zip --java build/gen
javac -source 8 -target 8 -bootclasspath $JAR -classpath $JAR -d build/classes $(find src build/gen -name "*.java")
$BT/d8 --release --min-api 21 --lib $JAR --output build $(find build/classes -name "*.class")
cp build/base.apk build/unsigned.apk; (cd build && zip -q -j unsigned.apk classes.dex)
$BT/zipalign -f -p 4 build/unsigned.apk build/aligned.apk
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias mushtari --ks-pass env:KSP --key-pass env:KSP --out ../Mushtari-Flight.apk build/aligned.apk
rm -rf build; echo "OK ../Mushtari-Flight.apk"
