import sys, os, subprocess, json, re, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,'/home/user/mushtari-videos/auto')
key=sys.argv[1]; FPS=30; W,H=1080,1920
import make; make.VIDEO={'h':1120,'pos':[0.11,0.065,0.79,0.92]}
sys.argv=['x',key]; G={}
PSXK={'kse','pso','hbl','ffc','mebl','scbpl','sazew'}
exec(open('psx.py' if key in PSXK else 'rest.py').read(),G); R=G['R']
from scripts import S, TITLE
import psx_scripts; S.update(psx_scripts.S); TITLE.update(psx_scripts.TITLE)
import cinema_engine as C
D=f'v/{key}'; os.makedirs(D,exist_ok=True)
segs=S[key]; aud=[]
for i,(to,rom,say) in enumerate(segs):
    f=f'{D}/s{i}.mp3'; C.voice(say,f,'laksh',speed=1.05)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-ac','1','-ar','44100',f'{D}/s{i}.wav'],check=True)
    with wave.open(f'{D}/s{i}.wav') as w: aud.append(np.frombuffer(w.readframes(w.getnframes()),np.int16))
SR=44100; INTRO=0.7; GAP=0.32; OUT=2.6
tl=[]; t=INTRO; pcm=[np.zeros(int(SR*INTRO),np.int16)]
for a in aud:
    d=len(a)/SR; tl.append((t,t+d)); pcm+= [a,np.zeros(int(SR*GAP),np.int16)]; t+=d+GAP
TOT=t+OUT; pcm.append(np.zeros(int(SR*OUT),np.int16))
with wave.open(f'{D}/voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(pcm).tobytes())
# wipe year as function of time
xs=R['xs']; y_start=xs[0]-0.05; y_end=xs[-1]+0.02
keys=[(0,y_start)]; prev=y_start
for (a,b),(to,_,_) in zip(tl,segs):
    to=min(max(to,prev),y_end); keys+= [(a,prev),(b,to)]; prev=to
def year_at(tt):
    for (t0,y0),(t1,y1) in zip(keys,keys[1:]):
        if t0<=tt<=t1: u=(tt-t0)/max(t1-t0,1e-6); u=u*u*(3-2*u); return y0+(y1-y0)*u
    return keys[-1][1]
# static frame
PB="/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; PX="/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf"
F=lambda p,s: ImageFont.truetype(p,s)
GOLD=(232,190,92); WHITE=(245,245,245); GREY=(160,166,180)
base=Image.new('RGB',(W,H),(8,10,16)); g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse((-250,-350,W+250,520),fill=80)
base.paste(Image.new('RGB',(W,H),(120,80,10)),(0,0),g.filter(ImageFilter.GaussianBlur(120))); d=ImageDraw.Draw(base)
lg=Image.open("/home/user/mushtaritrader/dp-trader.jpg").convert("RGB").resize((92,92)); m=Image.new("L",(92,92),0); ImageDraw.Draw(m).ellipse((0,0,91,91),fill=255)
d.ellipse((44,44,144,144),fill=GOLD); base.paste(lg,(48,48),m)
d.text((166,54),"MUSHTARI TRADER",font=F(PX,30),fill=GOLD); d.text((166,94),TITLE[key][2],font=F(PB,26),fill=GREY)
t1,t2,_=TITLE[key]; d.text((44,160),t1,font=F(PX,88),fill=WHITE); d.text((44+d.textlength(t1,font=F(PX,88))+22,160),t2,font=F(PX,88),fill=GOLD)
CY=282; CHY=520
d.text((W//2-d.textlength("@mushtaritrader · mushtaritrader.com",font=F(PB,30))/2,1652),"@mushtaritrader · mushtaritrader.com",font=F(PB,30),fill=GOLD)
d.text((W//2-d.textlength("Sirf taleem ke liye, financial advice nahi",font=F(PB,22))/2,1696),"Sirf taleem ke liye, financial advice nahi",font=F(PB,22),fill=GREY)
base.paste(R['bg'].convert('RGB'),(0,CHY))
basea=np.array(base)
fg=np.array(R['fg']).astype(np.float32); fga=fg[...,3:4]/255.0; fgc=fg[...,:3]
labels=[(x,np.array(im).astype(np.float32),pos) for x,im,pos in R['labels']]
line=R['line']; lx=np.array([p[0] for p in line]); xpix=R['xpix']
def caption(img,txt,alpha):
    dr=ImageDraw.Draw(img); size=46
    while True:
        f=F(PB,size); words=txt.split(); lines=[]; cur=''
        for w_ in words:
            t_=(cur+' '+w_).strip()
            if dr.textlength(t_,font=f)<=990: cur=t_
            else: lines.append(cur); cur=w_
        lines.append(cur)
        if len(lines)*size*1.28<=212 or size<32: break
        size-=4
    lh=size*1.28; y=CY+(212-lh*len(lines))/2
    for ln in lines:
        x=(W-dr.textlength(ln,font=f))/2
        for w_ in ln.split(' '):
            col=GOLD if re.search(r'[\d$%]',w_) else WHITE
            col=tuple(int(c*alpha+8*(1-alpha)) for c in col)
            dr.text((x,y),w_,font=f,fill=col); x+=dr.textlength(w_+' ',font=f)
        y+=lh
first={}
bgc=basea[CHY:CHY+1120].astype(np.float32)
FULL=(bgc*(1-fga)+fgc*fga)
BGU=basea[CHY:CHY+1120].copy(); FULLU=np.clip(FULL,0,255).astype(np.uint8)
caps=[]
for (to,rom,say) in segs:
    ci=Image.new('RGB',(W,210),(0,0,0)); 
    caps.append(ci)
CAPBG=basea[CY-5:CY+225].copy()
capimgs=[]
for (to,rom,say) in segs:
    im=Image.fromarray(CAPBG.copy()); 
    tmp=Image.new('RGB',(W,H)); tmp.paste(im,(0,CY-5)); caption(tmp,rom,1.0)
    capimgs.append(np.array(tmp)[CY-5:CY+225].astype(np.float32))
CAPF=CAPBG.astype(np.float32)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',f'{D}/v.mp4'],stdin=subprocess.PIPE)
N=int(TOT*FPS); fr=basea.copy()
for n in range(N):
    tt=n/FPS; yr=year_at(tt); xc=int(xpix(yr))
    reg=fr[CHY:CHY+1120]
    x0=max(0,min(W,xc-18)); x1=max(0,min(W,xc))
    reg[:,:x0]=FULLU[:,:x0]; reg[:,x1:]=BGU[:,x1:]
    if x1>x0:
        r=np.clip((xc-np.arange(x0,x1))/18.0,0,1)[None,:,None]*fga[:,x0:x1]
        reg[:,x0:x1]=np.clip(bgc[:,x0:x1]*(1-r)+fgc[:,x0:x1]*r,0,255).astype(np.uint8)
    for i,(lx0,im,(px,py)) in enumerate(labels):
        if xc>=lx0-2:
            first.setdefault(i,tt); al=min(1,(tt-first[i])/0.35)
            h_,w_=im.shape[:2]; sub=reg[py:py+h_,px:px+w_].astype(np.float32); aa=im[...,3:4]/255.0*al
            reg[py:py+h_,px:px+w_]=np.clip(sub*(1-aa)+im[...,:3]*aa,0,255).astype(np.uint8)
    ci=None
    for i,(a_,b_) in enumerate(tl):
        nb=tl[i+1][0] if i+1<len(tl) else TOT
        if a_-0.15<=tt<nb: ci=i; break
    if ci is None: fr[CY-5:CY+225]=CAPBG
    else:
        al=min(1,(tt-tl[ci][0]+0.15)/0.25); fr[CY-5:CY+225]=np.clip(CAPF*(1-al)+capimgs[ci]*al,0,255).astype(np.uint8)
    img=Image.fromarray(fr)
    k=int(np.searchsorted(lx,xc))-1
    if 0<=k<len(line) and yr<y_end-0.01:
        hx,hy=line[k]; dd=ImageDraw.Draw(img,'RGBA'); hy+=CHY
        pulse=10+3*math.sin(tt*9)
        dd.ellipse((hx-pulse*2.2,hy-pulse*2.2,hx+pulse*2.2,hy+pulse*2.2),fill=(232,190,92,55)); dd.ellipse((hx-9,hy-9,hx+9,hy+9),fill=GOLD,outline=(255,255,255),width=2)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
mus='/home/user/mushtari-videos/auto/assets/music/trader_beat.mp3'
out=f'/home/user/mushtari-videos/trader/videos/'+('psx' if key in PSXK else 'cycle')+f'-{key}.mp4'; os.makedirs(os.path.dirname(out),exist_ok=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{D}/v.mp4','-i',f'{D}/voice.wav','-stream_loop','-1','-i',mus,'-filter_complex',
 f'[2:a]volume=0.10,afade=t=out:st={TOT-2}:d=2[m];[1:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:dropout_transition=0,volume=2[a]',
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',out],check=True)
print('OK',out,round(TOT,1))
