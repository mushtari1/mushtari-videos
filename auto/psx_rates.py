"""PSX share closing rates for mushtaritrader.com tab 21 (user 2026-12-22: "website pe stock ke rates nahi aa rahe").
TradingView's free widgets do not show PSX data, so the daily 6:52 PM market-update run writes this file once a day.
Source: Yahoo Finance daily closes (<SYM>.KA). KSE-100 (not on Yahoo) only via --kse=<close>,<pct>, confirmed from 2 news sources.
Usage: python3 psx_rates.py [/path/to/mushtaritrader] [--kse=167273.37,-1.07]"""
import json, os, sys, time, datetime as dt, urllib.request

GROUPS = [("Banks", ["HBL", "MEBL", "MCB", "UBL", "BAFL", "BAHL", "NBP", "SCBPL"]),
          ("Oil, Gas & Power", ["OGDC", "PPL", "MARI", "POL", "PSO", "APL"]),
          ("Fertilizer", ["FFC", "EFERT", "FATIMA"]),
          ("Cement", ["LUCK", "DGKC", "MLCF", "FCCL"]),
          ("Auto", ["SAZEW", "INDU", "HCAR", "MTL"]),
          ("Technology", ["SYS", "TRG"])]
NAMES = {"HBL": "Habib Bank", "MEBL": "Meezan Bank", "MCB": "MCB Bank", "UBL": "United Bank", "BAFL": "Bank Alfalah",
         "BAHL": "Bank AL Habib", "NBP": "National Bank", "SCBPL": "Standard Chartered", "OGDC": "OGDCL", "PPL": "Pakistan Petroleum",
         "MARI": "Mari Energies", "POL": "Pakistan Oilfields", "PSO": "Pakistan State Oil", "APL": "Attock Petroleum",
         "FFC": "Fauji Fertilizer", "EFERT": "Engro Fertilizers", "FATIMA": "Fatima Fertilizer", "LUCK": "Lucky Cement",
         "DGKC": "DG Khan Cement", "MLCF": "Maple Leaf Cement", "FCCL": "Fauji Cement", "SAZEW": "Sazgar Engineering",
         "INDU": "Indus Motor (Toyota)", "HCAR": "Honda Atlas Cars", "MTL": "Millat Tractors", "SYS": "Systems Ltd", "TRG": "TRG Pakistan"}

def closes(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.KA?range=3mo&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = json.load(urllib.request.urlopen(req, timeout=20))["chart"]["result"][0]
    pts = [(t, c) for t, c in zip(r.get("timestamp", []), r["indicators"]["quote"][0]["close"]) if c]
    return [(dt.datetime.utcfromtimestamp(t).strftime("%Y-%m-%d"), round(c, 2)) for t, c in pts]

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    site = os.path.abspath(args[0] if args else os.path.join(os.path.dirname(__file__), "..", "..", "mushtaritrader"))
    out = {"updated_pkt": dt.datetime.utcnow().replace(microsecond=0).__add__(dt.timedelta(hours=5)).strftime("%d %b %Y, %I:%M %p"),
           "source": "Yahoo Finance (PSX daily close)", "groups": []}
    for a in sys.argv[1:]:
        if a.startswith("--kse="):
            v = a[6:].split(","); out["kse100"] = {"close": float(v[0]), "chg": float(v[1]),
                                                  "date": v[2] if len(v) > 2 else (dt.datetime.utcnow() + dt.timedelta(hours=5)).strftime("%Y-%m-%d")}
    if "kse100" not in out:  # keep the last confirmed KSE-100 close
        try: out["kse100"] = json.load(open(os.path.join(site, "psx", "rates.json")))["kse100"]
        except Exception: pass
    n = 0
    for g, syms in GROUPS:
        rows = []
        for s in syms:
            try:
                pts = closes(s)
                if len(pts) < 2: continue
                (d0, prev), (d1, last) = pts[-2], pts[-1]
                m1 = pts[-22][1] if len(pts) >= 22 else pts[0][1]
                rows.append({"sym": s, "name": NAMES.get(s, s), "close": last, "date": d1,
                             "chg": round((last / prev - 1) * 100, 2), "chg_1m": round((last / m1 - 1) * 100, 2),
                             "spark": [c for _, c in pts[-22:]]})
                n += 1
            except Exception as e:
                print("skip", s, e)
            time.sleep(0.4)
        if rows: out["groups"].append({"name": g, "rows": rows})
    if n < 10:
        print("PSX RATES FAILED: only", n); sys.exit(2)
    os.makedirs(os.path.join(site, "psx"), exist_ok=True)
    json.dump(out, open(os.path.join(site, "psx", "rates.json"), "w"), indent=1)
    print("OK psx rates", n, "shares, last date", max(r["date"] for g in out["groups"] for r in g["rows"]))

if __name__ == "__main__":
    main()
