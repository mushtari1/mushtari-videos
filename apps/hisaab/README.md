# Mushtari Accounts (Hisaab Kitab)

Petty cash aur chhote business / ghar ke hisaab ki app, Roman Urdu mein. Har bande ka data sirf us ke apne phone mein rehta hai.

**Version 1.3 (2026-12-20, user: "lene dene ki detail WhatsApp par entry-wise"):** Khate tab mein 3 folder: **📂 Accounts Payable** (kis ko kitna dena hai, har bande ki entries ke saath), **📂 Accounts Receivable** (kis se kitna lena hai) aur **📂 Expense** (mahine ke saare kharche). Har folder, har khata aur Balance sheet ka WhatsApp button entry-wise list bhejta hai; khate mein phone number ho to seedha us bande ki chat khulti hai. MIS aur Mahina report mein bhi har bande ki raqam.

**Version 1.2 (2026-12-20, user: "easy karo, simple in/out" + ledger):** shuru mein **Asaan hisaab**: tabs Hisaab (➕ Paisa aaya / ➖ Paisa gaya), **Khate** (har bande ka ledger: naya khata kholein, Maine diya / Maine liya, paisa ya maal udhaar; Lena hai = receivable, Dena hai = payable), **Kharcha Book** (mahine ke saare kharche, category-wise), **Balance sheet** (Cash + Lena hai − Dena hai = Asal raqam) aur Tarteeb. Purane hisse (Lena dena bills, poori Balance sheet, MIS, Mahina close, Bank, Petty cash refill) Tarteeb → "Pura hisaab" switch se khulte hain. Ledger mein maal/kaam udhaar wali entry kharcha ya aamdani mein bhi gini jati hai.

- **Rozana kharcha (petty cash):** kharcha, aamdani, petty cash refill (bank se cash), capital daala / nikala. Har kharche par Zaroori / Theek hai / Fazool. Petty cash kam hone par warning.
- **Lena dena:** accounts payable (udhaar kharida, qarz liya) aur accounts receivable (udhaar becha, qarz diya), due tareekh, overdue, qist mein payment / wasooli, party-wise summary.
- **Balance sheet:** kisi bhi tareekh tak assets, liabilities aur capital, "hisaab barabar hai" check. Doosre assets aur purana qarz bhi.
- **MIS report:** Kharcha MIS (category, rozana chart, zaroori/fazool split, budget vs actual, sab se bade kharche) aur Munafa MIS (aamdani, kharcha, munafa, margin, pichle 6 mahine).
- **Mahina close:** report card (grade A-D), fazool kharcha kahan gaya, budget se zyada, pichle mahine se izafa, choti choti kharchiyan, agle mahine ka plan. Close kiya mahina lock ho jata hai.
- **Tarteeb:** naam, currency, shuru ka cash/bank, budget, apni category, backup copy/restore, CSV.

Black, gold aur white theme; upar ghoomta hua Jupiter (Mushtari).

Download (Android): https://github.com/mushtari1/mushtari-videos/raw/main/apps/hisaab/Mushtari-Accounts.apk (purana link `Hisaab-Kitab.apk` bhi yahi app deta hai)

## Google Play Store

- `play/` is the Gradle project for Play (package com.mushtari.hisaab, targetSdk 36). It uses the same `web/`, `android/src` and `android/res`.
- `play/release/Mushtari-Accounts-1.1.aab`: upload this to Play Console. Signed with the Mushtari upload key (same as the Trader app, kept outside git).
- Build: `cd play && UPLOAD_KEYSTORE=/path/trader-upload.jks KSP=<password> gradle bundleRelease`. Raise versionCode in `play/app/build.gradle` and `android/AndroidManifest.xml` for every update.
- Privacy policy: https://mushtaritrader.com/accounts-privacy.html

`web/` is the app; `android/` wraps it in a WebView (package com.mushtari.hisaab) with share and backup-file support. Sideload APK: build with `android/build_apk.sh` (signing key is kept outside git).
