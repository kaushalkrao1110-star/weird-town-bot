import numpy as np, math, random, subprocess, sys
import soundfile as sf
from PIL import Image, ImageDraw
from kokoro_onnx import Kokoro
from eng3d2 import *
Scene=Scene2
from common import caption, font, FPS
SR=24000
import os
EP=os.environ.get('EP','d101')
import json
EPS=json.load(open('episodes.json'))
E=EPS[EP]; SLOT=E['slots']
import env as _env; _env.NIGHT=E['night']

texts=["In this town, somebody vanishes every single day at three P M.",
"Today is day ninety-nine. And the mayor just read out the list.",
"There is only one name on it. Bob.",
"Bob has sixty seconds to escape. So he runs!",
"First problem. The road is lava!",
"Second problem. Gravity just quit.",
"Third problem. A giant duck wants snacks.",
"Ten seconds left. So Bob hides in a cardboard box.",
"Three. Two. One.",
"At three P M, the whole town vanishes. Everyone, except Bob.",
"Now Bob is the mayor. Day one hundred. And the new list has one name on it. Comment yours."]
DISP=E['disp']
caps_old=["SOMEBODY VANISHES\nEVERY DAY AT 3 PM","DAY 99","THE LIST:\nBOB","60 SECONDS\nTO ESCAPE","PROBLEM 1\nTHE ROAD IS LAVA","PROBLEM 2\nNO GRAVITY","PROBLEM 3\nGIANT DUCK","10 SECONDS LEFT",None,"EVERYONE VANISHED\nEXCEPT BOB","DAY 100\nCOMMENT YOUR NAME"]
if sys.argv[1]=='prep':
    k=Kokoro('kokoro.onnx','voices.bin'); aud=[]
    for tx in E['texts']:
        a_,_=k.create(tx,voice='am_puck',speed=1.08,lang='en-us'); aud.append(a_)
    np.save(f'aud_{EP}.npy',np.array(aud,dtype=object),allow_pickle=True); sys.exit()
aud=list(np.load(f'aud_{EP}.npy',allow_pickle=True))
gap=0.18; starts=[]; t=0.12
for a in aud: starts.append(t); t+=len(a)/SR+gap
ENDS=starts[1:]+[t+0.7]; END=ENDS[-1]
seg=lambda i:(starts[i]-0.08 if i>0 else 0, ENDS[i]-0.08 if i<len(aud)-1 else END)
r3=[i for i,x in enumerate(SLOT) if x==3]; r8=[i for i,x in enumerate(SLOT) if x==8]
HUD0=starts[r3[0]] if r3 else starts[0]; HUD1=ENDS[r8[0]] if r8 else END; VS=SLOT.index(9)
print('END',round(END,2),[round(x,1) for x in starts])
def ease(u): u=min(max(u,0),1); return u*u*(3-2*u)
def lerp(a,b,u): return tuple(a[i]+(b[i]-a[i])*u for i in range(len(a)))
yy=np.linspace(0,1,H)[:,None,None]
def mk(c0,c1): return Image.fromarray(((np.array(c0)*(1-yy)+np.array(c1)*yy)*np.ones((H,W,3))).astype(np.uint8)).convert('RGBA')
SKYD=mk((20,12,45),(110,40,50)); SKYT=mk((70,130,210),(250,190,140)); SKYC=mk((20,12,45),(95,30,40))
PAL=[(220,60,70),(60,190,120),(240,150,40),(150,90,220),(60,170,220),(230,100,170),(200,200,70),(120,120,130),(90,200,200)]
BRICK=(110,70,75)
def lava_quads(sc,t):
    sc.quad([(-60,0,-30),(60,0,-30),(60,0,60),(-60,0,60)],(255,100,20,255))
    for i in range(14):
        z0=-30+((i*6.5+t*3)%90); c=(255,200,60,200) if i%2 else (255,150,30,220)
        sc.quad([(-60,0.02,z0),(60,0.02,z0),(60,0.02,z0+1.2),(-60,0.02,z0+1.2)],c)
def town(sc,t):
    sc.box((0,.5,40),(90,1,120),(70,160,80),lvl=3)
    sc.box((0,.55,40),(9,1.1,120),(95,95,108),lvl=2)
    for i in range(12): sc.box((0,1.12,i*10+2),(.5,.04,3),(235,235,235),lvl=1)
    for z in (8,18,28,38):
        for sx in (-1,1):
            sc.box((sx*11,3,z),(6,4,6),(235,225,200)); sc.box((sx*11,5.6,z),(7,1.4,7),(190,60,60))
            sc.box((sx*11-sx*3.05,2.2,z),(.2,1.6,1.4),(90,60,40))
    for z in (5,15,25,35):
        for sx in (-1,1): sc.box((sx*5.5,3.6,z),(.35,5,.35),(60,60,70)); sc.box((sx*5.5,6.4,z),(1.1,.7,1.1),(255,240,150))
    sc.box((0,9,46),(7,16,7),(190,175,160)); sc.box((0,18.5,46),(8,3,8),(190,60,60))
    sc.box((0,12,42.3),(4.6,4.6,.5),(250,250,250))
def clock_hands(sc,minute=0.0,hour=3):
    am=-2*math.pi*minute/60; ah=-2*math.pi*(hour%12)/12
    sc.box((0,12.9,42.0),(.35,1.9,.25),(20,20,30),pivot=(0,12,42.0),angz=am)
    sc.box((0,12.55,41.9),(.45,1.3,.25),(20,20,30),pivot=(0,12,41.9),angz=ah)
HAIRS=[(40,30,25),(90,60,30),(20,20,25),(150,110,60),(60,40,30)]
SKINS=[(232,178,130),(200,140,100),(250,205,170),(160,110,80),(225,170,125)]
def noob(sc,pos,yaw=0,roll=0,ph=0,arms=0.0,sad=False,blink=False,torc=None,legc=None,skin=None,hat=None,pose=None,**kw):
    hands=[(-1.9,2.6,.15),(1.9,2.6,.15)] if pose=='out' else None
    walk=1.0 if abs(ph)>0.5 else 0.0
    am=min(max(arms/1.7,0),1.0); am=0.15 if (walk and am<.7) else am
    person(sc,pos,yaw=yaw,roll=roll,ph=ph,walk=walk,arms=am,hands=hands,emo=(-1 if sad else 0.0),blink=(1.0 if blink else 0.0),
           shirt=torc or (245,245,245),pants=legc or (50,70,140),skin=skin or (232,178,130),cap=(None if hat else (210,40,40)),tophat=hat,open_=(0.7 if (walk and arms<.7) else 0.0),**kw)
def crowd(sc,t,yaw,vt=None,center=(0,9)):
    pos=[(x,z) for z in (7,11) for x in (-6,-3,0,3,6)][:9]
    for i,(x,z) in enumerate(pos):
        if vt is not None and t>=vt+i*0.1: continue
        person(sc,(x,1.1,z),yaw=yaw+0.25*math.sin(t*1.3+i),s=0.82+0.04*(i%3),shirt=PAL[i%len(PAL)],pants=(60,60,80),skin=SKINS[i%5],hair=HAIRS[i%5],
               cap=(PAL[(i+3)%len(PAL)] if i%4==1 else None),emo=(-1 if i%2==0 else 0),blink=1.0 if ((t*1.1+i*.37)%2.5)<.12 else 0.0,look=(math.sin(t+i),0),tilt=0.08*math.sin(t*2+i))
def confetti(sc,x,z,t0,t):
    dt=t-t0
    if not (0<dt<1.1): return
    r=random.Random(int(x*7+z*3))
    for j in range(16):
        vx=(r.random()-.5)*9; vy=3+r.random()*5; vz=(r.random()-.5)*9
        sc.box((x+vx*dt,2.5+vy*dt-9*dt*dt,z+vz*dt),(.4,.4,.4),PAL[j%len(PAL)])
def mayor(sc,t,yaw=math.pi,show=True):
    sc.box((0,1.8,16),(8,1.6,4.5),(150,100,60))
    if show: person(sc,(0,2.6,16),yaw=yaw,arms=.85+.1*math.sin(t*6),emo=.8,open_=.4+.3*math.sin(t*9),shirt=(130,30,50),pants=(40,40,55),stache=True,hair=(30,25,25),skin=(225,170,125),bow=(220,200,60),tilt=.06*math.sin(t*3),blink=1.0 if (t%2.2)<.12 else 0.0)
    sc.box((2.2,5.4,15.2),(1.2,1.6,.15),(250,245,225))
def hopWorld(sc,t): lava_quads(sc,t); [sc.box((x,.5,0),(4.4,1,4.4),(125,130,150)) for x in (-3,3,9)]
def room(sc):
    sc.box((0,.5,0),(34,1,14),(110,90,130)); sc.box((0,11.5,0),(34,1,14),(110,90,130)); sc.box((0,6,7.5),(34,12,1),BRICK)
    sc.box((-8,2.2,2),(4,2.4,3),(150,95,55)); sc.box((9,2,1),(3,2,3),(200,70,90)); sc.box((-9,9.8,2),(3,2.4,3),(90,170,210)); sc.box((8,9.8,1),(4,2,3),(160,120,200))
def duckW(sc,t,quack=0):
    sc.box((8,.5,0),(44,1,14),(95,85,125)); sc.box((8,10,7.5),(44,20,1),BRICK); sc.box((13,6,6.6),(5.5,10,.6),(110,60,30)); duck2(sc,(12,1,1),t,quack)
from env import *
_oc=crowd; _on=noob
def crowd(sc,t,yaw,vt=None,center=(0,9)):
    _oc(sc,t,yaw,vt,center)
    for i,(x,z) in enumerate([(x,z) for z in (7,11) for x in (-6,-3,0,3,6)][:9]):
        if vt is None or t<vt+i*0.1: blob(sc,x,1.02,z,.8)
def noob(sc,pos,*a,**k):
    _on(sc,pos,*a,**k)
    if abs(pos[1]-1.1)<.2: blob(sc,pos[0],1.02,pos[2],.9)
def hud(im,t):
    s0=HUD0; s1=HUD1
    d=ImageDraw.Draw(im,'RGBA')
    if t<s0: txt="2:59 PM"; col=(255,255,255,255)
    elif t<s1:
        r=max(0,59*(1-(t-s0)/(s1-s0))); txt=f"00:{int(r):02d}"; col=(255,70,70,255) if r<12 else (255,255,255,255)
    else: txt="3:00 PM"; col=(255,230,60,255)
    f=font(46); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=col)
def vanishT(): return starts[VS]+0.9
def build(t):
    i=max(j for j in range(len(aud)) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=min(max((t-a)/(b-a),0),1)
    sh=0 if u<0.5 else 1
    i=SLOT[i]
    if i==0:
        if sh==0:
            uu=u/0.5; cam=Cam((0,11.5,22+12*ease(uu)),(0,12.2,46)); sc=Scene(cam); town(sc,t); clock_hands(sc,0,3); bg=SKYT
        else:
            uu=(u-.5)/.5; cam=Cam((-3+2*uu,2.8,-5),(0,4,20)); sc=Scene(cam); town(sc,t); crowd(sc,t,0); clock_hands(sc); bg=SKYT
    elif i==1:
        uu=(u%0.5)/0.5; sc=Scene(Cam((-4+2*uu,3.5-.3*uu,2.0),(0,3.6,16)) if sh==0 else Cam((1.5-1*uu,6.2,5.0),(0,3.8,16))); town(sc,t); mayor(sc,t); crowd(sc,t,0); bg=SKYT
    elif i==2:
        if sh==0:
            uu=u/.5; sc=Scene(Cam((0,3.6,-6.8+1.6*uu),(0,3.3,0))); town(sc,t); noob(sc,(0,1.1,0),yaw=math.pi,arms=1.5,sad=True,ph=0,blink=(t%1.5)<.1); bg=SKYT
        else:
            sc=Scene(Cam((0,3.2,-3),(0,3.4,12))); town(sc,t); crowd(sc,t,math.pi); noob(sc,(0,1.1,0),yaw=0,arms=1.5,ph=0); bg=SKYT
    elif i==3:
        z=-1+16*u
        if sh==0: sc=Scene(Cam((3.8,2.6,z-1),(0,2.6,z+3)))
        else: sc=Scene(Cam((0,15,z-9),(0,1,z+3)))
        town(sc,t); noob(sc,(0,1.1,z),yaw=0,ph=t*16,arms=1.0,sad=True); bg=SKYT
    elif i==4:
        tb=t-a; D=b-a; hop=(D-0.3)/2
        if tb<0.2: x=-3;y=1;p=0
        elif tb<0.2+hop: v=(tb-.2)/hop; x=-3+6*v; y=1+3.4*math.sin(v*math.pi); p=v*8
        elif tb<0.2+2*hop: v=(tb-.2-hop)/hop; x=3+6*v; y=1+3.4*math.sin(v*math.pi); p=v*8
        else: x=9;y=1;p=0
        cam=Cam((x-4,6.5,-13),(x+1.5,2.3,0)) if sh==0 else Cam((x+1,3.2,-9),(x+2,2.5,3))
        sc=Scene(cam); hopWorld(sc,t); noob(sc,(x,y,0),yaw=math.pi/2,ph=p,arms=1.4,sad=True); bg=SKYC
    elif i==5:
        roll=math.pi*ease((u-0.15)/0.65)
        if sh==0: cam=Cam((0,6,-21),(0,6,0),roll=roll)
        else: cam=Cam((0,9+ (0),-9),(0,10,0),roll=math.pi)
        sc=Scene(cam); room(sc)
        v=ease((u-.15)/.65); pos=(0,1.1+10*v,-1); noob(sc,pos,yaw=math.pi,roll=math.pi*v,ph=v*6,arms=.8); bg=SKYC
    elif i==6:
        q=1 if (int((t-a)*3)%2 and u>0.3) else 0
        if sh==0: cam=Cam((8-3*u,5.5,-19+4*u),(8,5,0))
        else: cam=Cam((12,6.5,-8+2*(u-.5)),(12,6.4,0))
        sc=Scene(cam); duckW(sc,t,q); noob(sc,(5.5,1.1,-1.5),yaw=math.pi,arms=1.55,sad=True,pose='out',blink=(t%2)<.12); bg=SKYC
    elif i==7:
        if sh==0: cam=Cam((3,2.2,2.5+1*u),(0,3,10))
        else: cam=Cam((.5,14,6),(0,2,10.2))
        sc=Scene(cam); town(sc,t)
        sc.box((0,3.3,10),(2.6,2.6,2.6),(190,140,80)); noob(sc,(0,1.1,10),yaw=math.pi,ph=math.sin(t*14)*.4)
        for j,(x,z) in enumerate([(-4,7),(4,7),(-3,13),(3,13)]): noob(sc,(x,1.1,z),yaw=(math.pi/2 if x<0 else -math.pi/2)+0.3,torc=PAL[j],legc=(60,60,80),skin=(255,205,160),sad=True)
        bg=SKYT
    elif i==8:
        n=min(int(u*3),2)
        if n==0: sc=Scene(Cam((0,9,36-6*(u*3%1)),(0,12,46))); town(sc,t); clock_hands(sc,0,3)
        elif n==1:
            ang=(u*3-1)*2.5; sc=Scene(Cam((10*math.sin(ang),9,10-10*math.cos(ang)),(0,2,10))); town(sc,t)
            sc.box((0,3.3,10),(2.6,2.6,2.6),(190,140,80)); noob(sc,(0,1.1,10),yaw=math.pi)
            for q in range(24): aa=q/24*6.283; sc.box((math.cos(aa)*5,1.15,10+math.sin(aa)*5),(.9,.06,.9),(230,40,50))
        else:
            sc=Scene(Cam((1.5,3,5.5-1.5*(u*3-2)),(0,3.2,10))); town(sc,t); sc.box((0,3.3,10),(2.6,2.6,2.6),(190,140,80)); noob(sc,(0,1.1,10),yaw=math.pi)
        bg=SKYT
    elif i==9:
        vt=vanishT()
        if sh==0: sc=Scene(Cam((0,4.2,-5),(0,3,12)))
        else: sc=Scene(Cam((0.5,3.2,5.2-1.0*(u-.5)/.5),(0,3.3,10)))
        town(sc,t); crowd(sc,t,math.pi if sh==0 else 0,vt=vt)
        pos=[(x,z) for z in (7,11) for x in (-6,-3,0,3,6)][:9]
        for ii,(x,z) in enumerate(pos): confetti(sc,x,z,vt+ii*0.1,t)
        noob(sc,(0,1.1,10),yaw=math.pi,sad=True,blink=(t%1.2)<.1,arms=.6); bg=SKYT
    else:
        if sh==0: ang=-0.6+1.2*ease(u/.5); cam=Cam((14*math.sin(ang),5,16-14*math.cos(ang)),(0,3.5,16))
        else: uu=(u-.5)/.5; cam=Cam((0,3.6+.5*uu,6.5+3.5*uu),(0,3.9,16))
        sc=Scene(cam); town(sc,t); mayor(sc,t,show=False); noob(sc,(0,2.6,16),yaw=math.pi,arms=1.6,torc=(40,110,235),legc=(50,70,140),hat=(30,30,40)); bg=SKYT
    return sc,bg,i,u
# audio
n=int(END*SR); mix=np.zeros(n,np.float32)
for a,s0 in zip(aud,starts): ii=int(s0*SR); mix[ii:ii+len(a)]+=a
def add(snd,at,g=1.0):
    ii=int(at*SR)
    if ii<n: mix[ii:ii+len(snd)]+=snd[:max(0,n-ii)]*g
def sweep(f0,f1,d,dec=10):
    t=np.linspace(0,d,int(d*SR)); f=f0+(f1-f0)*t/d; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*dec)).astype(np.float32)
def whoosh(d):
    t=np.linspace(0,d,int(d*SR)); nz=np.convolve(np.random.randn(len(t)),np.ones(40)/40,'same'); return (nz*np.sin(np.pi*t/d)).astype(np.float32)
def tick(): t=np.linspace(0,.04,int(.04*SR)); return (np.sin(2*np.pi*1800*t)*np.exp(-t*90)).astype(np.float32)
def quack():
    t=np.linspace(0,.28,int(.28*SR)); f=330-200*t/.28; w=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+np.sin(2*np.pi*np.cumsum(f*2)/SR)*.2; return (w*np.exp(-t*7)).astype(np.float32)
def bell(): t=np.linspace(0,1.6,int(1.6*SR)); return ((np.sin(2*np.pi*392*t)+.6*np.sin(2*np.pi*784*t)+.3*np.sin(2*np.pi*1176*t))*np.exp(-t*2.6)).astype(np.float32)
def sparkle(): t=np.linspace(0,.9,int(.9*SR)); return (sum(np.sin(2*np.pi*f*t)*np.exp(-t*4) for f in (1200,1600,2100,2600))/4).astype(np.float32)
# shot cuts
cuts=[]
for i in range(len(aud)):
    a,b=seg(i); cuts+= [a,(a+b)/2] if SLOT[i]!=8 else [a,a+(b-a)/3,a+2*(b-a)/3]
for c in cuts[1:]: add(whoosh(.18),c-0.05,0.18)
def idx(x): return [i for i,v in enumerate(SLOT) if v==x]
if r3 and r8:
    sA,bA=seg(r3[0])[0],seg(r8[0])[1]; tt=sA
    while tt<bA: add(tick(),tt,0.22); tt+=0.5 if tt<bA-8 else 0.25
for k_ in idx(4):
    a4,b4=seg(k_); h=((b4-a4)-0.3)/2; add(sweep(300,1200,.18,12),a4+.2,.35); add(sweep(300,1200,.18,12),a4+.2+h,.35)
for k_ in idx(5):
    a5,b5=seg(k_); add(whoosh(1.0),a5+(b5-a5)*.15,.6)
for k_ in idx(6):
    a6,b6=seg(k_)
    for q in range(3): add(quack(),a6+(b6-a6)*.32+q*.66,.4)
for k_ in idx(8):
    for q in range(3): add(sweep(440+q*100,440+q*100,.22,8),seg(k_)[0]+(seg(k_)[1]-seg(k_)[0])*q/3+0.02,.35)
add(bell(),vanishT()-0.15,.45); add(sparkle(),vanishT(),.5)
tm=np.arange(n)/SR; mix+=(0.035*np.sin(2*np.pi*65*tm)*(1+.5*np.sin(2*np.pi*1.6*tm))).astype(np.float32)
pk=np.abs(mix).max(); mix=mix/max(pk/0.89,1); sf.write(f'film_{EP}.wav',mix,SR)

WORDS=[]
EMPH={'lava','duck','bob','three','two','one','vanishes','vanishes','vanished','gravity','day','list','comment','everyone'}
for i,(a,tx) in enumerate(zip(aud,DISP)):
    ws=tx.split(); wt=[len(w)+(5 if w[-1] in '.,!?' else 0) for w in ws]; dur=len(a)/SR; tot=sum(wt); tcur=starts[i]
    for w,x in zip(ws,wt):
        t1=tcur+dur*x/tot; WORDS.append((tcur,t1,w)); tcur=t1
def word_cap(im,t):
    for k,(t0,t1,w) in enumerate(WORDS):
        if t0<=t<t1+0.05:
            if k+1<len(WORDS) and t>=WORDS[k+1][0]: continue
            raw=w.rstrip('.,'); em=raw.lower().strip('!?') in EMPH or raw.endswith('!') or raw[:1].isdigit()
            txt=raw.upper() if em else raw
            size=int((118 if em else 96)*(1+0.22*max(0,1-(t-t0)/0.1)))
            d=ImageDraw.Draw(im,'RGBA'); f=font(size)
            while d.textlength(txt,font=f)>W-60: size-=4; f=font(size)
            tw=d.textlength(txt,font=f)
            d.text(((W-tw)/2,H*0.66),txt,font=f,fill=(255,222,40,255),stroke_width=11,stroke_fill=(0,0,0,255))
            return
def frame_old(t):
    sc,bg,i,u=build(t); im=sc.render(bg)
    hud(im,t)
    word_cap(im,t)
    return im
FOGS={'town':(240,190,150),'lava':(120,45,25),'room':(60,45,70),'hall':(60,46,70)}
def frame(t):
    sc,bg,i,u=build(t)
    kind='town' if i in (0,1,2,3,7,8,9,10) else ('lava' if i==4 else ('room' if i==5 else 'hall'))
    sc.fog=FOGS[kind]
    im=sc.render(sky_for(kind,sc.cam)); glows(im,sc); im=post(im,kind)
    hud(im,t); word_cap(im,t)
    return im
if sys.argv[1]=='test':
    names=[]
    for j,tt in enumerate([END*f for f in (.03,.12,.2,.3,.4,.5,.58,.66,.75,.83,.9,.97)]):
        frame(tt).convert('RGB').resize((240,427)).save(f't2_{j:02d}.jpg')
    sys.exit()
if sys.argv[1]=='part':
    a0,b0=int(sys.argv[2]),int(sys.argv[3])
    cmdp=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',f'part_{EP}_{a0}.mp4']
    pp=subprocess.Popen(cmdp,stdin=subprocess.PIPE)
    for f in range(a0,min(b0,int(END*FPS))): pp.stdin.write(np.asarray(frame(f/FPS).convert('RGB')).tobytes())
    pp.stdin.close(); pp.wait(); sys.exit()
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','film2.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','160k','-t',f'{END:.2f}','/mnt/user-data/outputs/town_vanish_real.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in range(int(END*FPS)): p.stdin.write(np.asarray(frame(f/FPS).convert('RGB')).tobytes())
p.stdin.close(); p.wait()
