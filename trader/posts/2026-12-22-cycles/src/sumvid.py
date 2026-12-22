import sys, os, subprocess, re, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'/home/user/mushtari-videos/auto'); import cinema_engine as C
from scripts import FOLLOW
segs=[(0,"Hi Merchant Family! 40 saal ki 5 bari markets, ek nazar mein. Dekhiye kaun kahan khara hai.","हाय Merchant Family! चालीस साल की पाँच बड़ी markets, एक नज़र में। देखिए कौन कहाँ खड़ा है।"),
(1,"Sona February 2026 mein 5,020 dollar ki top par tha. Aaj 3,612 par hai, yani 28% neeche.","सोना February दो हज़ार छब्बीस में पाँच हज़ार बीस dollar की top पर था। आज तीन हज़ार छह सौ बारह पर है, यानी अट्ठाईस percent नीचे।"),
(2,"Chandi 93 dollar ki top se 55% gir kar aaj 42 dollar par hai.","चाँदी तिरानवे dollar की top से पचपन percent गिर कर आज बयालीस dollar पर है।"),
(3,"Dollar Index January 2026 mein 97 par tha, aaj 106. Yani dollar 10% mazboot hua.","Dollar Index January दो हज़ार छब्बीस में सत्तानवे पर था, आज एक सौ छह। यानी dollar दस percent मज़बूत हुआ।"),
(4,"Bitcoin 1 lakh 16 hazaar ki top se 61% gir kar aaj 45 hazaar dollar par hai.","Bitcoin एक लाख सोलह हज़ार की top से इकसठ percent गिर कर आज पैंतालीस हज़ार dollar पर है।"),
(5,"Aur crude oil 58 dollar se 41% upar ja kar aaj 82 dollar par hai.","और crude oil अट्ठावन dollar से इकतालीस percent ऊपर जा कर आज बयासी dollar पर है।"),
(5,"Har market ka apna cycle hai. Har ek ki poori kahani alag video mein dekhiye.","हर market का अपना cycle है। हर एक की पूरी कहानी अलग video में देखिए।"),
(5,)+FOLLOW]
D='v/summary'; os.makedirs(D,exist_ok=True); aud=[]
for i,(k,rom,say) in enumerate(segs):
    f=f'{D}/s{i}.mp3'; C.voice(say,f,'laksh',speed=1.05)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-ac','1','-ar','44100',f'{D}/s{i}.wav'],check=True)
    with wave.open(f'{D}/s{i}.wav') as w: aud.append(np.frombuffer(w.readframes(w.getnframes()),np.int16))
SR=44100; INTRO=0.6; GAP=0.32; OUT=2.4; tl=[]; t=INTRO; pcm=[np.zeros(int(SR*INTRO),np.int16)]
for a in aud: d=len(a)/SR; tl.append((t,t+d)); pcm+=[a,np.zeros(int(SR*GAP),np.int16)]; t+=d+GAP
TOT=t+OUT; pcm.append(np.zeros(int(SR*OUT),np.int16))
with wave.open(f'{D}/voice.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(pcm).tobytes())
W,H=1080,1920; PB="/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; GOLD=(232,190,92); WHITE=(245,245,245)
F=lambda s: ImageFont.truetype(PB,s)
TOP=330
def frame_for(k):
    im=Image.new('RGB',(W,H),(8,10,16)); im.paste(Image.open(f'cov/c{k}.png').convert('RGB'),(0,TOP)); return np.array(im)
FR=[frame_for(k).astype(np.float32) for k in range(6)]
def capimg(base,txt):
    img=Image.fromarray(base.astype(np.uint8)); dr=ImageDraw.Draw(img); size=48
    while True:
        f=F(size); lines=[]; cur=''
        for w_ in txt.split():
            t_=(cur+' '+w_).strip()
            if dr.textlength(t_,font=f)<=990: cur=t_
            else: lines.append(cur); cur=w_
        lines.append(cur)
        if len(lines)*size*1.28<=250 or size<32: break
        size-=4
    lh=size*1.28; y=50+(250-lh*len(lines))/2
    for ln in lines:
        x=(W-dr.textlength(ln,font=f))/2
        for w_ in ln.split(' '):
            dr.text((x,y),w_,font=f,fill=GOLD if re.search(r'[\d$%]',w_) else WHITE); x+=dr.textlength(w_+' ',font=f)
        y+=lh
    return np.array(img).astype(np.float32)
CAP=[capimg(FR[s[0]],s[1]) for s in segs]
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',f'{D}/v.mp4'],stdin=subprocess.PIPE)
prev=FR[0]
for n in range(int(TOT*30)):
    tt=n/30; ci=None
    for i,(a,b) in enumerate(tl):
        nb=tl[i+1][0] if i+1<len(tl) else TOT
        if a-0.2<=tt<nb: ci=i; break
    if ci is None: fr=FR[0]
    else:
        al=min(1,(tt-tl[ci][0]+0.2)/0.35); old=CAP[ci-1] if ci>0 else FR[0]
        fr=old*(1-al)+CAP[ci]*al
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
out='/home/user/mushtari-videos/trader/videos/cycle-summary.mp4'
mus='/home/user/mushtari-videos/auto/assets/music/trader_beat.mp3'
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{D}/v.mp4','-i',f'{D}/voice.wav','-stream_loop','-1','-i',mus,'-filter_complex',
 f'[2:a]volume=0.10,afade=t=out:st={TOT-2}:d=2[m];[1:a]volume=1.0[v];[v][m]amix=inputs=2:duration=first:dropout_transition=0,volume=2[a]',
 '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',out],check=True)
print('OK',out,round(TOT,1))
