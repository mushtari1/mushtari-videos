# Mushtari Trader: Play Store app

A Trusted Web Activity (TWA): the app opens https://mushtaritrader.com full screen, without a browser bar. When the website changes, the app shows the change at once; a new app build is only needed for a new icon, name or Android version.

- Package: `com.mushtaritrader.app`, version 1.0 (versionCode 1), minSdk 21, targetSdk 36.
- `release/Mushtari-Trader-1.0.aab`: upload this to Google Play Console.
- `release/Mushtari-Trader-1.0.apk`: same app for testing on a phone.
- Digital Asset Links: https://mushtaritrader.com/.well-known/assetlinks.json (in the mushtaritrader repo). After the first upload, add Play Console's "App signing key certificate" SHA-256 to that file, or the app will show a browser bar for people who install from Play.
- Privacy policy: https://mushtaritrader.com/privacy.html

Build (the upload key is NOT in git):

    UPLOAD_KEYSTORE=/path/trader-upload.jks KSP=<password> gradle bundleRelease assembleRelease
