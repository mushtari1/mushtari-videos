import numpy as np
from glb import GLB
def qmul(a,b):
    x1,y1,z1,w1=a; x2,y2,z2,w2=b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def qmat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Rig:
    def __init__(s,path):
        s.g=GLB(path); j=s.g.j; s.nodes=j['nodes']; s.name={n.get('name'):i for i,n in enumerate(s.nodes)}
        s.parent={}
        for i,n in enumerate(s.nodes):
            for c in n.get('children',[]): s.parent[c]=i
        s.anims={a['name']:a for a in j['animations']}
    def rest(s):
        T={}
        for i,n in enumerate(s.nodes):
            T[i]=[np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)]
        return T
    def duration(s,an):
        a=s.anims[an]; return max(float(s.g.acc(sm['input'])[-1,0]) for sm in a['samplers'])
    def sample(s,an,t):
        T=s.rest(); a=s.anims[an]
        for ch in a['channels']:
            sm=a['samplers'][ch['sampler']]; ti=s.g.acc(sm['input'])[:,0]; v=s.g.acc(sm['output'])
            p=ch['target']['path']; nd=ch['target']['node']
            if p not in ('translation','rotation','scale'): continue
            if t<=ti[0]: val=v[0]
            elif t>=ti[-1]: val=v[-1]
            else:
                k=np.searchsorted(ti,t)-1; u=(t-ti[k])/(ti[k+1]-ti[k]); a0=v[k].astype(float); b0=v[k+1].astype(float)
                if p=='rotation':
                    if np.dot(a0,b0)<0: b0=-b0
                    val=a0*(1-u)+b0*u; val/=np.linalg.norm(val)
                else: val=a0*(1-u)+b0*u
            T[nd][['translation','rotation','scale'].index(p)]=np.array(val,float)
        return s.world(T)
    def world(s,T):
        W={}
        def w(i):
            if i in W: return W[i]
            t,q,sc=T[i]; M=np.eye(4); M[:3,:3]=qmat(q)*sc; M[:3,3]=t
            if i in s.parent: M=w(s.parent[i])@M
            W[i]=M; return M
        for i in range(len(s.nodes)): w(i)
        return W
