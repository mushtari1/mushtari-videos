# Ali ka Islami Quiz (Mushtari Cartoons)

Kids' quiz with Ali and Dada Abbu (the same characters as `auto/cartoon2d.py`): 30 questions on Wuzu, Namaz and Adaab,
each from our cartoon episodes or a checked Sahih hadith (Bukhari 168, 349, 757, 812, 5376, 6224; Muslim 54, 772, 2734; Quran 4:86).

- `web/` = the game (one `index.html`, installable web app: manifest + service worker + icons).
- `Ali-ka-Quiz.apk` = Android app (WebView around `web/index.html`, works offline). Package `com.mushtari.aliquiz`, v1.0 (versionCode 1).
  Download link: https://github.com/mushtari1/mushtari-videos/raw/main/apps/ali-quiz/Ali-ka-Quiz.apk
- `android/` = app source + `build_apk.sh`. The signing key is NOT in git (this repo is public). Every update must be signed with
  the same key, else phones refuse it as an update (users would have to uninstall first).
- New questions: add to `Q` in `web/index.html` (field `s` = source; only the Quran, checked Sahih hadith or our own cartoon episodes).
