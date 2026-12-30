import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/466858583335/scratchpad'; P=S+'/k8promo'
NAS='/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Bold.ttf'
LAT='/home/user/mushtari-videos/auto/assets/fonts/NotoSans-Black.ttf'
LATM='/home/user/mushtari-videos/auto/assets/fonts/NotoSans-SemiBold.ttf'
W,H,FPS=1080,1920,30
GOLD=(255,204,64); WHITE=(255,255,255)
# (folder, start frame, n frames, urdu, roman)
CL=[('01-do_talwar',1,105,'مشتری کراچی','MUSHTARI KARACHI'),
    ('02-teen_talwar',1,90,'تین تلوار','Teen Talwar'),
    ('06-mazar_e_quaid',1,105,'مزارِ قائد','Mazar-e-Quaid'),
    ('03-gulshan_iqbal',1,90,'گلشنِ اقبال','Gulshan-e-Iqbal'),
    ('04-gulistan_jauhar',1,90,'گلستانِ جوہر','Gulistan-e-Jauhar'),
    ('08-car_drive_sitara',1,90,'اپنی گاڑی، اپنا شہر','Apni gaari, apna shehar'),
    ('05-jinnah_airport',1,165,'جناح انٹرنیشنل ایئرپورٹ','Jinnah International Airport'),
    ('07-sea_view',1,90,'سی ویو','Sea View'),
    ('09-clifton_night',1,90,'کلفٹن کی شام','Clifton ki shaam'),
    ('10-naqsha_map',1,120,'پورے کراچی کا نقشہ','Poore Karachi ka naqsha')]
XF=8
def font(f,s): return ImageFont.truetype(f,s)
def shadow_text(base, xy, txt, f, fill, anchor='mm', rtl=False):
    lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
    kw=dict(font=f,anchor=anchor); 
    if rtl: kw.update(direction='rtl',language='ur')
    d.text(xy,txt,fill=(0,0,0,200),**kw); lay=lay.filter(ImageFilter.GaussianBlur(6))
    d=ImageDraw.Draw(lay); d.text(xy,txt,fill=fill+(255,),**kw); return Image.alpha_composite(base,lay)
def label(i, ur, ro):
    L=Image.new('RGBA',(W,H),(0,0,0,0))
    g=Image.new('RGBA',(W,H),(0,0,0,0)); dg=ImageDraw.Draw(g)
    for y in range(1350,H): dg.line([(0,y),(W,y)],fill=(0,0,0,int(170*(y-1350)/(H-1350))))
    for y in range(0,260): dg.line([(0,y),(W,y)],fill=(0,0,0,int(120*(260-y)/260)))
    L=Image.alpha_composite(L,g)
    L=shadow_text(L,(W//2,95),'MUSHTARI KARACHI',font(LAT,46),GOLD)
    L=shadow_text(L,(W//2,155),'Pakistan ka apna open-world game',font(LATM,34),WHITE)
    if i==0:
        L=shadow_text(L,(W//2,1520),ur,font(NAS,120),GOLD,rtl=True)
        L=shadow_text(L,(W//2,1700),'Pakistan ka apna open-world game',font(LAT,50),WHITE)
    else:
        L=shadow_text(L,(W//2,1560),ur,font(NAS,96),WHITE,rtl=True)
        L=shadow_text(L,(W//2,1720),ro.upper(),font(LAT,54),GOLD)
    if i==9: L=shadow_text(L,(W//2,1810),'Map: © OpenStreetMap contributors (ODbL) · Google Open Buildings (CC BY 4.0)',font(LATM,24),WHITE)
    return L
def endcard(bg):
    b=bg.convert('RGBA').filter(ImageFilter.GaussianBlur(18))
    b=Image.alpha_composite(b,Image.new('RGBA',(W,H),(0,0,0,150)))
    b=shadow_text(b,(W//2,700),'مشتری کراچی',font(NAS,150),GOLD,rtl=True)
    b=shadow_text(b,(W//2,900),'MUSHTARI KARACHI',font(LAT,80),WHITE)
    b=shadow_text(b,(W//2,1010),'Pakistan ka apna open-world game',font(LATM,44),WHITE)
    b=shadow_text(b,(W//2,1230),'جلد آ رہا ہے',font(NAS,110),GOLD,rtl=True)
    b=shadow_text(b,(W//2,1390),'JALD AA RAHA HAI  ·  ANDROID',font(LAT,52),WHITE)
    b=shadow_text(b,(W//2,1560),'Follow @afrozmerchant',font(LATM,40),WHITE)
    b=shadow_text(b,(W//2,1820),'Map: © OpenStreetMap contributors (ODbL) · Google Open Buildings (CC BY 4.0)',font(LATM,24),WHITE)
    return b.convert('RGB')
out=S+'/k8cut/promo_video.mp4'
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
prev_tail=[]
last=None; n=0
for i,(fo,st,cnt,ur,ro) in enumerate(CL):
    lab=label(i,ur,ro)
    frames=[]
    for k in range(st,st+cnt):
        fr=Image.open(f'{P}/{fo}/f{k:04d}.jpg').convert('RGBA')
        a=min(1.0,(k-st)/10)  # label fade in
        l2=lab if a>=1 else Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),lab,a)
        frames.append(Image.alpha_composite(fr,l2).convert('RGB'))
    if prev_tail:
        for j in range(XF):
            frames[j]=Image.blend(prev_tail[j],frames[j],(j+1)/(XF+1))
    body=frames[:-XF] if i<len(CL)-1 else frames
    for f in body: ff.stdin.write(f.tobytes()); n+=1
    prev_tail=frames[-XF:]; last=frames[-1]
end=endcard(last)
for j in range(15):
    ff.stdin.write(Image.blend(last,end,(j+1)/15).tobytes()); n+=1
for j in range(105): ff.stdin.write(end.tobytes()); n+=1
ff.stdin.close(); ff.wait(); print('frames',n, n/FPS,'s')
