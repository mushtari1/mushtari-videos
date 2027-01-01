#!/bin/bash
# Builds Super-Mushtari.apk from ../index.html (no Gradle, no libraries: the game is one HTML file with code-drawn art).
# Needs Android SDK build-tools 34 + platform 34 in $SDK, and the signing key (NOT in git): KEYSTORE=<path to mushtari-apps.jks>
# KSP=<its password>. Raise versionCode in AndroidManifest.xml for every update.
# Without KEYSTORE it stops after zipalign and writes ../Super-Mushtari-unsigned.apk (for testing only).
set -e; SDK=${SDK:-/opt/android-sdk}; BT=$SDK/build-tools/34.0.0; JAR=$SDK/platforms/android-34/android.jar
cd "$(dirname "$0")"; rm -rf build; mkdir -p build/classes build/assets
cp ../index.html build/assets/index.html
$BT/aapt2 compile --dir res -o build/res.zip
$BT/aapt2 link -o build/base.apk -I $JAR --manifest AndroidManifest.xml -A build/assets build/res.zip --java build/gen
javac -source 8 -target 8 -bootclasspath $JAR -classpath $JAR -d build/classes $(find src build/gen -name "*.java")
$BT/d8 --release --min-api 21 --lib $JAR --output build $(find build/classes -name "*.class")
cp build/base.apk build/unsigned.apk; (cd build && zip -q -j unsigned.apk classes.dex)
$BT/zipalign -f -p 4 build/unsigned.apk build/aligned.apk
if [ -z "$KEYSTORE" ]; then cp build/aligned.apk ../Super-Mushtari-unsigned.apk; rm -rf build; echo "OK ../Super-Mushtari-unsigned.apk (UNSIGNED: set KEYSTORE and KSP to sign)"; exit 0; fi
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias mushtari --ks-pass env:KSP --key-pass env:KSP --out ../Super-Mushtari.apk build/aligned.apk
rm -rf build; echo "OK ../Super-Mushtari.apk"
