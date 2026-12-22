import sys, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, '/home/user/mushtari-videos/auto'); import cinema_engine as C
D = '/tmp/claude-0/s/466858583335/scratchpad/psxsite'; R = '/home/user/mushtari-videos'
W, H, FPS = 1080, 1920, 30
GOLD = (233, 196, 106); WHITE = (255, 255, 255)
FB = '/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf'
def font(s): return ImageFont.truetype(FB, s)
FULL = Image.open(f'{D}/full.png').convert('RGB'); SEARCH = Image.open(f'{D}/search.png').convert('RGB')
KSE = Image.open(f'{R}/trader/posts/2026-12-22-psx/1-kse.jpg').convert('RGB')
LOGO = Image.open('/home/user/mushtaritrader/icon-512.png').convert('RGB')
# (caption, sub, visual, say)
SEG = [
 ("Pakistan Stock Exchange", "ab Mushtari Trader ki website par!", ('pan', 0, 0, 1.0),
  "अस्सलामु अलैकुम मर्चेंट फ़ैमिली, कैसे हो आप लोग? अब मुश्तरी ट्रेडर की वेबसाइट पर पाकिस्तान स्टॉक एक्सचेंज भी आ गया है।"),
 ("KSE-100 Index", "aaj kitna upar, kitna neeche", ('zoom', 0, 870),
  "सबसे ऊपर के एस ई हंड्रेड इंडेक्स, आज कितना ऊपर गया या कितना नीचे आया।"),
 ("27 bare shares ke rates", "Banks · Oil · Fertilizer · Cement · Auto · Tech", ('pan', 900, 4000, 1.0),
  "फिर सत्ताईस बड़े शेयर्स के रेट। बैंक, तेल और गैस, फ़र्टिलाइज़र, सीमेंट, ऑटो और टेक्नोलॉजी, सब एक जगह।"),
 ("Share dhoondein", "naam likhein, foran saamne", ('search',),
  "किसी भी शेयर का नाम सर्च करें, जैसे मीज़ान, और वो फ़ौरन सामने आ जाएगा।"),
 ("Chart aur poori history", "share par click: live chart", ('pan', 1100, 2000, 1.0),
  "हर शेयर का एक महीने का छोटा चार्ट, और शेयर पर क्लिक करें तो उसकी पूरी हिस्ट्री का लाइव चार्ट खुल जाता है।"),
 ("Naye IPO", "kaun si company aa rahi hai", ('pan', 4950, 4950, 1.0),
  "नए आई पी ओ की लिस्ट भी, कि कौन सी नई कंपनी मार्केट में आ रही है।"),
 ("40 saal ki history", "KSE-100, PSO, HBL, Meezan, Sazgar", ('kse',),
  "और के एस ई हंड्रेड की चालीस साल की हिस्ट्री, और PSO, HBL, मीज़ान और सज़गार के शेयर्स का पूरा सफ़र, मुश्तरी ट्रेडर की वीडियोज़ में देखिए।"),
 ("mushtaritrader.com", "Tab 21: Pakistan Stock Exchange", ('end',),
  "आज ही जाइए मुश्तरी ट्रेडर डॉट कॉम पर, टैब इक्कीस, पाकिस्तान स्टॉक एक्सचेंज। फ़ॉलो करें मुश्तरी ट्रेडर। ये सिर्फ़ तालीम है, फ़ाइनैंशियल एडवाइस नहीं।"),
]
SR = 44100; aud = []
for i, s in enumerate(SEG):
    f = f'{D}/a/s{i}.mp3'
    if not os.path.exists(f): C.voice(s[3], f, 'laksh', speed=1.05)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-ac', '1', '-ar', str(SR), f'{D}/a/s{i}.wav'], check=True)
    with wave.open(f'{D}/a/s{i}.wav') as w: aud.append(np.frombuffer(w.readframes(w.getnframes()), np.int16))
INTRO, GAP, OUT = 0.5, 0.35, 2.4
tl = []; t = INTRO; pcm = [np.zeros(int(SR * INTRO), np.int16)]
for a in aud:
    d = len(a) / SR; tl.append((t, t + d + GAP)); pcm += [a, np.zeros(int(SR * GAP), np.int16)]; t += d + GAP
TOT = t + OUT; pcm.append(np.zeros(int(SR * OUT), np.int16)); tl[-1] = (tl[-1][0], TOT)
with wave.open(f'{D}/a/voice.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(pcm).tobytes())

PW, PH, PX, PY = 860, 1440, (W - 860) // 2, 400
BG = Image.new('RGB', (W, H), (6, 10, 18))
bd = ImageDraw.Draw(BG)
for y in range(H): bd.line([(0, y), (W, y)], fill=(6 + y // 120, 10 + y // 100, 18 + y // 60))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def ctext(d, y, txt, sz, col):
    f = font(sz)
    while d.textlength(txt, font=f) > 1000 and f.size > 26: f = font(f.size - 2)
    d.text(((W - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
def phone(content):
    img = BG.copy(); d = ImageDraw.Draw(img)
    d.rounded_rectangle((PX - 12, PY - 12, PX + PW + 12, PY + PH + 12), 60, fill=(18, 18, 18), outline=GOLD, width=6)
    m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW, PH), 48, fill=255)
    img.paste(content, (PX, PY), m); return img
def window(y, z=1.0, x0=0):
    ww = 1080 / z; wh = ww * PH / PW
    y = max(0, min(FULL.height - wh, y))
    return FULL.crop((int(x0), int(y), int(x0 + ww), int(y + wh))).resize((PW, PH), Image.LANCZOS)
def visual(v, p):
    k = v[0]
    if k == 'pan': return phone(window(v[1] + (v[2] - v[1]) * ease(p)))
    if k == 'zoom':
        z = 1 + 0.18 * ease(p * 1.4)
        return phone(window(v[1] + (v[2] - v[1]) * 0.15 * ease(p), z, (1080 - 1080 / z) / 2))
    if k == 'search':
        c = Image.new('RGB', (PW, PH), (10, 14, 24)); s = SEARCH.resize((PW - 40, int(SEARCH.height * (PW - 40) / SEARCH.width)))
        c.paste(s, (20, 260)); dd = ImageDraw.Draw(c)
        x = 20 + s.width * 0.14; y = 260 + s.height * 0.31 + (1 - ease(p * 3)) * 40
        dd.ellipse((x - 40, y - 40, x + 40, y + 40), outline=WHITE, width=6); return phone(c)
    if k == 'kse':
        z = 1 + 0.06 * p; k2 = KSE.resize((int(W * z), int(KSE.height * z)))
        img = BG.copy(); img.paste(k2, ((W - k2.width) // 2, 420 - int(20 * p))); return img
    if k == 'end':
        img = BG.copy(); d = ImageDraw.Draw(img)
        lg = LOGO.resize((360, 360)); m = Image.new('L', (360, 360), 0); ImageDraw.Draw(m).ellipse((0, 0, 360, 360), fill=255)
        img.paste(lg, ((W - 360) // 2, 520), m); d.ellipse(((W - 360) // 2 - 6, 514, (W + 360) // 2 + 6, 886), outline=GOLD, width=6)
        ctext(d, 960, "mushtaritrader.com", 86, GOLD); ctext(d, 1080, "Tab 21: PAKISTAN STOCK EXCHANGE", 46, WHITE)
        ctext(d, 1170, "KSE-100 · 27 Shares · IPO · History", 42, WHITE)
        ctext(d, 1300, "Follow: @mushtaritrader", 50, GOLD)
        ctext(d, 1720, "Sirf taleem ke liye, financial advice nahi.", 34, (200, 200, 200)); return img
p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', f'{D}/v.mp4'], stdin=subprocess.PIPE)
for fi in range(int(TOT * FPS)):
    tt = fi / FPS; i = next((j for j, (a, b) in enumerate(tl) if tt < b), len(tl) - 1)
    a, b = tl[i]; a = 0 if i == 0 else a; pr = (tt - a) / (b - a)
    img = visual(SEG[i][2], pr)
    if SEG[i][2][0] != 'end':
        d = ImageDraw.Draw(img); ctext(d, 120, SEG[i][0], 74, GOLD); ctext(d, 235, SEG[i][1], 44, WHITE)
    if tt - a < 0.25 and i > 0:  # quick fade between segments
        prev = SEG[i - 1][2]; img = Image.blend(visual(prev, 1.0), img, (tt - a) / 0.25)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
mus = f'{R}/auto/assets/music/trader_beat.mp3'; out = f'{R}/trader/videos/psx-website.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{D}/v.mp4', '-i', f'{D}/a/voice.wav', '-stream_loop', '-1', '-i', mus, '-filter_complex',
  f'[2:a]volume=0.10,afade=t=out:st={TOT-2}:d=2[m];[1:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:dropout_transition=0,volume=2[a]',
  '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
print('OK', out, round(TOT, 1))
