# Hisaab Kitab (Mushtari)

Petty cash aur chhote business / ghar ke hisaab ki app, Roman Urdu mein. Har bande ka data sirf us ke apne phone mein rehta hai.

- **Rozana kharcha (petty cash):** kharcha, aamdani, petty cash refill (bank se cash), capital daala / nikala. Har kharche par Zaroori / Theek hai / Fazool. Petty cash kam hone par warning.
- **Lena dena:** accounts payable (udhaar kharida, qarz liya) aur accounts receivable (udhaar becha, qarz diya), due tareekh, overdue, qist mein payment / wasooli, party-wise summary.
- **Balance sheet:** kisi bhi tareekh tak assets, liabilities aur capital, "hisaab barabar hai" check. Doosre assets aur purana qarz bhi.
- **MIS report:** Kharcha MIS (category, rozana chart, zaroori/fazool split, budget vs actual, sab se bade kharche) aur Munafa MIS (aamdani, kharcha, munafa, margin, pichle 6 mahine).
- **Mahina close:** report card (grade A-D), fazool kharcha kahan gaya, budget se zyada, pichle mahine se izafa, choti choti kharchiyan, agle mahine ka plan. Close kiya mahina lock ho jata hai.
- **Tarteeb:** naam, currency, shuru ka cash/bank, budget, apni category, backup copy/restore, CSV.

Download (Android): https://github.com/mushtari1/mushtari-videos/raw/main/apps/hisaab/Hisaab-Kitab.apk

`web/` is the app; `android/` wraps it in a WebView (package com.mushtari.hisaab) with share and backup-file support. Build with `android/build_apk.sh` (signing key is kept outside git).
