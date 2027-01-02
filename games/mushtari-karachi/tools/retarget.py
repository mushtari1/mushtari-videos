# Offline tool (v5.3): retarget Quaternius UAL 1/2 (CC0) clips onto our MakeHuman rig.
# Usage: python3 tools/retarget.py kdata/people.js kdata/anim.js AnimationLibrary_Godot_Standard.glb UAL2_Standard.glb
# Retarget Quaternius UAL (CC0) clips onto the Mushtari Karachi 13-bone MakeHuman rig (24 angles + hip offset per frame)
import sys, json, base64, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from scipy.optimize import least_squares
from fk import Rig
PEOPLE, OUT = sys.argv[1], sys.argv[2]
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def yxz(M):
    b=np.arcsin(np.clip(-M[1,2],-1,1)); a=np.arctan2(M[0,2],M[2,2]); c=np.arctan2(M[1,0],M[1,1]); return a,b,c
def nrm(v): return v/np.linalg.norm(v)
def rot(M): R=M[:3,:3].copy(); 
def rotof(M):
    R=M[:3,:3]; U,_,Vt=np.linalg.svd(R); return U@Vt
# ---- our rig rest vectors (male LOD0)
s=open(PEOPLE).read(); KP=json.loads(s[s.index('=')+1:].rstrip().rstrip(';')); d=KP['m0']
piv=np.array(d['piv']); P=np.frombuffer(base64.b64decode(d['p']),np.int16).reshape(-1,3)/2000.; B=np.frombuffer(base64.b64decode(d['s']),np.uint16).reshape(-1,4)[:,0]
def hand(bi):
    v=P[B==bi]; lo=v[:,1].min(); return v[v[:,1]<lo+.09].mean(0)
def toe(bi):
    v=P[B==bi]; hi=v[:,2].max(); return v[v[:,2]>hi-.05].mean(0)
REST={'uaL':nrm(piv[4]-piv[3]),'faL':nrm(hand(4)-piv[4]),'uaR':nrm(piv[6]-piv[5]),'faR':nrm(hand(6)-piv[6]),
      'thL':nrm(piv[8]-piv[7]),'shL':nrm(piv[11]-piv[8]),'ftL':nrm(toe(11)-piv[11]),'thR':nrm(piv[10]-piv[9]),'shR':nrm(piv[12]-piv[10]),'ftR':nrm(toe(12)-piv[12])}
HIP=piv[0][1]
def heel(bi):
    v=P[B==bi]; lo=v[:,2].min(); return v[v[:,2]<lo+.04].mean(0)*[1,0,1]+[0,.0,0]
FOOTPTS={11:[piv[11]*[1,0,1],heel(11),toe(11)*[1,0,1]],12:[piv[12]*[1,0,1],heel(12),toe(12)*[1,0,1]]}   # ground points of each foot at rest (y = 0)
def ourfoot(o):
    # lowest foot point of our rig for the 24 angles in o (same bone math as the shader)
    R={0:Ry(o[15])@Rx(o[16])@Rz(o[17]),7:Rz(o[18])@Rx(o[11]),8:Rx(o[12]),9:Rz(o[19])@Rx(o[13]),10:Rx(o[14]),11:Rx(o[22]),12:Rx(o[23])}
    par={11:8,8:7,7:0,12:10,10:9,9:0,0:-1}; lo=9
    for f in (11,12):
        for q in FOOTPTS[f]:
            b=f; q=np.array(q,float)
            while b>=0: q=R[b]@(q-piv[b])+piv[b]; b=par[b]
            lo=min(lo,q[1])
    return lo
MAP1={'hips':'DEF-hips','chest':'DEF-spine.003','head':'DEF-head','uaL':'DEF-upper_arm.L','faL':'DEF-forearm.L','hdL':'DEF-hand.L','uaR':'DEF-upper_arm.R','faR':'DEF-forearm.R','hdR':'DEF-hand.R',
      'thL':'DEF-thigh.L','shL':'DEF-shin.L','ftL':'DEF-foot.L','toL':'DEF-toe.L','thR':'DEF-thigh.R','shR':'DEF-shin.R','ftR':'DEF-foot.R','toR':'DEF-toe.R'}
MAP2={'hips':'pelvis','chest':'spine_03','head':'Head','uaL':'upperarm_l','faL':'lowerarm_l','hdL':'hand_l','uaR':'upperarm_r','faR':'lowerarm_r','hdR':'hand_r',
      'thL':'thigh_l','shL':'calf_l','ftL':'foot_l','toL':'ball_l','thR':'thigh_r','shR':'calf_r','ftR':'foot_r','toR':'ball_r'}
def armsolve(Dc,u,w,side,x0):
    r0=REST['ua'+side]; f0=REST['fa'+side]; ul=Dc.T@u; wl=Dc.T@w
    def res(p):
        z,x,tw,f=p; R3=Rz(z)@Rx(x)@Ry(tw)
        return np.concatenate([R3@r0-ul,(R3@Rx(f)@f0-wl)*.8,[.04*tw,.02*z,.02*x]])
    r=least_squares(res,x0,bounds=([-3.3,-3.5,-2.2,-2.7],[3.3,1.8,2.2,.05])); return r.x
def legsolve(D0,t,sh,ft,side,x0):
    t0=REST['th'+side]; s0=REST['sh'+side]; f0=REST['ft'+side]; tl=D0.T@t; sl=D0.T@sh; fl=D0.T@ft
    def res(p):
        z,x,k,a=p; R7=Rz(z)@Rx(x)
        return np.concatenate([R7@t0-tl,R7@Rx(k)@s0-sl,(R7@Rx(k)@Rx(a)@f0-fl)*.6,[.02*z]])
    r=least_squares(res,x0,bounds=([-1.2,-2.6,-.05,-1.2],[1.2,1.2,2.7,1.2])); return r.x
def clip(rig,M,an,fps=20,loop=True,yaw=None):
    W0=rig.world(rig.rest()); n=lambda k:rig.name[M[k]]
    Rh0=rotof(W0[n('hips')]); Rc0=rotof(W0[n('chest')]); Rhd0=rotof(W0[n('head')]); hy0=W0[n('hips')][1,3]; hx0=W0[n('hips')][0,3]; hz0=W0[n('hips')][2,3]
    dur=rig.duration(an); N=max(2,int(round(dur*fps))+ (0 if loop else 1)); fr=[]
    xa={'L':np.array([0.,0,0,0]),'R':np.array([0.,0,0,0])}; xl={'L':np.array([0.,0,0,0]),'R':np.array([0.,0,0,0])}
    feet=[]
    for i in range(N):
        t=min(dur,i*dur/(N if loop else N-1)); W=rig.sample(an,t)
        if yaw is not None:
            a=yaw(t/dur); Y=np.eye(4); Y[:3,:3]=Ry(a); C=np.eye(4); C[0,3]=hx0; C[2,3]=hz0; Ci=np.eye(4); Ci[0,3]=-hx0; Ci[2,3]=-hz0; YY=C@Y@Ci
            W={k:YY@v for k,v in W.items()}
        p=lambda k:W[n(k)][:3,3]
        D0=rotof(W[n('hips')])@Rh0.T; Dc=rotof(W[n('chest')])@Rc0.T; Dh=rotof(W[n('head')])@Rhd0.T
        hipY,hipX,hipZ=yxz(D0); chY,chX,chZ=yxz(D0.T@Dc); hdY,hdX,_=yxz(Dc.T@Dh)
        o=np.zeros(28); PP={'chX':0,'chY':1,'chZ':2,'hdX':3,'hdY':4,'uaLX':5,'uaLZ':6,'faL':7,'uaRX':8,'uaRZ':9,'faR':10,'thL':11,'shL':12,'thR':13,'shR':14,'hipY':15,
                              'hipX':16,'hipZ':17,'thLZ':18,'thRZ':19,'uaLY':20,'uaRY':21,'ftL':22,'ftR':23}
        o[[0,1,2,3,4,15,16,17]]=[chX,chY,chZ,hdX,hdY,hipY,hipX,hipZ]
        for sd in 'LR':
            a=armsolve(Dc,nrm(p('fa'+sd)-p('ua'+sd)),nrm(p('hd'+sd)-p('fa'+sd)),sd,xa[sd]); xa[sd]=a
            o[PP['ua'+sd+'Z']],o[PP['ua'+sd+'X']],o[PP['ua'+sd+'Y']],o[PP['fa'+sd]]=a
            fd=rotof(W[n('ft'+sd)])@rotof(W0[n('ft'+sd)]).T@REST['ft'+sd]   # the source foot's turn from its (flat) rest, applied to our foot
            l=legsolve(D0,nrm(p('sh'+sd)-p('th'+sd)),nrm(p('ft'+sd)-p('sh'+sd)),fd,sd,xl[sd]); xl[sd]=l
            o[PP['th'+sd+'Z']],o[PP['th'+sd]],o[PP['sh'+sd]],o[PP['ft'+sd]]=l
        sc=HIP/hy0; o[24]=(p('hips')[1]-hy0)*sc; o[25]=(p('hips')[0]-hx0)*sc; o[26]=(p('hips')[2]-hz0)*sc
        feet.append([p('ftL')-p('hips'),p('ftR')-p('hips'),p('ftL'),p('ftR')])
        if an not in ('Death01','LayToIdle','Swim_Fwd_Loop'):
            slo=min(p('ftL')[1],p('ftR')[1],p('toL')[1],p('toR')[1]); slo0=min(W0[n('ftL')][1,3],W0[n('toL')][1,3])
            o[24]=-ourfoot(o)+max(0,slo-slo0)*sc   # our own feet on the ground, plus the source's flight height (running)
        fr.append(o[:27])
    fr=np.array(fr); fr[:,:24]=np.unwrap(fr[:,:24],axis=0)
    info={'dur':round(dur,3),'n':N,'loop':loop}
    if loop:
        # ground speed from the stance foot, and phase offset so that the left foot is most forward at u = .25
        dz=[]; 
        for i in range(N):
            j=(i+1)%N; fl,fr_=feet[i][2],feet[i][3]; gl,gr=feet[j][2],feet[j][3]
            f,g=(fl,gl) if fl[1]<fr_[1] else (fr_,gr); dz.append((g[2]-f[2])*N/dur)
        sp=-np.median(dz); info['speed']=round(float(sp),3)
        k=int(np.argmax([f[0][2] for f in feet])); sh=(k-int(round(.25*N)))%N; fr=np.roll(fr,-sh,axis=0); info['shift']=sh
    return fr,info
CL=[('idle','Idle_Loop',1,1),('talk','Idle_Talking_Loop',1,1),('walk','Walk_Loop',1,1),('jog','Jog_Fwd_Loop',1,1),('run','Sprint_Loop',1,1),
    ('sit','Sitting_Idle_Loop',1,1),('sittalk','Sitting_Talking_Loop',1,1),('drive','Driving_Loop',1,1),('jab','Punch_Jab',1,0),('cross','Punch_Cross',1,0),
    ('hit','Hit_Chest',1,0),('guard','Punch_Enter',1,0),('fall','Death01',1,0),('swim','Swim_Fwd_Loop',1,1),('getup','LayToIdle',2,0),('phone','Idle_TalkingPhone_Loop',2,1),
    ('carry','Walk_Carry_Loop',2,1),('eat','Consume',2,0),('fold','Idle_FoldArms_Loop',2,1)]
R1=Rig(sys.argv[3]); R2=Rig(sys.argv[4]); out={}
def lie(rig,M,an,t):
    W=rig.sample(an,t); h=W[rig.name[M['hips']]][:3,3]; hd=W[rig.name[M['head']]][:3,3]; return np.arctan2(hd[0]-h[0],hd[2]-h[2])
dF=lie(R1,MAP1,'Death01',R1.duration('Death01')); dG=lie(R2,MAP2,'LayToIdle',0); DEL=(dG-dF+np.pi)%(2*np.pi)-np.pi
print('lying head dir fall',dF,'getup',dG,'delta',DEL)
sm=lambda u:np.clip((u-.25)/.35,0,1)**2*(3-2*np.clip((u-.25)/.35,0,1))
YAW={'fall':lambda u:DEL*sm(u)}
for k,an,src,lp in CL:
    rig,M=(R1,MAP1) if src==1 else (R2,MAP2)
    fr,info=clip(rig,M,an,20,bool(lp),YAW.get(k))
    q=np.round(fr*1000).astype(np.int16)
    out[k]={'i':info,'src':an,'d':base64.b64encode(q.tobytes()).decode()}
    print(k,an,info,'hipX',np.round(fr[[0,-1],16],2), 'range',np.round(fr.min(0),2)[[5,6,7,11,12,22,24]],np.round(fr.max(0),2)[[5,6,7,11,12,22,24]],flush=True)
open(OUT,'w').write('/* Motion clips: Quaternius Universal Animation Library 1 and 2 (CC0 1.0, quaternius.com, mirrored on opengameart.org),\n   retargeted for Mushtari Karachi onto our 13-bone MakeHuman (CC0) rig: 27 int16 values per frame (angles in mrad, hip offset in mm), 20 fps. */\nwindow.KANIM='+json.dumps({'fps':20,'nv':27,'c':out},separators=(',',':'))+';\n')
