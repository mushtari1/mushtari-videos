#!/bin/bash
# Builds Mushtari-Karachi.apk from ../index.html (no Gradle). The web page loads three.js from cdnjs; the app gets its own
# copy (three.min.js r128, MIT licence) so it works offline. Needs Android SDK build-tools 34 + platform 34 in $SDK,
# and the signing key (NOT in git): KEYSTORE=<path to mushtari-apps.jks> KSP=<its password>. Raise versionCode for every update.
# Without KEYSTORE it stops after zipalign and writes ../Mushtari-Karachi-unsigned.apk (for testing only).
set -e; SDK=${SDK:-/opt/android-sdk}; BT=$SDK/build-tools/34.0.0; JAR=$SDK/platforms/android-34/android.jar
cd "$(dirname "$0")"; rm -rf build; mkdir -p build/classes build/assets
sed 's#https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js#three.min.js#' ../index.html > build/assets/index.html
grep -q 'src="three.min.js"' build/assets/index.html; cp three.min.js build/assets/; cp -r ../kdata build/assets/
# v4.3: Racer car module and bodies, extra vehicle models, the Baaz airliner shell, the glTF loader and their licences
cp ../cars.js ../carbodies.js ../carbodies-lod.js ../vehicles.js build/assets/; cp -r ../models ../vendor build/assets/
$BT/aapt2 compile --dir res -o build/res.zip
$BT/aapt2 link -o build/base.apk -I $JAR --manifest AndroidManifest.xml -A build/assets build/res.zip --java build/gen
javac -source 8 -target 8 -bootclasspath $JAR -classpath $JAR -d build/classes $(find src build/gen -name "*.java")
$BT/d8 --release --min-api 21 --lib $JAR --output build $(find build/classes -name "*.class")
cp build/base.apk build/unsigned.apk; (cd build && zip -q -j unsigned.apk classes.dex)
$BT/zipalign -f -p 4 build/unsigned.apk build/aligned.apk
if [ -z "$KEYSTORE" ]; then cp build/aligned.apk ../Mushtari-Karachi-unsigned.apk; rm -rf build; echo "OK ../Mushtari-Karachi-unsigned.apk (UNSIGNED: set KEYSTORE and KSP to sign)"; exit 0; fi
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias mushtari --ks-pass env:KSP --key-pass env:KSP --out ../Mushtari-Karachi.apk build/aligned.apk
rm -rf build; echo "OK ../Mushtari-Karachi.apk"
