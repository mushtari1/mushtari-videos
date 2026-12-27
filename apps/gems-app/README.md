# Mushtari Gems: Android app

A Trusted Web Activity (TWA): the app opens https://mushtarigemjewller.com full screen, without a browser bar. When the website changes, the app shows the change at once; a new build is only needed for a new icon, name or Android version.

- Package: `com.mushtarigems.app`, version 1.0 (versionCode 1), minSdk 21, targetSdk 36.
- `release/Mushtari-Gems-1.0.apk`: downloaded by the website's "App Install" button on Android when Chrome has no install prompt.
- Signed with `mushtari-apps.jks` (alias `mushtari`), the key of the other sideloaded Mushtari apps. Key and password are NOT in git.
- Digital Asset Links: https://mushtarigemjewller.com/.well-known/assetlinks.json (Mushtari-gemstone repo, needs `.nojekyll`).

Build:

    UPLOAD_KEYSTORE=/path/mushtari-apps.jks KSP=<password> gradle assembleRelease
