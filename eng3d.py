import numpy as np, math
from PIL import Image, ImageDraw
W,H=720,1280; F=950
CUBE=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)],float)
IDX=lambda x,y,z:(x>0)*4+(y>0)*2+(z>0)
FACES=[((0,0,-1),[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1)]),((0,0,1),[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]),
((-1,0,0),[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)]),((1,0,0),[(1,-1,-1),(1,-1,1),(1,1,1),(1,1,-1)]),
((0,-1,0),[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)]),((0,1,0),[(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)])]
L=np.array([-0.45,0.8,-0.5]); L/=np.linalg.norm(L)
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def cproj(cam,pts,zn=0.6):
    P=[]
    for p in pts:
        d=np.asarray(p,float)-cam.pos; P.append((d@cam.right,d@cam.up,d@cam.fwd))
    out=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)]; ia,ib=a[2]>=zn,b[2]>=zn
        if ia: out.append(a)
        if ia!=ib:
            t=(zn-a[2])/(b[2]-a[2]); out.append(tuple(a[k]+(b[k]-a[k])*t for k in range(3)))
    if len(out)<3: return None
    return [(W/2+F*q[0]/q[2],H/2-F*q[1]/q[2]) for q in out]
class Cam:
    def __init__(s,pos,target,roll=0):
        s.pos=np.array(pos,float); fwd=np.array(target,float)-s.pos; s.fwd=fwd/np.linalg.norm(fwd)
        up=np.array([math.sin(roll),math.cos(roll),0.0])
        s.right=np.cross(up,s.fwd); s.right/=np.linalg.norm(s.right); s.up=np.cross(s.fwd,s.right)
    def proj(s,p):
        d=np.asarray(p,float)-s.pos
        z=d@s.fwd
        return (W/2+F*(d@s.right)/z, H/2-F*(d@s.up)/z, z)
class Scene:
    def __init__(s,cam): s.cam=cam; s.items=[]; s.under=[]
    def box(s,c,size,color,Rb=None,T=(0,0,0),pivot=None,ang=0,ol=(25,20,35),angz=0):
        v=CUBE*np.array(size)+np.array(c); nrm=np.array([f[0] for f in FACES],float)
        if ang:
            pv=np.array(pivot,float); R=Rx(ang); v=(v-pv)@R.T+pv; nrm=nrm@R.T
        if angz:
            pv=np.array(pivot,float); R=Rz(angz); v=(v-pv)@R.T+pv; nrm=nrm@R.T
        if Rb is not None: v=v@Rb.T; nrm=nrm@Rb.T
        v=v+np.array(T)
        for fi,(n0,corn) in enumerate(FACES):
            pts=[v[IDX(*[1 if q>0 else -1 for q in k])] for k in corn]
            cen=sum(pts)/4; n=nrm[fi]
            if n@(s.cam.pos-cen)<=0: continue
            c2=cproj(s.cam,pts)
            if c2 is None: continue
            zs=[(np.asarray(p,float)-s.cam.pos)@s.cam.fwd for p in pts]
            sh=0.42+0.58*max(0,n@L)
            col=tuple(int(min(255,c_*sh)) for c_ in color)
            s.items.append((sum(zs)/4,c2,col,ol))
    def quad(s,pts,color,under=True):
        c=s.cam; P=[]
        for p in pts:
            d=np.asarray(p,float)-c.pos; P.append(np.array([d@c.right,d@c.up,d@c.fwd]))
        out=[]; zn=0.6
        for i in range(len(P)):
            a,b=P[i],P[(i+1)%len(P)]
            ia,ib=a[2]>=zn,b[2]>=zn
            if ia: out.append(a)
            if ia!=ib:
                t=(zn-a[2])/(b[2]-a[2]); out.append(a+(b-a)*t)
        if len(out)<3: return
        s.under.append(([(W/2+F*q[0]/q[2],H/2-F*q[1]/q[2]) for q in out],color))
    def render(s,bg):
        im=bg.copy(); d=ImageDraw.Draw(im,'RGBA')
        for pts,col in s.under: d.polygon(pts,fill=col)
        for z,pts,col,ol in sorted(s.items,key=lambda t:-t[0]):
            d.polygon(pts,fill=col); d.line(pts+[pts[0]],fill=ol,width=3)
        return im
