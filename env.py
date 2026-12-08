import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter
from eng3d2 import *
from eng3d import cproj
import eng3d2
S=eng3d2.Scene2
_oi=S.__init__
def _init(s,cam,fog=eng3d2.FOG): _oi(s,cam,fog); s.glows=[]
S.__init__=_init
def _poly(s,pts,color,n,ol=None,two=False):
    pts=[np.array(p,float) for p in pts]; cen=sum(pts)/len(pts); n=np.array(n,float)
    if not two and n@(s.cam.pos-cen)<=0: return
    c2=cproj(s.cam,pts)
    if c2 is None: return
    sh=.42+.58*max(0,abs(n@L) if two else n@L); col=tuple(int(min(255,c*sh)) for c in color)
    s.items.append((sum((p-s.cam.pos)@s.cam.fwd for p in pts)/len(pts),c2,col,ol))
S.poly=_poly
def _flat(s,pts,color,lvl=2.5,sh=0.86):
    c2=cproj(s.cam,pts)
    if c2 is None: return
    col=tuple(int(min(255,c*sh)) for c in color) if len(color)==3 else color
    s.items.append((1e6+lvl*1e4,c2,col,None))
S.flat=_flat
def hull(P):
    P=sorted(set(P))
    def cr(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lo=[]; 
    for p in P:
        while len(lo)>=2 and cr(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(P):
        while len(up)>=2 and cr(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]
SO=(.84,.94)
def shadow_box(sc,x,z,w,d,h,alpha=85,gy=1.02):
    pts=[]
    for dx in (-w/2,w/2):
        for dz in (-d/2,d/2): pts+= [(x+dx,z+dz),(x+dx+SO[0]*h,z+dz+SO[1]*h)]
    sc.flat([(px,gy,pz) for px,pz in hull(pts)],(0,0,0,alpha),lvl=.4,sh=1)
def blob(sc,x,y,z,r,alpha=95):
    pts=[(x+SO[0]*1.4+r*1.5*math.cos(a),y+.0,z+SO[1]*1.4+r*math.sin(a)) for a in np.linspace(0,6.283,14,endpoint=False)]
    sc.flat([(p[0],1.02,p[2]) for p in pts],(0,0,0,alpha),lvl=.4,sh=1)
def prism(sc,cx,y0,cz,w,h,d,color):
    a,b=w/2,d/2
    L_=[(cx-a,y0,cz-b),(cx-a,y0,cz+b),(cx,y0+h,cz+b),(cx,y0+h,cz-b)]; R_=[(cx+a,y0,cz+b),(cx+a,y0,cz-b),(cx,y0+h,cz-b),(cx,y0+h,cz+b)]
    nl=(-h,a,0); nr=(h,a,0)
    sc.poly(L_,color,nl,(40,25,25)); sc.poly(R_,color,nr,(40,25,25))
    sc.poly([(cx-a,y0,cz-b),(cx+a,y0,cz-b),(cx,y0+h,cz-b)],tuple(int(c*.9) for c in color),(0,0,-1),(40,25,25))
    sc.poly([(cx+a,y0,cz+b),(cx-a,y0,cz+b),(cx,y0+h,cz+b)],tuple(int(c*.9) for c in color),(0,0,1),(40,25,25))
def pyramid(sc,cx,y0,cz,w,h,color):
    a=w/2; A=(cx,y0+h,cz); c=[(cx-a,y0,cz-a),(cx+a,y0,cz-a),(cx+a,y0,cz+a),(cx-a,y0,cz+a)]
    for i in range(4):
        p,q=c[i],c[(i+1)%4]; mid=((p[0]+q[0])/2-cx,0,(p[2]+q[2])/2-cz); sc.poly([p,q,A],color,(mid[0],a/h*a,mid[2]),(40,25,25))
# ---- sky
PW,PH=4*W,4*H
def make_pano():
    y=np.arange(PH)[:,None]; hh=PH/2-y
    stops=[(0,(255,210,150)),(260,(250,172,122)),(720,(150,152,206)),(1500,(58,92,168)),(3000,(30,55,130))]
    col=np.zeros((PH,1,3))
    for k in range(3):
        col[...,k]=np.interp(hh[:,0],[s_[0] for s_ in stops],[s_[1][k] for s_ in stops])[:,None]
    col[hh[:,0]<0]=(200,158,140)
    img=(col*np.ones((PH,PW,3))).astype(np.uint8); im=Image.fromarray(img).convert('RGBA')
    sx,sy=PW/2+0.32*F,PH/2-90
    gl=Image.new('RGBA',(PW,PH),(0,0,0,0)); gd=ImageDraw.Draw(gl)
    for r,a in [(720,22),(520,34),(340,55),(200,90),(110,160),(60,255)]:
        gd.ellipse([sx-r,sy-r,sx+r,sy+r],fill=(255,236,190,a))
    gl=gl.filter(ImageFilter.GaussianBlur(40)); im.alpha_composite(gl)
    rnd=random.Random(11); cl=Image.new('RGBA',(PW,PH),(0,0,0,0)); cd=ImageDraw.Draw(cl)
    for _ in range(26):
        x=rnd.randint(0,PW); y=PH/2-rnd.randint(260,1500); sz=rnd.uniform(.6,1.4)
        for j in range(7):
            ex=x+rnd.randint(-300,300)*sz; ey=y+rnd.randint(-30,30)*sz; ew=rnd.randint(160,380)*sz; eh=rnd.randint(36,80)*sz
            cd.ellipse([ex-ew,ey+eh*.35,ex+ew,ey+eh*1.3],fill=(255,150,110,120))
            cd.ellipse([ex-ew,ey-eh,ex+ew,ey+eh],fill=(255,228,214,175))
    cl=cl.filter(ImageFilter.GaussianBlur(16)); im.alpha_composite(cl)
    hd=ImageDraw.Draw(im,'RGBA')
    for k,(colr,amp) in enumerate([((150,126,162,255),140),((118,108,150,255),95),((92,92,132,255),60)]):
        pts=[(0,PH)]; ph_=rnd.random()*6
        for x in range(0,PW+40,40): pts.append((x,PH/2+14-amp*(.55+.45*math.sin(x/(380+k*90)+ph_)*math.sin(x/(170+k*40)+ph_*2)+.15*math.sin(x/60))))
        pts.append((PW,PH)); hd.polygon(pts,fill=colr)
    return im
_PANO=None
def sky_for(kind,cam):
    global _PANO
    if kind=='town':
        if _PANO is None: _PANO=make_pano()
        fwd=cam.fwd; az=math.atan2(fwd[0],fwd[2]); pitch=math.atan2(fwd[1],math.hypot(fwd[0],fwd[2]))
        yh=H/2+F*math.tan(pitch); left=PW/2+az*F-W/2; top=PH/2-yh
        left=min(max(left,0),PW-W); top=min(max(top,0),PH-H)
        return _PANO.crop((int(left),int(top),int(left)+W,int(top)+H))
    yy=np.linspace(0,1,H)[:,None,None]
    c0,c1={'lava':((18,8,30),(150,50,20)),'room':((38,28,52),(70,50,75)),'hall':((28,22,44),(60,44,66))}[kind]
    return Image.fromarray(((np.array(c0)*(1-yy)+np.array(c1)*yy)*np.ones((H,W,3))).astype(np.uint8)).convert('RGBA')
# ---- post
yv,xv=np.mgrid[0:H,0:W]; VIG=(1-0.30*(((xv-W/2)/(W/2))**2+((yv-H/2)/(H/2))**2*.6))[...,None].astype(np.float32)
_SPR=None
def sprite():
    global _SPR
    if _SPR is None:
        n=128; yy,xx=np.mgrid[0:n,0:n]; r=np.sqrt((xx-n/2)**2+(yy-n/2)**2)/(n/2); a=np.clip(1-r,0,1)**2.2
        arr=np.zeros((n,n,4),np.uint8); arr[...,:3]=255; arr[...,3]=(a*255).astype(np.uint8); _SPR=Image.fromarray(arr,'RGBA')
    return _SPR
def glows(im,sc):
    for p,size,col in sc.glows:
        x,y,z=sc.cam.proj(p)
        if z<1: continue
        sz=int(min(900,size*F/z)); 
        if sz<6: continue
        sp=sprite().resize((sz,sz)); tint=Image.new('RGBA',(sz,sz),col+(255,)); a=sp.split()[3].point(lambda v:int(v*.42))
        im.paste(tint,(int(x-sz/2),int(y-sz/2)),a)
NIGHT=False
def post(im,kind):
    a=np.asarray(im.convert('RGB'),np.float32)/255
    sm=im.convert('RGB').resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5)); b=np.asarray(sm,np.float32)/255
    b=np.clip(b-0.6,0,1)*1.5; big=np.asarray(Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR),np.float32)/255
    a=a+big*0.45
    a=(a-0.5)*1.07+0.5
    if kind=='town' and NIGHT: a=a*np.array([.55,.62,.98],np.float32)
    elif kind=='town': a=a*np.array([1.04,1.0,.95],np.float32)
    elif kind=='lava': a=a*np.array([1.06,.97,.92],np.float32)
    a=a*VIG
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).convert('RGBA')
# ---- town
HC=[(235,225,200),(214,172,140),(190,206,226),(228,192,190)]; RC=[(172,62,56),(92,76,70),(62,92,122),(132,78,52)]
def near(sc,x,z,back=8,far=100):
    d=np.array([x,sc.cam.pos[1],z])-sc.cam.pos; return (d@sc.cam.fwd>-back) and np.linalg.norm(d)<far
def car(sc,x,z,col):
    sc.box((x,1.75,z),(2.1,.9,4.4),col); sc.box((x,2.6,z-.2),(1.8,.8,2.3),(120,150,185)); sc.box((x,2.6,z-.2),(1.84,.1,2.34),col)
    for sx in (-1,1):
        for dz in (-1.4,1.4): sc.ell((x+sx*1.05,1.6,z+dz),(.2,.5,.5),(25,25,30),R=Rz(math.pi/2),seg=(10,6))
    sc.glows.append(((x,1.7,z+2.3),1.5,(255,240,200)))
def house(sc,x,z,sx,i):
    if not near(sc,x,z): return
    hc,rc=HC[i%4],RC[i%4]; fx=x-sx*3.02
    sc.box((x,3.3,z),(6,4.4,6),hc); sc.box((x,1.35,z),(6.25,.5,6.25),(125,120,118)); prism(sc,x,5.5,z,7.6,2.4,6.8,rc)
    sc.box((x+sx*1.4,7.1,z-1.8),(.9,2.4,.9),(150,70,60))
    sc.box((fx-sx*.02,2.3,z+1.2),(.25,2.5,1.5),(235,235,230)); sc.box((fx-sx*.1,2.25,z+1.2),(.2,2.3,1.2),(110,62,40)); sc.ell((fx-sx*.25,2.2,z+1.65),(.09,.09,.09),(230,200,80),seg=(8,6))
    sc.box((fx-sx*.9,1.35,z+1.2),(1.5,.3,1.9),(150,145,140))
    for zz,lit in ((z-1.7,i%2==1),(z-1.7+0,False)):
        pass
    for zz,lit in ((z-1.8,i%2==1),):
        sc.box((fx,3.4,zz),(.22,1.5,1.3),(240,240,235)); sc.box((fx-sx*.08,3.4,zz),(.2,1.25,1.05),(255,214,130) if lit else (120,170,212))
        if lit: sc.glows.append(((fx-sx*.5,3.4,zz),3.2,(255,200,110)))
    sc.box((fx,3.4,z+1.2+2.6),(.22,1.5,1.3),(240,240,235)) if False else None
    for dz in (-1.8,0,1.8): sc.ell((x-sx*5.1,1.55,z+dz),(1.0,.75,1.0),(58+(i*13)%30,128+(dz*10)%30,62),seg=(9,6))
    shadow_box(sc,x,z,6.4,6.4,6.5)
def tree(sc,x,z,i):
    if not near(sc,x,z): return
    sc.ell((x,2.8,z),(.38,1.7,.38),(96,64,42),seg=(8,6))
    for j,(dx,dy,dz,r) in enumerate([(0,5.2,0,2.0),(1.2,4.5,.6,1.5),(-1.1,4.6,-.5,1.6),(.2,6.3,.3,1.4)]):
        sc.ell((x+dx,dy,z+dz),(r,r*.85,r),(52+(i*17+j*9)%30,118+(i*11+j*7)%34,56),seg=(11,8),rim=.1)
    blob(sc,x+.5,1.02,z+.5,2.2,70)
def lamp(sc,x,z):
    if not near(sc,x,z): return
    sc.box((x,3.6,z),(.25,5,.25),(55,55,64)); sc.box((x-.55*(1 if x>0 else -1),6.15,z),(1.1,.18,.18),(55,55,64)); sc.ell((x-1.0*(1 if x>0 else -1),5.95,z),(.38,.3,.38),(255,242,176),seg=(9,6),rim=0)
    sc.glows.append(((x-1.0*(1 if x>0 else -1),5.95,z),7,(255,214,140)))
def bunting(sc,z,t):
    pts=[]
    for k in range(13):
        u=k/12; x=-4.9+9.8*u; y=6.2-1.0*math.sin(math.pi*u)*-1*-1; y=6.2-.8*math.sin(math.pi*u)
        pts.append((x,y,z))
    for k in range(12):
        (x0,y0,_),(x1,y1,_)=pts[k],pts[k+1]; xm,ym=(x0+x1)/2,(y0+y1)/2-.1+.05*math.sin(t*3+k)
        sc.poly([(xm-.4,ym,z),(xm+.4,ym,z),(xm,ym-.9,z)],PAL[k%len(PAL)],(0,0,-1),(30,20,20),two=True)
PAL=[(220,60,70),(60,190,120),(240,150,40),(150,90,220),(60,170,220),(230,100,170),(200,200,70),(120,120,130),(90,200,200)]
def town(sc,t):
    rnd=random.Random(5)
    sc.box((0,.5,40),(110,1,140),(96,162,70),lvl=3)
    for _ in range(34):
        x=rnd.choice([-1,1])*rnd.uniform(9,40); z=rnd.uniform(-5,100); w=rnd.uniform(3,9); c=(78+rnd.randint(0,36),132+rnd.randint(0,30),58+rnd.randint(0,16))
        sc.flat([(x-w,1.01,z-w),(x+w,1.01,z-w),(x+w,1.01,z+w),(x-w,1.01,z+w)],c,2.8)
    sc.box((0,.55,40),(9,1.1,140),(98,94,94),lvl=2)
    for sx in (-1,1):
        sc.box((sx*5.9,.6,40),(2.6,1.2,140),(176,170,162),lvl=2.2); sc.box((sx*4.65,.62,40),(.3,1.24,140),(190,185,176),lvl=2.1)
    for _ in range(26):
        x=rnd.uniform(-4,4); z=rnd.uniform(-5,100); w=rnd.uniform(.8,2.6); v=rnd.randint(-9,9)
        sc.flat([(x-w,1.11,z-w*1.5),(x+w,1.11,z-w*1.5),(x+w,1.11,z+w*1.5),(x-w,1.11,z+w*1.5)],(98+v,94+v,94+v),1.8)
    for k in range(18): sc.flat([(-.18,1.115,k*7),(.18,1.115,k*7),(.18,1.115,k*7+3),(-.18,1.115,k*7+3)],(236,226,170),1)
    for sx in (-1,1): sc.flat([(sx*3.8-.08,1.115,-5),(sx*3.8+.08,1.115,-5),(sx*3.8+.08,1.115,110),(sx*3.8-.08,1.115,110)],(235,235,230),1)
    for k in range(8): x=-3.5+k*1.0; sc.flat([(x,1.115,3),(x+.55,1.115,3),(x+.55,1.115,6),(x,1.115,6)],(238,238,234),.9)
    i=0
    for z in (8,18,28,38,48):
        for sx in (-1,1): house(sc,sx*11.5,z,sx,i); i+=1
    for k,z in enumerate((13,23,33,43)):
        for sx in (-1,1): tree(sc,sx*7.9,z,k*2+(sx>0))
    for z in (5,15,25,35): 
        for sx in (-1,1): lamp(sc,sx*4.9,z)
    car(sc,-3.0,21,(190,50,50)); car(sc,3.1,31,(70,110,180)); sc.ell((5.4,1.9,9.5),(.3,.55,.3),(200,40,40),seg=(8,6))
    for z in (22,32): bunting(sc,z,t)
    # tower
    sc.box((0,4,46),(8.4,6,8.4),(168,152,138)); sc.box((0,12,46),(6.6,10,6.6),(190,175,160)); sc.box((0,17.5,46),(7.4,1.4,7.4),(150,70,62)); sc.box((0,19,46),(6.2,2,6.2),(190,175,160))
    pyramid(sc,0,20,46,7.4,5.5,(120,62,60))
    sc.ell((0,12.5,42.62),(2.45,.13,2.45),(120,100,80),R=Rx(math.pi/2),seg=(20,3)); sc.ell((0,12.5,42.55),(2.2,.16,2.2),(246,242,228),R=Rx(math.pi/2),seg=(20,3))
    for a in range(12):
        ang=a*math.pi/6; sc.box((math.sin(ang)*1.8,12.5+math.cos(ang)*1.8,42.45),(.12 if a%3 else .2,.3,.1),(30,25,30),pivot=(math.sin(ang)*1.8,12.5+math.cos(ang)*1.8,42.45),angz=-ang)
    sc.box((0,8.8,42.7),(1.4,2.4,.3),(90,60,45))
    for k,(x,h) in enumerate([(-30,18),(-22,26),(24,22),(33,30),(-40,34),(42,20)]): sc.box((x,h/2+1,78+k*3),(8,h,8),(150,130,150))
def clock_hands(sc,minute=0.0,hour=3):
    am=-2*math.pi*minute/60; ah=-2*math.pi*(hour%12)/12
    sc.box((0,13.45,42.45),(.28,1.9,.1),(20,20,30),pivot=(0,12.5,42.45),angz=am); sc.box((0,13.1,42.4),(.38,1.3,.1),(20,20,30),pivot=(0,12.5,42.4),angz=ah)
# ---- lava cave
def lava_quads(sc,t):
    sc.quad([(-70,0,-40),(70,0,-40),(70,0,70),(-70,0,70)],(255,96,18,255))
    for i in range(16):
        z0=-40+((i*7.2+t*3)%110); c=(255,205,70,200) if i%2 else (255,150,32,220)
        sc.quad([(-70,0.02,z0),(70,0.02,z0),(70,0.02,z0+1.4),(-70,0.02,z0+1.4)],c)
def hopWorld(sc,t):
    lava_quads(sc,t); rnd=random.Random(8)
    for k,x in enumerate((-3,3,9)):
        sc.box((x,.5,0),(4.4,1,4.4),(152,146,162)); sc.box((x,.12,0),(3.6,.5,3.6),(110,60,50)); sc.flat([(x-2,1.01,-2),(x+2,1.01,-2),(x+2,1.01,2),(x-2,1.01,2)],(165,160,176),.5) if False else None
        sc.glows.append(((x,0.3,0),9,(255,120,40)))
    for k in range(9):
        x=-26+k*7+rnd.uniform(-2,2); h=rnd.uniform(6,16); sc.ell((x,h/2,rnd.uniform(12,24)),(rnd.uniform(2,4),h/2,rnd.uniform(2,4)),(62,44,62),seg=(10,8))
    sc.box((-22,10,0),(4,24,50),(54,38,56)); sc.box((26,10,0),(4,24,50),(54,38,56)); sc.box((2,10,30),(70,24,4),(50,36,54))
    for k in range(44):
        r=random.Random(k); x=r.uniform(-14,18); z=r.uniform(-6,14); y=(r.uniform(0,9)+t*r.uniform(1.2,3))%9+.5
        sc.box((x+.4*math.sin(t*2+k),y,z),(.2,.2,.2),(255,190+k%50,60),ol=None)
    for k in range(10):
        r=random.Random(100+k); x=r.uniform(-12,16); z=r.uniform(-4,12); s_=.35+.3*abs(math.sin(t*3+k)); sc.ell((x,.2,z),(s_,s_,s_),(255,170,50),seg=(8,6),rim=0)
# ---- room + hall
def room(sc):
    sc.box((0,.5,0),(34,1,14),(122,86,60),lvl=3); sc.box((0,11.5,0),(34,1,14),(228,216,200),lvl=3); sc.box((0,6,7.5),(34,12,1),(150,108,128),lvl=3.5)
    sc.box((-17.5,6,0),(1,12,14),(140,100,120),lvl=3.4); sc.box((17.5,6,0),(1,12,14),(140,100,120),lvl=3.4)
    for k in range(16):
        x=-16+k*2; c=(112,78,54) if k%2 else (130,94,66); sc.flat([(x,1.01,-7),(x+2,1.01,-7),(x+2,1.01,7),(x,1.01,7)],c,2.6)
        wc=(158,114,136) if k%2 else (146,104,126); sc.flat([(x,1.0,6.99),(x+2,1.0,6.99),(x+2,11,6.99),(x,11,6.99)],wc,2.7,sh=.9)
    sc.flat([(-5,1.02,-4),(5,1.02,-4),(5,1.02,4),(-5,1.02,4)],(168,60,70),2.4); sc.flat([(-4.4,1.03,-3.4),(4.4,1.03,-3.4),(4.4,1.03,3.4),(-4.4,1.03,3.4)],(190,84,94),2.35)
    sc.box((0,7,6.8),(4.4,4.4,.3),(240,235,225)); sc.flat([(-1.9,5,6.6),(1.9,5,6.6),(1.9,9,6.6),(-1.9,9,6.6)],(255,232,170),1.5,sh=1); sc.glows.append(((0,7,6),9,(255,214,140)))
    for x in (-10,9): sc.box((x,7.5,6.8),(2.6,1.9,.2),(90,60,40)); sc.flat([(x-1.1,6.65,6.6),(x+1.1,6.65,6.6),(x+1.1,8.35,6.6),(x-1.1,8.35,6.6)],(110,150,190),1.5,sh=1)
    sc.box((-13.5,4.2,5.6),(4.4,6.4,1.4),(110,74,50))
    for r_ in range(3):
        for k in range(6): sc.box((-15.3+k*.7,2.6+r_*1.9,5.0),(.45,1.4,.6),PAL[(k+r_*2)%len(PAL)])
    sc.box((-8,2.2,2),(4,2.4,3),(150,95,55)); sc.box((9,2,1),(3,2,3),(200,70,90)); sc.box((-9,9.8,2),(3,2.4,3),(90,170,210)); sc.box((8,9.8,1),(4,2,3),(160,120,200))
    sc.ell((0,9.6,0),(1.0,.7,1.0),(255,236,176),seg=(10,7),rim=0); sc.box((0,10.5,0),(.1,1.2,.1),(40,40,40)); sc.glows.append(((0,9.5,0),3,(255,214,140)))
    shadow_box(sc,-8,2,4,3,2.4,60); shadow_box(sc,9,1,3,3,2,60)
def duckW(sc,t,quack=0):
    sc.box((8,.5,0),(48,1,14),(104,92,116),lvl=3); sc.box((8,10,7.5),(48,20,1),(96,62,66),lvl=3.5)
    rnd=random.Random(2)
    for r_ in range(9):
        for c in range(18):
            x=-14+c*2.8+(1.4 if r_%2 else 0); y=1.6+r_*2.1; v=rnd.randint(-14,14)
            sc.flat([(x,y,7.0),(x+2.6,y,7.0),(x+2.6,y+1.9,7.0),(x,y+1.9,7.0)],(126+v,82+v,84+v),2.6,sh=.95)
    for r_ in range(4):
        for c in range(16):
            x=-14+c*3; z=-6+r_*3; col=(112,100,128) if (r_+c)%2 else (92,82,108); sc.flat([(x,1.01,z),(x+3,1.01,z),(x+3,1.01,z+3),(x,1.01,z+3)],col,2.5)
    sc.flat([(10.5,1.03,-6),(15.5,1.03,-6),(15.5,1.03,6),(10.5,1.03,6)],(150,40,52),2.3)
    sc.box((13,6,6.6),(6.4,10.6,.7),(80,52,38)); sc.box((13,6,6.4),(5.4,9.6,.5),(112,64,34))
    for k in range(3): sc.flat([(10.9+k*1.8,1.2,6.1),(11.05+k*1.8,1.2,6.1),(11.05+k*1.8,10.6,6.1),(10.9+k*1.8,10.6,6.1)],(70,40,24),1.2,sh=1)
    sc.ell((15,5.2,6.0),(.22,.22,.22),(235,200,80),seg=(8,6))
    for x in (-2,5,19,25):
        sc.box((x,6,6.8),(.3,1.4,.3),(60,50,50)); sc.ell((x,7.0,6.6),(.34,.5,.34),(255,176,60),seg=(8,6),rim=0); sc.glows.append(((x,7.0,6.4),9,(255,170,80)))
    for x,z in ((-4,3),(24,-3)): sc.ell((x,2.3,z),(1.0,1.2,1.0),(140,92,50),seg=(11,8)); sc.box((x,1.9,z),(2.04,.15,2.04),(70,60,60))
    sc.box((-3,2.1,-2),(2,2,2),(150,100,60))
    duck2(sc,(12,1,1),t,quack); shadow_box(sc,12,1,6.4,5.2,3,60)
