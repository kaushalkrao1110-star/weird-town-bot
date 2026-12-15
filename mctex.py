import numpy as np, math
from PIL import Image, ImageDraw
from eng3d2 import *
from eng3d import cproj, Rx, Ry, Rz, CUBE, IDX, FACES
import eng3d2
PAL=[(220,60,70),(60,190,120),(240,150,40),(150,90,220),(60,170,220),(230,100,170),(200,200,70)]
def _rs(seed): return np.random.RandomState(seed)
def _img(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGB').convert('RGBA')
def _noise(base,var,w=16,h=16,seed=0,dark=0.0,light=0.0):
    r=_rs(seed); a=np.zeros((h,w,3)); lv=r.randint(-2,3,size=(h,w))/2.0
    for k in range(3): a[...,k]=base[k]+lv*var
    m=r.rand(h,w); a[m<dark]-=var*1.6; a[m>1-light]+=var*1.4
    return a
def t_grass_top(): return _img(_noise((104,170,64),20,seed=1,dark=.12,light=.08))
def t_dirt():
    a=_noise((134,96,67),20,seed=2,dark=.14,light=.08); r=_rs(22)
    for _ in range(6):
        x,y=r.randint(0,16,2); a[y,x]=(120,118,114)
    return _img(a)
def t_grass_side():
    a=_noise((134,96,67),20,seed=3,dark=.14,light=.08); g=_noise((104,170,64),20,seed=1,dark=.12,light=.08); r=_rs(33)
    for x in range(16):
        d=3+r.randint(0,3); a[:d,x]=g[:d,x]
    return _img(a)
def t_stone(): return _img(_noise((125,125,125),16,seed=4,dark=.12))
def t_cobble():
    a=np.zeros((16,16,3)); r=_rs(5); y=0
    for hgt in (5,6,5):
        x=0
        while x<16:
            w=min(r.randint(4,8),16-x); v=r.randint(92,138)
            a[y:y+hgt,x:x+w]=v; a[y:y+hgt,x]=65; a[y,x:x+w]=65; x+=w
        y+=hgt
    return _img(a+(r.rand(16,16,1)-.5)*10)
def t_log_side():
    r=_rs(6); a=_noise((104,82,50),10,seed=6)
    for x in range(16): a[:,x]+=(r.rand()-.5)*34
    return _img(a)
def t_log_top():
    a=np.zeros((16,16,3))
    for y in range(16):
        for x in range(16):
            d=max(abs(x-7.5),abs(y-7.5)); a[y,x]=(104,82,50) if d>6.2 else ((165,135,82) if int(d)%2==0 else (146,116,68))
    return _img(a+(_rs(7).rand(16,16,1)-.5)*8)
def t_leaves(): return _img(_noise((58,130,40),24,seed=8,dark=.28,light=.14))
def t_cloud(): return _img(_noise((250,250,252),3,seed=10))
def _px(rows,pal):
    a=np.zeros((len(rows),len(rows[0]),3))
    for y,row in enumerate(rows):
        for x,ch in enumerate(row): a[y,x]=pal[ch]
    return a
def _nz(a,seed,amt=7): return a+(_rs(seed).rand(a.shape[0],a.shape[1],1)-.5)*amt
SK=(205,155,115)
HP={'R':(200,40,40),'r':(150,24,24),'S':SK,'W':(255,255,255),'D':(48,56,160),'M':(120,60,50)}
def t_head_front(): return _img(_nz(_px(["RRRRRRRR","RRRRRRRR","rrrrrrrr","SSSSSSSS","SWDSSDWS","SSSSSSSS","SSMMMMSS","SSSSSSSS"],HP),11,5))
def t_head_side(): return _img(_nz(_px(["RRRRRRRR","RRRRRRRR","rrrrrrrr"]+["SSSSSSSS"]*5,HP),12,5))
def t_head_top(): return _img(_nz(_px(["RRRRRRRR"]*8,HP),13,8))
def t_head_bottom(): return _img(_nz(_px(["SSSSSSSS"]*8,HP),14,6))
def t_body(): return _img(_noise((240,240,242),5,8,12,seed=15))
def t_arm(): return _img(np.vstack([_noise((240,240,242),5,4,4,seed=16),_noise(SK,8,4,8,seed=17)]))
def t_leg(): return _img(np.vstack([_noise((50,70,150),9,4,9,seed=18),_noise((70,70,80),8,4,3,seed=19)]))
BP={'G':(84,176,64),'K':(18,36,18)}
def t_boom_front(): return _img(_nz(_px(["GGGGGGGG","GGGGGGGG","GKKGGKKG","GKKGGKKG","GGGKKGGG","GGKKKKGG","GGKGGKGG","GGGGGGGG"],BP),20,30))
def t_boom_skin(): return _img(_noise((84,176,64),34,8,12,seed=21,dark=.15))
def t_boom_skin8(): return _img(_noise((84,176,64),34,8,8,seed=22,dark=.15))
_TC={}
def tex(name):
    if name not in _TC:
        if name.startswith('conf'): _TC[name]=_img(np.full((2,2,3),PAL[int(name[4:])%7],float))
        else: _TC[name]=globals()['t_'+name]()
    return _TC[name]
def pick(kind,face,fi,seed):
    if kind=='grass': return {'top':'grass_top','bottom':'dirt','side':'grass_side'}[face]
    if kind=='log': return 'log_top' if face!='side' else 'log_side'
    if kind=='head': return {1:'head_front',0:'head_side',2:'head_side',3:'head_side',4:'head_bottom',5:'head_top'}[fi]
    if kind=='boomhead': return 'boom_front' if fi==1 else 'boom_skin8'
    if kind=='conf': return 'conf%d'%seed
    return {'shirt':'body','skin':'arm','pants':'leg','boomer':'boom_skin'}.get(kind,kind)
_SC={}
def shaded(name,sh,f,fog,flash):
    key=(name,round(sh*20),round(f*10),round(flash*4))
    if key not in _SC:
        a=np.asarray(tex(name))[...,:3].astype(float)*sh
        a=a*(1-f)+np.array(fog,float)*f
        if flash: a=a*(1-flash)+255*flash
        _SC[key]=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGB').convert('RGBA')
    return _SC[key]
def clamp(x,a=0,b=1): return min(max(x,a),b)
def tbox(sc,c,size,kind,Rb=None,T=(0,0,0),pivot=None,ang=0,seed=0,n=3,flash=0.0,k=1.0):
    v=CUBE*(np.array(size)*k)+np.array(c); nrm=np.array([f[0] for f in FACES],float)
    if ang:
        pv=np.array(pivot,float); R=Rx(ang); v=(v-pv)@R.T+pv; nrm=nrm@R.T
    if Rb is not None: v=v@Rb.T; nrm=nrm@Rb.T
    v=v+np.array(T)
    for fi,(n0,corn) in enumerate(FACES):
        pts=[v[IDX(*[1 if q>0 else -1 for q in kk])] for kk in corn]
        cen=sum(pts)/4; nn=nrm[fi]
        if nn@(sc.cam.pos-cen)<=0: continue
        pr=[sc.cam.proj(p) for p in pts]
        if min(p[2] for p in pr)<0.6: continue
        face='top' if n0==(0,1,0) else ('bottom' if n0==(0,-1,0) else 'side')
        sh=1.0 if nn[1]>0.5 else (0.5 if nn[1]<-0.5 else 0.62+0.2*abs(nn[2]))
        zc=(cen-sc.cam.pos)@sc.cam.fwd; f=clamp((zc-32)/90,0,0.6)
        sc.items.append((zc,[(p[0],p[1]) for p in pr],shaded(pick(kind,face,fi,seed),sh,f,sc.fog,flash),None))
def _coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-x*u,-y*u]); B.append(u)
        A.append([0,0,0,x,y,1,-x*v,-y*v]); B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float))
def paste_tex(im,quad,tx,ss):
    pts=np.array(quad,float)*ss
    c=pts.mean(0); pts=c+(pts-c)*1.012
    x0,y0=np.floor(pts.min(0)).astype(int); x1,y1=np.ceil(pts.max(0)).astype(int)
    x0=max(x0,0); y0=max(y0,0); x1=min(x1,im.width); y1=min(y1,im.height)
    w,h=x1-x0,y1-y0
    if w<=0 or h<=0: return
    Wt,Ht=tx.size
    try: co=_coeffs(pts-[x0,y0],[(0,Ht),(Wt,Ht),(Wt,0),(0,0)])
    except np.linalg.LinAlgError: return
    out=tx.transform((w,h),Image.PERSPECTIVE,tuple(co),Image.NEAREST)
    im.paste(out,(x0,y0),out)
class Scene3(eng3d2.Scene2):
    def render(self,bg,ss=eng3d2.SS):
        w,h=int(W*ss),int(H*ss); im=bg.resize((w,h)).convert('RGB'); d=ImageDraw.Draw(im,'RGBA')
        for pts,col in self.under: d.polygon([(x*ss,y*ss) for x,y in pts],fill=col)
        for z,pts,col,ol in sorted(self.items,key=lambda t:-t[0]):
            if isinstance(col,Image.Image): paste_tex(im,pts,col,ss)
            else:
                p=[(x*ss,y*ss) for x,y in pts]; d.polygon(p,fill=col)
        return im.resize((W,H),Image.LANCZOS)
