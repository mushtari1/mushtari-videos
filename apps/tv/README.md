# Mushtari TV

Live news, Makkah/Madinah live, Islamic films and Turkish Islamic-history dramas (Urdu), Pakistani and old Indian dramas, Pakistani, Bollywood and Hollywood films. **Only from the official YouTube channels of their owners** (HUM TV, ARY Digital, Har Pal Geo, StarPlus, StarPlus Classics, ARY Films, Rajshri, Shemaroo, Ultra, Goldmines, FilmRise, Popcornflix, Salam Media, tabii Urdu, Kurulus Osman Urdu by atv, the news channels themselves). No pirated streams, no IPTV, nothing copied or re-hosted: every video plays in YouTube's own embedded player, and a video whose owner allows only YouTube opens in the YouTube app.

- Web: https://mushtaritrader.com/tv/ (repo mushtaritrader, folder `tv/`). `tv/catalog.json` is the channel list.
- Android APK (phone + Android TV, package `com.mushtari.tv`): `Mushtari-TV.apk`. The app opens https://mushtaritrader.com/tv/?app=1, so a catalog change reaches every phone and TV without a new APK.
- Download link: https://raw.githubusercontent.com/mushtari1/mushtari-videos/main/apps/tv/Mushtari-TV.apk (mushtaritrader.com home banner "Mushtari TV" and the welcome popup use it on Android).

## Catalog refresh
`tv/tools/refresh_catalog.py` in mushtaritrader, run by the GitHub Action `tv-catalog.yml`:
- every 3 hours `--live-only`: each news channel's current live video (YouTube no longer plays `live_stream?channel=` embeds). A channel that is not live shows its latest uploads.
- once a day: re-checks that every film/drama may play inside other apps (`playableInEmbed`); if not, the tile gets `"yt": true` and opens in the YouTube app.

## Adding a channel, film or drama
Add an item to a category in `tv/catalog.json`, from the owner's verified channel only:
- `{"t":"Name","sub":"Channel","type":"v","v":"<videoId>","img":"https://i.ytimg.com/vi/<videoId>/hqdefault.jpg"}`
- playlist: `"type":"pl","pl":"<playlistId>"`; channel latest videos: `"type":"uploads","c":"<UC channel id>"`; live news channel: `"type":"live","livech":true,"c":"<UC id>"` (the refresh fills in `v`).

## Build (only when Java/manifest changes)
`KEYSTORE=<path>/mushtari-apps.jks KSP=<password> android/build_apk.sh` (key kept outside git). Raise versionCode/versionName in `android/AndroidManifest.xml`.
