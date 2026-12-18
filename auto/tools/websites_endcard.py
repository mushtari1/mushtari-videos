"""Append the "Mushtari Family websites" end card (6 s, music + chime) to a vertical video.
User 2026-12-18: every Jumma video ends with all the websites.
Usage: python3 auto/tools/websites_endcard.py <in.mp4> <out.mp4> ["TOP LINE"]
"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1080, 1920
FB = "/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GOLD = (233, 196, 106)
SITES = [("mushtaritrader.com", "Trading seekhein (Urdu)", "trader"), ("mushtarigemjewller.com", "Gemstone & Jewelry", "gems"),
         ("mushtariperfume.com", "Mushtari Perfume", "perfume"), ("mushtarifancylight.com", "Fancy Lights", "lights")]

def card(path, top="JUMMA MUBARAK"):
    bg = Image.new("RGB", (W, H), (6, 14, 9)); g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-200, 200, 1280, 1300), fill=140)
    bg = Image.composite(Image.new("RGB", (W, H), (20, 70, 38)), bg, g.filter(ImageFilter.GaussianBlur(220))); d = ImageDraw.Draw(bg)
    def c(y, t, sz, col=GOLD, f=FB):
        fo = ImageFont.truetype(f, sz)
        while d.textlength(t, font=fo) > 980: fo = ImageFont.truetype(f, fo.size - 2)
        d.text(((W - d.textlength(t, font=fo)) / 2, y), t, font=fo, fill=col, stroke_width=3, stroke_fill=(0, 0, 0))
    c(170, top, 86); c(290, "Mushtari Family ki websites dekhein", 44, (255, 255, 255))
    y = 430
    for url, sub, ic in SITES:
        d.rounded_rectangle((70, y, W - 70, y + 250), 34, fill=(8, 20, 13), outline=GOLD, width=4)
        im = Image.open(f"{R}/branding/assets/site-icons/{ic}.png").convert("RGB").resize((180, 180))
        m = Image.new("L", (180, 180), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 180, 180), 30, fill=255); bg.paste(im, (105, y + 35), m)
        fo = ImageFont.truetype(FB, 50)
        while d.textlength(url, font=fo) > 640: fo = ImageFont.truetype(FB, fo.size - 2)
        d.text((315, y + 62), url, font=fo, fill=GOLD); d.text((315, y + 140), sub, font=ImageFont.truetype(FR, 38), fill=(220, 220, 220))
        y += 290
    c(1610, "Instagram: @mushtarieneki", 46, (255, 255, 255)); c(1690, "WhatsApp: 0325-1556666", 46, (255, 255, 255))
    c(1790, "Is hadith ko share karein", 40)
    bg.save(path)

def main(src, out, top="JUMMA MUBARAK"):
    t = tempfile.mkdtemp(); png = f"{t}/card.png"; cm = f"{t}/card.mp4"; card(png, top)
    run = lambda a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
    run(["-loop", "1", "-i", png, "-ss", "20", "-i", f"{R}/auto/assets/music/calm.mp3",
         "-i", f"{R}/auto/assets/sfx/magical-sparkle-shimmer-chime-bright-gli-c9977a.mp3", "-filter_complex",
         "[0:v]scale=2160:3840,zoompan=z='1+0.03*on/180':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=180:s=1080x1920:fps=30,fade=t=in:d=0.5,format=yuv420p[v];"
         "[1:a]atrim=0:6,afade=t=in:d=0.6,afade=t=out:st=4.5:d=1.5,volume=0.35[m];[2:a]atrim=0:2.5,volume=0.4[c];"
         "[m][c]amix=inputs=2:normalize=0,aresample=44100,aformat=channel_layouts=stereo[a]",
         "-map", "[v]", "-map", "[a]", "-t", "6", "-r", "30", "-c:v", "libx264", "-crf", "19", "-c:a", "aac", "-b:a", "192k", cm])
    run(["-i", src, "-i", cm, "-filter_complex",
         "[0:v]fps=30,scale=1080:1920,setsar=1[v0];[1:v]setsar=1[v1];[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];"
         "[1:a]aformat=channel_layouts=stereo[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    print("OK", out)

if __name__ == "__main__":
    main(*sys.argv[1:4])
