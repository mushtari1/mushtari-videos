from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1350; D="/tmp/claude-0/s/466858583335/scratchpad/ig/"; F=D+"Cinzel-Bold.ttf"; P=D+"Poppins-%s.ttf"  # fonts downloaded from Google Fonts
FL="/tmp/claude-0/s/466858583335/scratchpad/fl/web/"
gold=(236,196,108)
bg=Image.open(FL+"p21.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height)
bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1)); bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)).filter(ImageFilter.GaussianBlur(18))
bg=Image.blend(Image.new("RGB",(W,H),(6,5,8)),bg,0.25)
d=ImageDraw.Draw(bg)
def ct(t,y,font,col): d.text((W/2,y),t,font=font,fill=col,anchor="mm")
dp=Image.open("/home/user/mushtari-videos/branding/out/instagram/fancy-lights-dp.png").resize((150,150),Image.LANCZOS)
mk=Image.new("L",(150,150),0); ImageDraw.Draw(mk).ellipse((0,0,150,150),fill=255); bg.paste(dp,(W//2-75,30),mk)
ct("MUSHTARI FANCY LIGHTS",230,ImageFont.truetype(F,64),gold)
ct("Roshni jo dil jeet le",292,ImageFont.truetype(P%"Medium",34),(255,255,255))
picks=[("p19.jpg","Crystal Blossom"),("p26t.jpg","Crystal Sputnik"),("p17.jpg","Halo Ring"),("p13.jpg","Royal Gold Wall"),("p08.jpg","Gold Crystal Leaf"),("p02.jpg","Swirl Ceiling")]
cw,ch,gap=318,372,24; x0=(W-3*cw-2*gap)//2; y0=345
lab=ImageFont.truetype(P%"SemiBold",22)
for i,(f,name) in enumerate(picks):
    im=Image.open(FL+f).convert("RGB"); s=max(cw/im.width,ch/im.height)
    im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    im=im.crop(((im.width-cw)//2,(im.height-ch)//2,(im.width-cw)//2+cw,(im.height-ch)//2+ch))
    x=x0+(i%3)*(cw+gap); y=y0+(i//3)*(ch+gap)
    m=Image.new("L",(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),22,fill=255)
    ov=Image.new("RGBA",(cw,ch),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for k in range(90): od.line([(0,ch-90+k),(cw,ch-90+k)],fill=(0,0,0,int(200*k/90)))
    im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")
    bg.paste(im,(x,y),m); d.rounded_rectangle((x,y,x+cw-1,y+ch-1),22,outline=gold,width=3)
    d.text((x+cw/2,y+ch-30),name,font=lab,fill=(255,255,255),anchor="mm")
yb=y0+2*ch+gap+52
ct("Chandeliers · LED Rings · Wall & Ceiling Lights",yb,ImageFont.truetype(P%"Medium",30),(230,222,205))
d.rounded_rectangle((110,yb+40,W-110,yb+150),55,fill=(20,16,10),outline=gold,width=3)
ct("Order: WhatsApp 0325-1556666",yb+78,ImageFont.truetype(P%"Bold",38),(255,255,255))
ct("mushtarifancylight.com",yb+122,ImageFont.truetype(P%"SemiBold",30),gold)
print("bottom",yb+150)
bg.save("/home/user/mushtari-videos/branding/out/instagram/fancy-lights-post1.jpg",quality=92)
