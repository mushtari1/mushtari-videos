from PIL import Image, ImageDraw, ImageFont, ImageFilter
from load import series
S=series(); W,H=1080,1350
PB="/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; PX="/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf"
F=lambda p,s: ImageFont.truetype(p,s)
GOLD=(232,190,92); WHITE=(245,245,245); GREY=(160,166,180); RED=(229,57,53); GREEN=(46,175,90)
img=Image.new("RGB",(W,H),(8,10,16))
g=Image.new("L",(W,H),0); gd=ImageDraw.Draw(g); gd.ellipse((-200,-300,W+200,560),fill=90); gd.ellipse((W-500,H-420,W+300,H+250),fill=45)
img.paste(Image.new("RGB",(W,H),(120,80,10)),(0,0),g.filter(ImageFilter.GaussianBlur(120))); d=ImageDraw.Draw(img)
lg=Image.open("/home/user/mushtaritrader/dp-trader.jpg").convert("RGB").resize((140,140))
m=Image.new("L",(140,140),0); ImageDraw.Draw(m).ellipse((0,0,139,139),fill=255)
d.ellipse((W//2-76,40,W//2+76,192),fill=GOLD); img.paste(lg,(W//2-70,46),m)
def ct(y,t,f,c): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
ct(204,"MUSHTARI TRADER",F(PX,32),GOLD)
ct(258,"40 SAAL KI",F(PX,76),WHITE); ct(344,"MARKET CYCLES",F(PX,76),GOLD)
ct(440,"Gold · Silver · Dollar (DXY) · Bitcoin · Crude Oil",F(PB,28),GREY)
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def ex(k,typ,a,b):
    d0=S[k]; ks=[x for x in d0 if a<=x<=b]; p=(max if typ=='H' else min)(ks,key=lambda x:d0[x]); return p,d0[p],d0[list(d0)[-1]]
rows=[("GOLD",'gold','H',(2025,6),(2026,6),lambda v:f"${v:,.0f}"),("SILVER",'silver','H',(2025,10),(2026,6),lambda v:f"${v:,.0f}"),
      ("DOLLAR DXY",'dxy','L',(2025,10),(2026,4),lambda v:f"{v:,.0f}"),("BITCOIN",'btc','H',(2025,6),(2025,11),lambda v:f"${v/1000:,.0f}K"),
      ("CRUDE OIL",'oil','L',(2025,10),(2026,1),lambda v:f"${v:,.0f}")]
y0=510; d.rounded_rectangle((40,y0,W-40,y0+56),14,fill=(28,24,14))
for x,t in ((70,"MARKET"),(360,"AAKHRI MOR"),(640,"AAJ"),(850,"CHANGE")): d.text((x,y0+13),t,font=F(PB,24),fill=GOLD)
y=y0+70; rh=104
import os
KMAX=int(os.environ.get('K','5'))
for i,(n,k,t,a,b,f) in enumerate(rows):
    if i>=KMAX: y+=rh; continue
    p,v,now=ex(k,t,a,b); ch=(now/v-1)*100; up=ch>0; col=GREEN if up else RED
    d.rounded_rectangle((40,y,W-40,y+rh-14),18,fill=(18,22,32) if i%2==0 else (14,17,26),outline=(60,52,30),width=2)
    d.rectangle((40,y+12,48,y+rh-26),fill=col)
    d.text((70,y+24),n,font=F(PX,32),fill=WHITE)
    d.text((360,y+10),f(v),font=F(PX,32),fill=WHITE); d.text((360,y+50),f"{'Top' if t=='H' else 'Bottom'} · {MON[p[1]-1]} {p[0]}",font=F(PB,20),fill=GREY)
    d.text((640,y+24),f(now),font=F(PX,32),fill=WHITE)
    a1=860; ay=y+45
    if up: d.polygon([(a1,ay+10),(a1+20,ay+10),(a1+10,ay-10)],fill=col)
    else: d.polygon([(a1,ay-10),(a1+20,ay-10),(a1+10,ay+10)],fill=col)
    d.text((a1+30,y+24),f"{ch:+.0f}%",font=F(PX,32),fill=col); y+=rh
ct(y+18,"Har market cycle mein chalti hai: teizi ke baad girawat, girawat ke baad teizi.",F(PB,24),WHITE)
ct(y+56,"Har chart mein 40 saal ke urooj, zawaal aur jangon ka asar dekhein · Swipe karein »",F(PB,24),GOLD)
ct(H-104,"Mahana data: World Bank, EIA/LBMA (datahub.io), Yahoo Finance · Aaj = 21 Dec 2026",F(PB,19),GREY)
ct(H-62,"@mushtaritrader · mushtaritrader.com · Sirf taleem ke liye, financial advice nahi",F(PB,21),GOLD)
img.save(os.environ.get('OUTF','out/0-cover.jpg'),quality=93)
