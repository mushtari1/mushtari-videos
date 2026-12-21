"""Mushtari Trader monthly 'High Impact USD News' calendar poster (user 2026-12-21: picture form, Trader page).

Usage: python3 tools/usd_calendar_poster.py <events.json> <out.jpg>
events.json: {"month": "JANUARY 2027", "sources": "BLS • BEA • Federal Reserve",
              "events": [{"day": "FRI", "date": "08", "mon": "JAN", "code": "NFP", "name": "Non-Farm Payrolls",
                          "urdu": "Naukriyon ki report", "time": "6:30 PM", "time2": ""}]}
Times are written in PKT by hand from the official schedule (8:30 AM ET in winter = 6:30 PM PKT). Drawn by code: no AI, no credits.
"""
import json, os, random, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import market_update as mu

W, H = 1080, 1350
GOLD, GOLD2, WHITE, GREY, BG = mu.GOLD, mu.GOLD2, mu.WHITE, mu.GREY, mu.BG
RED = (205, 32, 44)

def background():
    yy, xx = np.mgrid[0:H, 0:W]
    a = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    a += np.exp(-(((xx - W * .5) / 620) ** 2 + ((yy - 230) / 360) ** 2))[..., None] * np.array([90, 64, 10], np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(27); p = 300.0
    for i in range(46):  # faint rising candles behind the title
        o = p; p = p - rnd.uniform(-9, 14); x = 20 + i * 23
        hi, lo = min(o, p) - rnd.uniform(4, 16), max(o, p) + rnd.uniform(4, 16)
        col = (52, 211, 153, 60) if p < o else (248, 113, 113, 50)
        d.line((x + 7, hi, x + 7, lo), fill=col, width=2); d.rectangle((x, min(o, p), x + 14, max(o, p) + 2), fill=col)
    for k in range(140):  # gold sparkles
        x, y = rnd.uniform(0, W), rnd.uniform(0, 420); r = rnd.uniform(1, 3)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(245, 208, 97, int(rnd.uniform(60, 200))))
    return img, d

def ctext(d, y, t, f, fill):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)

def main(src, out):
    cfg = json.load(open(src))
    img, d = background()
    # brand line
    f = mu.SB(26); t = "M U S H T A R I   T R A D E R"; tw = d.textlength(t, font=f)
    d.line((60, 52, (W - tw) / 2 - 24, 52), fill=GOLD, width=2); d.line(((W + tw) / 2 + 24, 52, W - 60, 52), fill=GOLD, width=2)
    ctext(d, 36, t, f, GOLD2)
    m, y = cfg["month"].split()
    ctext(d, 92, m, mu.BLACK(118), WHITE)
    ctext(d, 222, y, mu.BLACK(118), GOLD2)
    # banner
    d.polygon([(70, 372), (W - 70, 372), (W - 100, 452), (100, 452)], fill=GOLD)
    ctext(d, 378, "HIGH IMPACT NEWS", mu.BLACK(62), (20, 14, 4))
    ctext(d, 468, "USD  ECONOMIC  CALENDAR  •  TIME = PAKISTAN (PKT)", mu.SB(28), WHITE)
    y0, rh, gap = 512, 112, 10
    for i, e in enumerate(cfg["events"]):
        top = y0 + i * (rh + gap)
        d.rounded_rectangle((40, top, W - 40, top + rh), 18, fill=(0, 0, 0, 215), outline=GOLD + (200,), width=3)
        # date block
        d.text((70 + (150 - d.textlength(e["day"], font=mu.XB(24))) / 2, top + 6), e["day"], font=mu.XB(24), fill=GOLD2)
        d.text((70 + (150 - d.textlength(e["date"], font=mu.BLACK(54))) / 2, top + 26), e["date"], font=mu.BLACK(54), fill=GOLD2)
        d.text((70 + (150 - d.textlength(e["mon"], font=mu.SB(24))) / 2, top + 82), e["mon"], font=mu.SB(24), fill=WHITE)
        d.line((240, top + 18, 240, top + rh - 18), fill=GOLD, width=2)
        # event
        d.rounded_rectangle((266, top + 10, 266 + 160, top + 38), 8, fill=RED)
        d.text((277, top + 10), "HIGH IMPACT", font=mu.XB(21), fill=WHITE)
        d.text((266, top + 36), e["code"], font=mu.BLACK(42), fill=WHITE)
        d.text((268, top + 84), e["name"] + "  •  " + e["urdu"], font=mu.MD(20), fill=GREY)
        # time
        d.line((742, top + 16, 742, top + rh - 16), fill=GOLD, width=2)
        d.ellipse((756, top + 24, 788, top + 56), outline=GOLD2, width=3)
        d.line((772, top + 40, 772, top + 30), fill=GOLD2, width=3); d.line((772, top + 40, 781, top + 44), fill=GOLD2, width=3)
        d.text((798, top + 16), e["time"], font=mu.MONO(38), fill=WHITE)
        d.text((758, top + 70), e.get("time2") or "PKT", font=mu.SB(20), fill=GOLD2 if e.get("time2") else GREY)
    # footer
    yb = y0 + len(cfg["events"]) * (rh + gap) + 4
    d.rounded_rectangle((80, yb, W - 80, yb + 52), 26, outline=GOLD, width=2)
    tips = ["Data dekhein", "Reaction ka intezar", "Plan se trade"]
    for k, tp in enumerate(tips):
        cx = 80 + (W - 160) * (k + .5) / 3
        d.text((cx - d.textlength(tp, font=mu.SB(26)) / 2, yb + 9), tp, font=mu.SB(26), fill=WHITE)
        if k: d.line((80 + (W - 160) * k / 3, yb + 12, 80 + (W - 160) * k / 3, yb + 46), fill=GOLD, width=2)
    ctext(d, yb + 62, "In news par Gold (XAUUSD) aur Bitcoin mein tez harkat ho sakti hai.", mu.SB(26), GOLD2)
    d.rectangle((0, H - 118, W, H), fill=(0, 0, 0, 240)); d.line((0, H - 118, W, H - 118), fill=GOLD, width=3)
    d.text((40, H - 108), "@mushtaritrader", font=mu.XB(32), fill=GOLD2)
    t = "mushtaritrader.com"; d.text((W - 40 - d.textlength(t, font=mu.SB(30)), H - 106), t, font=mu.SB(30), fill=WHITE)
    ctext(d, H - 62, "Sources: " + cfg["sources"] + "  •  Tareekh badal sakti hai, trade se pehle check karein.", mu.MD(20), GREY)
    ctext(d, H - 34, "Sirf maloomat ke liye, financial advice nahi.", mu.MD(20), GREY)
    img.convert("RGB").save(out, quality=92)
    print("OK", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
