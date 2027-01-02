import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class GLB:
    def __init__(s,path):
        b=open(path,'rb').read(); off=12; s.bin=None
        while off<len(b):
            L,T=struct.unpack('<II',b[off:off+8]); d=b[off+8:off+8+L]
            if T==0x4E4F534A: s.j=json.loads(d)
            else: s.bin=d
            off+=8+L
    def acc(s,i):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]; n=NC[a['type']]; dt=CT[a['componentType']]
        o=bv.get('byteOffset',0)+a.get('byteOffset',0); cnt=a['count']
        st=bv.get('byteStride',0); isz=np.dtype(dt).itemsize*n
        if st and st!=isz:
            arr=np.frombuffer(s.bin,dtype=np.uint8,count=st*cnt,offset=o).reshape(cnt,st)[:,:isz].copy().view(dt).reshape(cnt,n)
        else: arr=np.frombuffer(s.bin,dtype=dt,count=cnt*n,offset=o).reshape(cnt,n)
        if a.get('normalized') and dt!=np.float32: arr=arr.astype(np.float32)/np.iinfo(dt).max
        return arr.astype(np.float32)
