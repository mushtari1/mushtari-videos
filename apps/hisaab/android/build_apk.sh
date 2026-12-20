#!/bin/bash
# Builds Mushtari-Accounts.apk from ../web/index.html (no Gradle). Needs Android SDK build-tools 36 + platform 34 in $SDK,
# and the signing key (NOT in git): KEYSTORE=<path to mushtari-apps.jks> KSP=<its password>. Raise versionCode for every update.
set -e; SDK=${SDK:-/opt/android-sdk}; BT=${BT:-$SDK/build-tools/36.0.0}; JAR=$SDK/platforms/android-34/android.jar
cd "$(dirname "$0")"; rm -rf build; mkdir -p build/classes build/assets; cp ../web/index.html ../web/icon-192.png build/assets/
# the app checks mushtaritrader.com/accounts/version.json and shows "Naya update" when its code is higher than this APK's
CODE=$(grep -o 'versionCode="[0-9]*"' AndroidManifest.xml | grep -o '[0-9]*'); sed -i "s/const APP_CODE=0;/const APP_CODE=$CODE;/" build/assets/index.html
grep -q "const APP_CODE=$CODE;" build/assets/index.html || { echo "APP_CODE not set"; exit 1; }
$BT/aapt2 compile --dir res -o build/res.zip
$BT/aapt2 link -o build/base.apk -I $JAR --manifest AndroidManifest.xml -A build/assets build/res.zip --java build/gen
javac -source 8 -target 8 -bootclasspath $JAR -classpath $JAR -d build/classes $(find src build/gen -name "*.java")
$BT/d8 --release --min-api 21 --lib $JAR --output build $(find build/classes -name "*.class")
cp build/base.apk build/unsigned.apk; (cd build && zip -q -j unsigned.apk classes.dex)
$BT/zipalign -f -p 4 build/unsigned.apk build/aligned.apk
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias mushtari --ks-pass env:KSP --key-pass env:KSP --out ../Mushtari-Accounts.apk build/aligned.apk
rm -rf build; echo "OK ../Mushtari-Accounts.apk"
