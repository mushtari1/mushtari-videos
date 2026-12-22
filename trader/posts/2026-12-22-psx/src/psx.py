import json, datetime as D, make
from make import *
make.HSUB = "Pakistan Stock Exchange · cycles"
def yh(name):
    r = json.load(open(f'{name}.KA.json'))['chart']['result'][0]; o = {}
    for t, c in zip(r['timestamp'], r['indicators']['quote'][0]['close']):
        if c: dt = D.datetime.utcfromtimestamp(t); o[(dt.year, dt.month)] = c
    o = dict(sorted(o.items())); ks = list(o)
    for i in range(1, len(ks) - 1):  # drop one-month glitches (more than 50% away from both neighbours)
        a, b, c = o[ks[i-1]], o[ks[i]], o[ks[i+1]]
        if (b < 0.5 * a and b < 0.5 * c) or (b > 2 * a and b > 2 * c): o[ks[i]] = (a * c) ** 0.5
    return o
k = {tuple(map(int, a.split('-'))): v for a, v in json.load(open('kse_annual.json')).items()}
k.update({(2008, 4): 15737.32, (2017, 5): 53124.0, (2020, 3): 27200.0, (2026, 3): 151973.0, (2026, 12): 167273.37})
S['kse'] = dict(sorted(k.items()))
for s in "PSO HBL FFC MEBL SCBPL SAZEW".split(): S[s.lower()] = yh(s)
RS = lambda v: f"Rs {v:,.0f}" if v >= 10 else f"Rs {v:,.1f}"
FOOT_SH = "Mahine ka aakhri close, bonus/split ke hisaab se adjusted (Yahoo Finance, PSX). Log scale. Nov 2026 tak."
ALL = {
 'kse': dict(t1='KSE-100', t2='INDEX', sub='1991 se 2026: Pakistan stock market ke 35 saal', fmt=lambda v: f"{v/1000:,.0f}K" if v >= 10000 else f"{v:,.0f}",
   tps=[('H', (1993, 12), (1993, 12)), ('L', (1998, 12), (1998, 12)), ('H', (2008, 4), (2008, 4)), ('L', (2008, 12), (2008, 12)), ('H', (2017, 5), (2017, 5)),
        ('L', (2020, 3), (2020, 3)), ('H', (2025, 12), (2025, 12), (-12, 0, 'right'))],
   ev=[((1998, 12), "1998 atomi dhamake\naur paabandiyan", 6.5, 0.8), ((2008, 12), "2008\nMaali bohran", 3.0, 0.4), ((2020, 3), "2020\nCOVID", -3.2, 0.42),
       ((2026, 3), "2 Mar 2026\nek din -9.57%", -4.6, 0.55)],
   start=(1991, 1), bottom='Har bari girawat ke baad naya record: 945 (1998) se 174K (2025)', foot="Har saal 31 Dec ka close (KSE-100, Wikipedia/PSX) + ahem din; 2026: 21 Dec ka close 167,273. Log scale."),
 'pso': dict(t1='PSO', t2='SHARE', sub='Pakistan State Oil: 2008 se 2026 tak ka cycle', fmt=RS,
   tps=[('H', (2008, 2), (2008, 2)), ('L', (2008, 12), (2008, 12)), ('H', (2017, 4), (2017, 4)), ('L', (2023, 4), (2023, 4)), ('H', (2025, 11), (2025, 11), (-12, 0, 'right'))],
   ev=[((2020, 3), "2020\nCOVID", -1.5, 0.55)], start=(2008, 1), foot=FOOT_SH),
 'hbl': dict(t1='HBL', t2='SHARE', sub='Habib Bank: 2008 se 2026 tak ka cycle', fmt=RS,
   tps=[('H', (2008, 1), (2008, 1)), ('L', (2008, 12), (2008, 12)), ('H', (2017, 3), (2017, 3)), ('L', (2022, 11), (2022, 11)), ('H', (2025, 12), (2025, 12), (-12, 0, 'right'))],
   ev=[((2020, 3), "2020\nCOVID", -1.2, 0.6)], start=(2008, 1), foot=FOOT_SH),
 'ffc': dict(t1='FAUJI', t2='FERTILIZER', sub='FFC: 2008 se 2026 tak ka cycle', fmt=RS,
   tps=[('H', (2008, 3), (2008, 3)), ('L', (2008, 11), (2008, 11)), ('H', (2015, 5), (2015, 5)), ('L', (2017, 7), (2017, 7)), ('H', (2025, 11), (2025, 11), (-12, 0, 'right'))],
   ev=[((2020, 3), "2020\nCOVID", 0.8, 0.55)], start=(2008, 1), foot=FOOT_SH),
 'mebl': dict(t1='MEEZAN', t2='BANK', sub='Meezan Bank: 2008 se 2026 tak ka safar', fmt=RS,
   tps=[('H', (2008, 2), (2008, 2)), ('L', (2009, 1), (2009, 12)), ('H', (2026, 7), (2026, 7), (-12, 0, 'right'))],
   ev=[((2020, 3), "2020\nCOVID", 1.5, 0.45)], start=(2008, 1), foot=FOOT_SH),
 'scbpl': dict(t1='STANDARD', t2='CHARTERED', sub='SCBPL: 2008 se 2026 tak ka cycle', fmt=RS,
   tps=[('H', (2008, 1), (2008, 3)), ('L', (2010, 8), (2010, 8)), ('H', (2021, 11), (2021, 11)), ('L', (2022, 5), (2022, 5)), ('H', (2025, 7), (2025, 7), (-12, 0, 'right'))],
   ev=[((2020, 3), "2020\nCOVID", -1.5, 0.6)], start=(2008, 1), foot=FOOT_SH),
 'sazew': dict(t1='SAZGAR', t2='KA ZAWAL', sub='Sazgar (Haval): 2,217 se 1,279 tak kaise gira', fmt=RS,
   tps=[('L', (2009, 5), (2009, 5)), ('H', (2018, 6), (2018, 6)), ('L', (2023, 2), (2023, 2)), ('H', (2026, 4), (2026, 4), (-12, 0, 'right'))],
   ev=[((2026, 7), "Jul 2026: auto policy\nkhatam, tax chhoot band", -6.5, 0.4), ((2020, 3), "2020\nCOVID", -1.0, 0.45)], start=(2008, 1), foot=FOOT_SH),
}
import sys
w = sys.argv[1]; c = ALL[w]
R = chart(w, c['t1'], c['t2'], c['sub'], c['fmt'], c['tps'], c['ev'], start=c['start'], foot=c['foot'], bottom=c.get('bottom', ''))
