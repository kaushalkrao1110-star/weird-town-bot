import numpy as np, math
from PIL import Image, ImageDraw
from eng3d import Cam, Rx, Ry, Rz, CUBE, IDX, FACES, L, W, H, F
import eng3d
SS=1.5
FOG=(235,185,150)
def align(d):
    d=np.asarray(d,float); d=d/np.linalg.norm(d); y=np.array([0,1.0,0]); c=np.cross(y,d); s=np.linalg.norm(c); dt=y@d
    if s<1e-8: return np.eye(3) if dt>0 else Rz(math.pi)
    k=c/s; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); a=math.atan2(s,dt)
    return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
_UNIT={}
def unit(seg):
    if seg in _UNIT: return _UNIT[seg]
    nu,nv=seg; us=np.linspace(0,2*np.pi,nu,endpoint=False); vs=np.linspace(0,np.pi,nv+1)
    P=np.array([[math.sin(v)*math.cos(u),math.cos(v),math.sin(v)*math.sin(u)] for v in vs for u in us])
    fi=[]
    for j in range(nv):
        for i in range(nu):
            a=j*nu+i; b=j*nu+(i+1)%nu; c=(j+1)*nu+(i+1)%nu; d=(j+1)*nu+i; fi.append([a,b,c,d])
    _UNIT[seg]=(P,np.array(fi)); return _UNIT[seg]
class Scene2(eng3d.Scene):
    def __init__(s,cam,fog=FOG): super().__init__(cam); s.fog=fog; s.n=0
    def box(s,c,size,color,Rb=None,T=(0,0,0),pivot=None,ang=0,ol=(25,20,35),angz=0,lvl=0):
        k=len(s.items); super().box(c,size,color,Rb,T,pivot,ang,ol,angz)
        if lvl:
            for i in range(k,len(s.items)):
                it=s.items[i]; s.items[i]=(1e6+lvl*1e4+it[0]*0.001,it[1],it[2],it[3])
    def ell(s,c,r,color,R=None,seg=(12,8),rim=0.16,tint=None):
        P,fi=unit(seg); r=np.asarray(r,float); R=np.eye(3) if R is None else R
        loc=P*r; nl=P/r; nl/=np.linalg.norm(nl,axis=1,keepdims=True)
        v=loc@R.T+np.asarray(c,float); n=nl@R.T
        cam=s.cam; d=v-cam.pos; z=d@cam.fwd; X=W/2+F*(d@cam.right)/np.maximum(z,0.01); Y=H/2-F*(d@cam.up)/np.maximum(z,0.01)
        vd=-d/np.linalg.norm(d,axis=1,keepdims=True)
        diff=np.maximum(0,n@L); rimv=(1-np.clip((n*vd).sum(1),0,1))**2.2
        sh=0.40+0.62*diff+rim*rimv
        a,b,c_,d_=fi[:,0],fi[:,1],fi[:,2],fi[:,3]
        fn=np.cross(v[c_]-v[a],v[d_]-v[b]); fc=(v[a]+v[b]+v[c_]+v[d_])/4
        vis=((fn*(cam.pos-fc)).sum(1)>0)&(np.minimum.reduce([z[a],z[b],z[c_],z[d_]])>0.6)
        fsh=(sh[a]+sh[b]+sh[c_]+sh[d_])/4; zz=(z[a]+z[b]+z[c_]+z[d_])/4
        base=np.array(color,float)
        if tint is not None: base=base*0.0+np.array(tint)
        for k in np.nonzero(vis)[0]:
            col=tuple(int(min(255,max(0,q))) for q in base*fsh[k])
            s.items.append((zz[k],[(X[i],Y[i]) for i in fi[k]],col,None))
    def render(s,bg,ss=SS):
        w,h=int(W*ss),int(H*ss); im=bg.resize((w,h)).convert('RGB'); d=ImageDraw.Draw(im,'RGBA')
        for pts,col in s.under: d.polygon([(x*ss,y*ss) for x,y in pts],fill=col)
        fg=np.array(s.fog,float)
        for z,pts,col,ol in sorted(s.items,key=lambda t:-t[0]):
            f=min(max((z-26)/80,0),0.55) if z<9e5 else 0
            if f>0 and len(col)==3: col=tuple(int(col[i]*(1-f)+fg[i]*f) for i in range(3))
            p=[(x*ss,y*ss) for x,y in pts]
            d.polygon(p,fill=col)
            if ol: d.line(p+[p[0]],fill=ol,width=max(1,int(2*ss)))
        return im.resize((W,H),Image.LANCZOS)
def person(sc,pos,yaw=0,roll=0,s=0.9,ph=0,walk=0,arms=0.0,spread=0.0,hands=None,emo=0.0,open_=0.0,blink=0.0,look=(0,0),
           shirt=(245,245,245),pants=(50,70,140),skin=(232,178,130),hair=(40,30,25),cap=None,tophat=None,stache=False,
           squash=1.0,tilt=0.0,tuck=0.0,bow=None,hairstyle=1,shoe=(40,40,50)):
    Rb=Rz(roll)@Ry(yaw); T=np.array(pos,float); q=math.sqrt(squash)
    def Wp(p): return Rb@(np.array([p[0]/q,p[1]*squash,p[2]/q])*s)+T
    def Rr(r): return np.array([r[0]/q,r[1]*squash,r[2]/q])*s
    d=np.linalg.norm(T-sc.cam.pos); seg=(22,15) if d<11 else ((16,11) if d<22 else ((11,8) if d<40 else (8,6))); sg=(12,8) if d<11 else ((10,7) if d<22 else (8,6))
    def E(c,r,col,R=None,sgm=None,rim=.16): sc.ell(Wp(c),Rr(r),col,Rb@(np.eye(3) if R is None else R),sgm or seg,rim)
    br=1+0.015*math.sin(ph*0.0+pos[0]*3+pos[2]*2)
    # legs
    for sx,pp in ((-1,ph),(1,ph+math.pi)):
        hip=np.array([sx*.28,1.5,0]); fz=math.sin(pp)*.55*walk; lift=max(0,math.cos(pp))*.38*walk
        foot=np.array([sx*.28,.2+lift+tuck*.7,fz+tuck*.35+.05]); dv=foot-hip; ln=np.linalg.norm(dv)
        E((hip+foot)/2,(.23,ln/2+.15,.23),pants,align(dv),sg)
        E(foot+np.array([0,0,.14]),(.27,.17,.43),shoe,None,sg)
    E((0,1.62,0),(.56,.42,.4),pants,None,sg)
    E((0,2.32,0),(.64*br,.8,.43*br),shirt,None,seg)
    if bow: E((0,3.0,.38),(.24,.11,.1),bow,None,sg)
    # arms
    for sx,pp in ((-1,ph+math.pi),(1,ph)):
        sh_=np.array([sx*.8,2.85,0])
        if hands is not None: hand=np.array(hands[0 if sx<0 else 1],float)
        else: hand=np.array([sx*(1.0+.15*arms+spread),1.75+arms*2.1,math.sin(pp)*.5*walk*(1 if arms<.5 else 0)+.05])
        dv=hand-sh_; ln=np.linalg.norm(dv)
        E(sh_+dv*.5,(.18,ln/2+.12,.18),skin,align(dv),sg)
        E(sh_+dv*.25,(.23,ln*.25+.05,.23),shirt,align(dv),sg)
        E(hand,(.21,.21,.21),skin,None,sg)
    # head
    hc=np.array([0,3.38,0]); Rh=Rz(tilt)
    def Hp(p): return hc+Rh@np.array(p)
    def HE(p,r,col,R=None,sgm=None,rim=.16): E(Hp(p),r,col,Rh@(np.eye(3) if R is None else R),sgm,rim)
    HE((0,0,0),(.62,.68,.6),skin,None,seg)
    if cap:
        HE((0,.3,-.04),(.66,.46,.64),cap,None,seg); HE((0,.17,.52),(.5,.07,.5),cap,None,sg)
    elif tophat:
        HE((0,.35,-.02),(.48,.55,.48),tophat,None,sg); HE((0,.12,-.02),(.82,.07,.82),tophat,None,sg)
    elif hairstyle:
        HE((0,.28,-.1),(.65,.5,.62),hair,None,sg)
    ex=.23; ey=.1
    bl=max(0,1-blink*.9)
    for sx in (-1,1):
        HE((sx*ex,ey,.5),(.16,.18*bl+.02,.1),(250,250,250),None,sg,.05)
        HE((sx*ex+look[0]*.05,ey+look[1]*.05,.57),(.075,.09*bl+.01,.05),(25,20,25),None,sg,.0)
        HE((sx*ex,ey+.27+emo*.05*0,.52),(.19,.04,.05),hair if not cap else hair,Rz(sx*emo*.45),sg,.0)
    HE((0,-.06,.6),(.085,.08,.08),tuple(int(c*.92) for c in skin),None,sg,.1)
    mo=open_
    HE((0,-.3,.5),(.17+mo*.04,.03+mo*.13,.06),(70,20,30) if mo>.05 else (150,60,60),None,sg,.0)
    if stache: HE((0,-.17,.57),(.3,.06,.07),hair,None,sg,.0)
def duck2(sc,pos,t,quack=0):
    x,y,z=pos; bob=.1*math.sin(t*5); Y=(255,214,40); O=(255,125,25)
    E=lambda c,r,col,sg=(18,12),R=None: sc.ell(c,r,col,R,sg)
    E((x,y+2.3+bob,z),(3.3,2.3,2.7),Y,(26,18)); E((x,y+1.9+bob,z-1.6),(2.3,1.4,1.2),(255,235,150))
    E((x-3.3,y+2.4+bob,z),(.55,1.5,1.5),(240,195,30)); E((x+3.3,y+2.4+bob,z),(.55,1.5,1.5),(240,195,30))
    hy=y+5.2+bob; E((x,hy,z-.5),(1.9,1.8,1.8),Y,(26,18))
    E((x,hy-.25+quack*.15,z-2.3),(1.15,.35,1.0),O); E((x,hy-.75-quack*.4,z-2.2),(1.0,.25,.8),(235,95,15))
    bl=.08 if (t%2.4)<.12 else .45
    for sx in (-1,1):
        E((x+sx*.85,hy+.55,z-1.95),(.38,bl,.25),(250,250,250),(10,7)); E((x+sx*.85,hy+.55,z-2.15),(.18,bl*.6,.12),(20,20,20),(8,6))
    E((x-1.2,y+.25,z-.8),(.9,.25,1.2),O); E((x+1.2,y+.25,z-.8),(.9,.25,1.2),O)
