import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm, matplotlib.ticker as mt
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import datetime, sys
from load import series
S=series()
PB="/usr/share/fonts/truetype/poppins/Poppins-Bold.ttf"; PX="/usr/share/fonts/truetype/poppins/Poppins-ExtraBold.ttf"; PR=PB; PM=PB
for p in (PB,PX,PR,PM): fm.fontManager.addfont(p)
plt.rcParams["font.family"]=["Poppins","DejaVu Sans"]
BG='#080a10'; GOLD='#e8be5c'; WHITE='#f5f5f5'; GREY='#9aa0ae'; GRID='#1e2230'; UP='#2eaf5a'; DN='#e53935'
W,H=1080,1350
MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def fx(k): return k[0]+(k[1]-0.5)/12
def dur(y): return f"{round(y)} saal" if y>=1.5 else f"{round(y*12)} mahine"
def snap(d,typ,a,b):
    ks=[k for k in d if a<=k<=b]; f=max if typ=='H' else min
    return f(ks,key=lambda k:d[k])
def header(img,t1,t2,sub):
    d=ImageDraw.Draw(img); F=lambda p,s: ImageFont.truetype(p,s)
    lg=Image.open("/home/user/mushtaritrader/dp-trader.jpg").convert("RGB").resize((96,96))
    m=Image.new("L",(96,96),0); ImageDraw.Draw(m).ellipse((0,0,95,95),fill=255)
    d.ellipse((44,40,148,144),fill=GOLD); img.paste(lg,(48,44),m)
    d.text((170,50),"MUSHTARI TRADER",font=F(PX,28),fill=GOLD)
    d.text((170,88),HSUB,font=F(PM,24),fill=GREY)
    d.text((44,170),t1,font=F(PX,66),fill=WHITE)
    tw=d.textlength(t1,font=F(PX,66)); d.text((44+tw+18,170),t2,font=F(PX,66),fill=GOLD)
    d.text((44,258),sub,font=F(PM,27),fill=GREY)
VIDEO=None
HSUB="40 saal ki market cycles"
def chart(key,t1,t2,sub,fmt,tps,events,log=True,start=(1986,1),halv=(),foot="",bottom="",pages="",ylim=None):
    A=[]
    d={k:v for k,v in S[key].items() if k>=start}
    ks=list(d); xs=[fx(k) for k in ks]; ys=[d[k] for k in ks]
    if VIDEO:
        fig=plt.figure(figsize=(10.8/1.22,VIDEO['h']/100/1.22),dpi=122,facecolor=BG); ax=fig.add_axes(VIDEO['pos'],facecolor=BG)
    else:
        fig=plt.figure(figsize=(W/100,H/100),dpi=100,facecolor=BG)
        ax=fig.add_axes([0.085,0.175,0.875,0.585],facecolor=BG)
    if log: ax.set_yscale('log')
    pts=[snap(d,tp[0],tp[1],tp[2]) for tp in tps]+[ks[-1]]
    lo,hi=min(ys),max(ys)
    if ylim: ax.set_ylim(*ylim)
    else: ax.set_ylim(lo*(0.55 if log else 0.9), hi*(2.3 if log else 1.16))
    y0,y1=ax.get_ylim()
    phases=[]
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]; up=d[b]>d[a]
        ax.axvspan(fx(a),fx(b),color=UP if up else DN,alpha=0.10,lw=0)
        ch=(d[b]/d[a]-1)*100; yrs=fx(b)-fx(a)
        ytxt=y1/ (1.35 if log else 1) if log else y1-(y1-y0)*0.05
        phases.append((up,yrs))
        cx=(fx(a)+fx(b))/2
        if i==len(pts)-2 and yrs<1.6 and start[0]<2010: cx=fx(b)+1.35
        A.append(((fx(a)+fx(b))/2 if cx<fx(b) else fx(b),None)); A[-1]=(A[-1][0],ax.text(cx,ytxt,f"{'▲' if up else '▼'} {ch:+.0f}%",ha='center',va='center',fontsize=15 if yrs>4.5 else 12,fontweight='bold',color=UP if up else DN))
        A.append((A[-1][0],ax.text(cx,ytxt/(1.22 if log else 1) if log else ytxt-(y1-y0)*0.045,dur(yrs),ha='center',va='center',fontsize=10.5,color=GREY)))
    for hv in halv:
        h,lab=hv[0],hv[1]; hy=hv[2] if len(hv)>2 else (y0*1.08 if log else y0+(y1-y0)*0.02)
        ax.axvline(fx(h),color=GOLD,lw=1,ls=(0,(3,3)),alpha=.55)
        A.append((fx(h),ax.text(fx(h)+0.08,hy,lab,rotation=90,fontsize=10,color=GOLD,alpha=.85,va='bottom')))
    ax.plot(xs,ys,color=GOLD,lw=2.2,solid_joinstyle='round',zorder=3)
    for p,tp in zip(pts,tps+[('N',0,0)]):
        t=tp[0]; col=WHITE if t=='N' else (UP if t=='L' else DN)
        ax.scatter([fx(p)],[d[p]],s=70,color=col,edgecolor=BG,linewidths=2,zorder=5)
    # turning point labels
    for p,tp in zip(pts,tps+[('N',0,0)]):
        t=tp[0]; lab=f"{fmt(d[p])}\n{MON[p[1]-1]} {p[0]}" if t!='N' else f"Aaj\n{fmt(d[p])}"
        dx,dy,ha=(0,14,'center') if t=='H' else (0,-16,'center') if t=='L' else (9,0,'left')
        if len(tp)>3: dx,dy,ha=tp[3]
        va='center' if dy==0 else ('bottom' if dy>0 else 'top')
        A.append((fx(p),None)); A[-1]=(fx(p),ax.annotate(lab,(fx(p),d[p]),xytext=(dx,dy),textcoords='offset points',ha=ha,va=va,fontsize=12,fontweight='bold',color=GOLD if t=='N' else WHITE,linespacing=1.05,zorder=6))
    for (y,m),lab,dx,dyf in events:
        k=(y,m); v=d[k]
        ax.scatter([fx(k)],[v],s=34,color=WHITE,edgecolor=BG,linewidths=1.5,zorder=6)
        ty=v*dyf if log else v+dyf
        A.append((fx(k),None)); A[-1]=(fx(k),ax.annotate(lab,(fx(k),v),xytext=(fx(k)+dx,ty),textcoords='data',ha='center',va='center',fontsize=10.5,color=WHITE,
            bbox=dict(boxstyle='round,pad=0.3',fc='#161a26',ec='#3a3424',lw=1),arrowprops=dict(arrowstyle='-',color=GREY,lw=0.9),zorder=7))
    for s in ax.spines.values(): s.set_visible(False)
    ax.grid(True,axis='y',color=GRID,lw=0.8); ax.tick_params(colors=GREY,labelsize=12,length=0)
    ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v,_: fmt(v)))
    if log: ax.yaxis.set_minor_formatter(mt.NullFormatter())
    x0=fx(ks[0])-0.3; ax.set_xlim(x0,fx(ks[-1])+(2.6 if start[0]<2010 else 1.0))
    ax.xaxis.set_major_locator(mt.MultipleLocator(5 if start[0]<2010 else 2)); ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v,_: f"{int(v)}"))
    if not bottom: bottom=' · '.join(f"{dur(y)} {'teizi' if u else 'girawat'}" for u,y in phases[:-1])+f" · ab {dur(phases[-1][1])} se {'teizi' if phases[-1][0] else 'girawat'}"
    if VIDEO: return layers(fig,ax,A,xs,ys,key,ks,d,pts)
    fig.text(0.5,0.115,bottom,ha="center",fontsize=15.5,color=WHITE,fontweight='bold')
    fig.text(0.5,0.072,foot,ha='center',fontsize=10.5,color=GREY,linespacing=1.4)
    fig.text(0.5,0.022,"@mushtaritrader  ·  mushtaritrader.com  ·  Sirf taleem ke liye, financial advice nahi"+pages,ha='center',fontsize=11,color=GOLD)
    fig.savefig(f'{key}.png',facecolor=BG); plt.close(fig)
    img=Image.open(f'{key}.png').convert('RGB'); header(img,t1,t2,sub); img.save(f'out/{key}.jpg',quality=93)
    return pts,d

def layers(fig,ax,A,xs,ys,key,ks,d,pts):
    import numpy as np, io
    def grab(transparent):
        b=io.BytesIO(); fig.savefig(b,format='png',facecolor='none' if transparent else BG,transparent=transparent); b.seek(0); return Image.open(b).convert('RGBA')
    lab=[a for _,a in A]
    data=[x for x in list(ax.lines)+list(ax.collections)+list(ax.patches) ]
    for x in data+lab+[ax.texts[i] for i in range(len(ax.texts))]: x.set_visible(False)
    bg=grab(False)
    ax.grid(False); ax.tick_params(labelleft=False,labelbottom=False)
    for x in data: x.set_visible(True)
    fg=grab(True)
    for x in data: x.set_visible(False)
    L=[]
    for x0,a in A:
        a.set_visible(True); im=grab(True); a.set_visible(False)
        bb=im.getbbox()
        if bb: L.append((x0,im.crop(bb),bb[:2]))
    Hh=fig.get_size_inches()[1]*fig.dpi
    tr=lambda x,y: (lambda p:(p[0],Hh-p[1]))(ax.transData.transform((x,y)))
    line=[tr(x,y) for x,y in zip(xs,ys)]
    plt.close(fig)
    return dict(bg=bg,fg=fg,labels=[(tr(x0,ax.get_ylim()[0])[0],im,pos) for x0,im,pos in L],line=line,xpix=lambda yr: tr(yr,ax.get_ylim()[0])[0],xs=xs)
