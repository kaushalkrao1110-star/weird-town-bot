import numpy as np, math, random, subprocess, sys, os, json
import soundfile as sf
from PIL import Image, ImageDraw
from kokoro_onnx import Kokoro
from eng3d2 import *
from eng3d import cproj
from common import font, FPS, caption
import env as _env
from env import sky_for, post, glows
from mctex import Scene3
Scene=Scene3
SR=24000
EP=os.environ.get('EP','d102mc')
E=json.load(open('episodes.json'))['episodes'][EP]
DISP=E['disp']
import env as _e2; _e2.NIGHT=E.get('night',False)
if sys.argv[1]=='prep':
    k=Kokoro('kokoro.onnx','voices.bin'); aud=[]
    for tx in E['texts']:
        a_,_=k.create(tx,voice='am_puck',speed=1.12,lang='en-us'); aud.append(a_)
    np.save(f'aud_{EP}.npy',np.array(aud,dtype=object),allow_pickle=True); sys.exit()
aud=list(np.load(f'aud_{EP}.npy',allow_pickle=True))
gap=0.10; starts=[]; t=0.1
for a in aud: starts.append(t); t+=len(a)/SR+gap
ENDS=starts[1:]+[t+0.5]; END=ENDS[-1]
seg=lambda i:(starts[i]-0.06 if i>0 else 0, ENDS[i]-0.06 if i<len(aud)-1 else END)
NS=len(aud)
print('END',round(END,2),[round(x,1) for x in starts])
def ease(u): u=min(max(u,0),1); return u*u*(3-2*u)
def clamp(x,a=0,b=1): return min(max(x,a),b)
from mctex import tbox, Scene3, PAL
def hero(sc,pos,yaw=0,ph=0,walk=0.0,arms=0.0,k=1.0,seed=5):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*0.85*walk
    tbox(sc,(-.25,.75,0),(.5,1.5,.5),'pants',Rb,T,pivot=(-.25,1.5,0),ang=sw,seed=seed,n=2,k=k)
    tbox(sc,(.25,.75,0),(.5,1.5,.5),'pants',Rb,T,pivot=(.25,1.5,0),ang=-sw,seed=seed+1,n=2,k=k)
    tbox(sc,(0,2.25,0),(1,1.5,.5),'shirt',Rb,T,seed=seed+2,n=3,k=k)
    tbox(sc,(-.75,2.25,0),(.5,1.5,.5),'skin',Rb,T,pivot=(-.75,3.0,0),ang=-sw-arms*2.6,seed=seed+3,n=2,k=k)
    tbox(sc,(.75,2.25,0),(.5,1.5,.5),'skin',Rb,T,pivot=(.75,3.0,0),ang=sw-arms*2.6,seed=seed+4,n=2,k=k)
    tbox(sc,(0,3.5,0),(1,1,1),'head',Rb,T,seed=seed+5,n=8,k=k)
def boomer(sc,pos,yaw=0,ph=0,flash=0.0,puff=1.0):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*.6
    for sx,sz,s_ in ((-.3,-.5,sw),(.3,-.5,-sw),(-.3,.5,-sw),(.3,.5,sw)):
        tbox(sc,(sx,.4,sz),(.5,.8,.5),'boomer',Rb,T,pivot=(sx,.8,sz),ang=s_,seed=8,n=2,flash=flash,k=puff)
    tbox(sc,(0,1.55,0),(1,1.5,.5),'boomer',Rb,T,seed=9,n=3,flash=flash,k=puff)
    tbox(sc,(0,2.8,0),(1,1,1),'boomhead',Rb,T,seed=10,n=8,flash=flash,k=puff)
def gblock(sc,x,y,z,kind='grass',seed=0,k=1.0,n=3):
    tbox(sc,(x,y-1,z),(2,2,2),kind,seed=seed,n=n,k=k)
def block_state(t,tv,i):
    if tv is None or t<tv: return 0.0,1.0
    dt=t-tv; return 0.5*14*dt*dt, max(0.0,1-dt/0.55)
def tree(sc,x,z):
    for h in range(4): tbox(sc,(x,1+h*2,z),(2,2,2),'log',seed=h,n=3)
    for dx,dz,dy in [(-2,0,0),(2,0,0),(0,-2,0),(0,2,0),(-2,-2,0),(2,2,0),(-2,2,0),(2,-2,0),(0,0,2),(-2,0,2),(2,0,2),(0,-2,2),(0,2,2)]:
        tbox(sc,(x+dx,8+dy,z+dz),(2,2,2),'leaves',seed=dx*7+dz*3+dy,n=3)
    tbox(sc,(x,10,z),(2,2,2),'leaves',seed=77,n=3)
def island(sc,ox,nx,t,vans=None,withtree=False):
    r=nx//2
    for ix in range(-r,r+1):
        for iz in range(-r,r+1):
            x=ox+2*ix; z=2*iz
            dy,k=block_state(t,(vans or {}).get((ix,iz)),0)
            tbox(sc,(x,-1-dy,z),(2,2,2),'grass',seed=ix*5+iz,n=3,k=k)
            tbox(sc,(x,-3-dy,z),(2,2,2),'dirt',seed=ix*3+iz+1,n=3,k=k)
            if abs(ix)+abs(iz)>=2 and (ix+iz)%2==0: tbox(sc,(x,-5-dy,z),(2,2,2),'stone',seed=ix+iz*9,n=3,k=k)
    if withtree and not vans: tree(sc,-2,-2)
def clouds(sc,t):
    for i in range(14):
        r=random.Random(40+i); x=r.uniform(-30,60); z=r.uniform(-10,50); y=r.uniform(-22,-8)
        xx=(x+t*0.8*(1+i%3))%110-35
        tbox(sc,(xx,y,z),(r.uniform(6,12),1.6,r.uniform(4,7)),'cloud',seed=i,n=1)
# ---------- scene
def build(t):
    i=max(j for j in range(NS) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=clamp((t-a)/(b-a)); sh=0 if u<0.5 else 1
    A=seg(1); NB=7; bt=[A[0]+0.15+(A[1]-A[0]-0.35)*(kk+0.5)/NB for kk in range(NB)]
    placed=sum(1 for q in bt if t>=q)
    S4=seg(4); S5=seg(5)
    vans={}
    vans[(2,2)]=0.5; vans[(-2,2)]=1.5
    if t>=seg(0)[1]-1.2: vans[(2,-2)]=seg(0)[1]-0.9
    if t>=S4[0]:
        for ix in range(-2,3):
            for iz in range(-2,3): vans[(ix,iz)]=S4[0]+0.2+0.09*((ix+2)*5+(iz+2))
    bvan={}
    if t>=S4[0]+0.5:
        for kk in range(NB): bvan[kk]=S4[0]+0.5+0.17*kk
    if t>=S5[0]+0.5:
        for kk in range(NB): bvan.setdefault(kk,S5[0]+0.3+0.08*kk)
    bobx=0.0; ph=0.0; walk=0.0; arms=0.0; yaw=math.pi/2; boomx=None; boomf=0.0; puff=1.0; boomvis=True; boy=0.0
    if i==0:
        ang=-0.9+0.7*ease(u); w_=ease(clamp(t/1.5)); po=np.array((18*math.sin(ang),6.5,-18*math.cos(ang))); lo=np.array((0,2.2,0)); pc=np.array((0.5,4.4,-6.0)); lc=np.array((0,3.9,0)); cam=Cam(tuple(pc*(1-w_)+po*w_),tuple(lc*(1-w_)+lo*w_)); yaw=math.pi-ang; bobx=0
        arms=0.1
    elif i==1:
        bobx=4+2*placed+ (2*clamp((t-(bt[placed-1] if placed else a))/0.4) if placed<NB and placed>0 else 0)
        bobx=min(bobx,4+2*NB); walk=1.0; ph=t*9; arms=0.0
        cam=Cam((bobx+4,5,-15),(bobx+7,0.5,0)) if sh==0 else Cam((bobx+11,3.5,-6),(bobx,2.2,0))
    elif i==2:
        bobx=10.0; yaw=math.pi/2; boomx=26-14*ease(u*1.1); boomf=0.0 if u<.35 else (0.5+0.5*math.sin((t-a)*18)); puff=1+0.12*boomf
        cam=Cam((boomx-8,3.2,-8),(boomx-1,2.4,0)) if sh==1 else Cam((bobx-6,4,-13),(bobx+4,1.5,0))
    elif i==3:
        bobx=10.0; yaw=math.pi-0.35; arms=0.55; boomx=19.0; boomf=0.5+0.5*math.sin((t-a)*8)
        cam=Cam((bobx-1.5,4.2,-12.5),(bobx+2,3,0)) if sh==0 else Cam((bobx+6,4,-9),(bobx+3,2.5,0))
    elif i==4:
        n3=min(int(u*3),2); bobx=10.5+6*u; walk=1.0; ph=t*14; boomx=21.0; boomf=0.5+0.5*math.sin((t-a)*22); puff=1+0.18*boomf
        shake=(random.Random(int(t*40)).random()-.5)*.25
        cam=[Cam((bobx+3,4+shake,-12),(bobx+6,1.5,0)),Cam((bobx-9+shake,5.5,-8),(bobx+2,1,0)),Cam((bobx+4,2.2+shake,-7),(bobx+7,2.4,0))][n3]
    elif i==5:
        v=clamp(u/0.55); bobx=17.0+5*v; boy=5.5*math.sin(math.pi*v); walk=0.0; arms=0.9 if v<1 else 0.5; boomx=21.0; boomf=0.7
        popped=u>0.6; boomvis=not popped
        cam=Cam((bobx-4,5.5,-14),(bobx+3,2.0,0)) if sh==0 else Cam((bobx+5,4.5,-11),(bobx,3,0))
    else:
        bobx=22.0; yaw=math.pi; arms=0.95; ph=t*6
        cam=Cam((22+4*math.sin(0.5-0.5*u),5.5-1.5*u,-17+5*ease(u)),(22,3.2,0))
    sc=Scene(cam); sc.fog=(205,232,255)
    island(sc,0,5,t,vans,withtree=(i<=1 or t<S4[0]))
    island(sc,22,3,t)
    for kk in range(NB):
        if i>=2 or placed>kk:
            tp=bt[kk] if kk<len(bt) else 0
            pop=1.0 if i>=2 else clamp((t-tp)/0.22)*1.0
            popk=1+0.25*math.sin(math.pi*clamp((t-tp)/0.3)) if i<2 else 1
            dy,k=block_state(t,bvan.get(kk),0)
            gblock(sc,6+2*kk,-dy,0,'grass' if kk%2==0 else 'dirt',seed=kk+30,k=k*pop*popk)
    if i==3:
        for dz,kd in ((-1.6,'cobble'),(1.6,'dirt')):
            tbox(sc,(13.4+dz*1.1,4.6+0.3*math.sin(t*3+dz),0),(1.4,1.4,1.4),kd,Ry(t*1.5),(0,0,0),seed=3,n=4)
    hero(sc,(bobx,boy,0),yaw=yaw,ph=ph,walk=walk,arms=arms)
    if boomx is not None and boomvis: boomer(sc,(boomx,0,0),yaw=-math.pi/2,ph=t*9,flash=(1.0 if boomf>0.8 else 0.0),puff=puff)
    if E.get('boomers',1)>=2 and boomx is not None and boomvis: boomer(sc,(boomx+2.6,0,0),yaw=-math.pi/2,ph=t*9+1.3,flash=(1.0 if boomf>0.8 else 0.0),puff=puff)
    if i==5 and u>0.6:
        tt=(u-0.6)/0.4*(b-a)
        for q in range(24):
            r=random.Random(q); vx,vy,vz=(r.random()-.5)*10,3+r.random()*5,(r.random()-.5)*8
            tbox(sc,(21+vx*tt*.5,2+vy*tt-9*tt*tt,vz*tt*.5),(.4,.4,.4),'conf',seed=q,n=1)
    clouds(sc,t)
    return sc,i,u
# ---------- audio
n=int(END*SR); mix=np.zeros(n,np.float32)
for a,s0 in zip(aud,starts): ii=int(s0*SR); mix[ii:ii+len(a)]+=a
def add(snd,at,g=1.0):
    ii=int(at*SR)
    if 0<=ii<n: mix[ii:ii+len(snd)]+=snd[:max(0,n-ii)]*g
def sweep(f0,f1,d,dec=10):
    tt=np.linspace(0,d,int(d*SR)); f=f0+(f1-f0)*tt/d; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*dec)).astype(np.float32)
def noise(d,lp=40,env=None):
    tt=np.linspace(0,d,int(d*SR)); nz=np.convolve(np.random.randn(len(tt)),np.ones(lp)/lp,'same'); return (nz*(np.sin(np.pi*tt/d) if env is None else env(tt))).astype(np.float32)
def pop(): return sweep(520,180,.1,30)*.9+noise(.1,6,lambda tt:np.exp(-tt*60))*.4
def tick():
    tt=np.linspace(0,.04,int(.04*SR)); return (np.sin(2*np.pi*1800*tt)*np.exp(-tt*90)).astype(np.float32)
A1=seg(1); NB=7
for kk in range(NB): add(pop(),A1[0]+0.15+(A1[1]-A1[0]-0.35)*(kk+0.5)/NB,.5)
a2,b2=seg(2); add(noise(1.4,14,lambda tt:np.clip(tt/0.3,0,1)*np.exp(-tt*0.8)),a2+0.5*(b2-a2),.55)
a4,b4=seg(4); a5,b5=seg(5)
tt=seg(1)[0]
while tt<b4: add(tick(),tt,.2); tt+=0.5 if tt<b4-6 else 0.25
for kk in range(25): add(sweep(900,200,.14,14),a4+0.2+0.09*kk,.12)
add(sweep(200,40,.5,6)*1.0+noise(.5,5,lambda x:np.exp(-x*8)),a5+0.6*(b5-a5)+0.3,.8)
for q in range(3): add(sweep(660,990,.2,8),seg(6)[0]+0.2+q*.12,.25)
def music():
    out=np.zeros(n,np.float32); notes=[261.6,329.6,392.0,440.0,392.0,329.6,293.7,261.6,349.2,440.0,523.3,440.0,392.0,329.6,293.7,329.6]
    t0=0.0; k_=0
    while t0<END:
        f=notes[k_%len(notes)]; tt=np.linspace(0,1.0,int(SR*1.0)); w=(2/np.pi*np.arcsin(np.sin(2*np.pi*f*tt)))*np.exp(-tt*3.2)
        i0=int(t0*SR); sg=w[:max(0,n-i0)]; out[i0:i0+len(sg)]+=sg*0.07; t0+=0.4; k_+=1
    return out
mix+=music()
tm=np.arange(n)/SR; mix+=(0.03*np.sin(2*np.pi*72*tm)*(1+.5*np.sin(2*np.pi*1.4*tm))).astype(np.float32)
mix=mix/max(np.abs(mix).max()/0.89,1); sf.write(f'film_{EP}.wav',mix,SR)
# ---------- hud + captions
def hud(im,t):
    s0=seg(1)[0]; s1=seg(4)[1]; d=ImageDraw.Draw(im,'RGBA')
    if t<s0: txt=E.get("day","DAY 102"); col=(255,255,255,255)
    elif t<s1:
        r=max(0,59*(1-(t-s0)/(s1-s0))); txt=f"00:{int(r):02d}"; col=(255,70,70,255) if r<12 else (255,255,255,255)
    else: txt="SAFE"; col=(120,255,140,255)
    f=font(46); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=col)
WORDS=[]
EMPH={'vanishes','vanished','boomer','three','two','one','bob','block','comment','follow','confetti','cobblestone','dirt','your'}
for i,(a,tx) in enumerate(zip(aud,DISP)):
    ws=tx.split(); wt=[len(w)+(5 if w[-1] in '.,!?' else 0) for w in ws]; dur=len(a)/SR; tot=sum(wt); tcur=starts[i]
    for w,x in zip(ws,wt):
        t1=tcur+dur*x/tot; WORDS.append((tcur,t1,w)); tcur=t1
def word_cap(im,t):
    for k_,(t0,t1,w) in enumerate(WORDS):
        if t0<=t<t1+0.05:
            if k_+1<len(WORDS) and t>=WORDS[k_+1][0]: continue
            raw=w.rstrip('.,'); em=raw.lower().strip('!?') in EMPH or raw.endswith('!') or raw[:1].isdigit()
            txt=raw.upper() if em else raw
            size=int((118 if em else 96)*(1+0.22*max(0,1-(t-t0)/0.1)))
            d=ImageDraw.Draw(im,'RGBA'); f=font(size)
            while d.textlength(txt,font=f)>W-60: size-=4; f=font(size)
            tw=d.textlength(txt,font=f)
            d.text(((W-tw)/2,H*0.66),txt,font=f,fill=(255,222,40,255),stroke_width=11,stroke_fill=(0,0,0,255))
            return
def frame(t):
    sc,i,u=build(t); sc.fog=(205,232,255)
    sky=sky_for('mc',sc.cam).copy(); sd=ImageDraw.Draw(sky,'RGBA')
    D=np.array([0.35,0.55,0.75]); D=D/np.linalg.norm(D); p=sc.cam.proj(sc.cam.pos+D*400)
    if p[2]>1:
        r=int(F*30/p[2]*1.0)+30; sd.rectangle([p[0]-r*2,p[1]-r*2,p[0]+r*2,p[1]+r*2],fill=(255,255,220,60)); sd.rectangle([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=(255,244,160,255))
    im=sc.render(sky); im=post(im,'mc')
    caption(im,E.get("hook","ONE BLOCK VANISHES\nEVERY NIGHT"),150,0,2.4,t,size=72)
    if NS>=7:
        a3,b3=seg(3)
        if a3<=t<b3:
            d_=ImageDraw.Draw(im,'RGBA')
            for lab,(bx,by,bz) in (("A",(13.4-1.76,4.6+0.3*math.sin(t*3-1.6),0)),("B",(13.4+1.76,4.6+0.3*math.sin(t*3+1.6),0))):
                p=sc.cam.proj((bx,by+1.6,bz))
                if p[2]>1:
                    f_=font(120); tw=d_.textlength(lab,font=f_); d_.text((p[0]-tw/2,p[1]-70),lab,font=f_,fill=(255,255,255,255),stroke_width=10,stroke_fill=(0,0,0,255))
            caption(im,"TYPE A OR B",150,a3,b3,t,color=(255,255,255),size=76)
        a4,b4=seg(4)
        if a4<=t<b4:
            d_=ImageDraw.Draw(im,'RGBA'); f_=font(44); s_="FOLLOW FOR THE NEXT ONE"; tw=d_.textlength(s_,font=f_)
            d_.rounded_rectangle([(W-tw)/2-24,H-170,(W+tw)/2+24,H-100],radius=20,fill=(0,0,0,170)); d_.text(((W-tw)/2,H-163),s_,font=f_,fill=(255,230,60,255))
    hud(im,t); word_cap(im,t); return im
if sys.argv[1]=='test':
    for j,tt in enumerate([END*f for f in (.03,.1,.2,.3,.4,.5,.58,.66,.75,.83,.9,.97)]):
        frame(tt).convert('RGB').resize((240,427)).save(f't2_{j:02d}.jpg')
    sys.exit()
if sys.argv[1]=='part':
    a0,b0=int(sys.argv[2]),int(sys.argv[3])
    cmdp=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',f'part_{EP}_{a0}.mp4']
    pp=subprocess.Popen(cmdp,stdin=subprocess.PIPE)
    for f in range(a0,min(b0,int(END*FPS))): pp.stdin.write(np.asarray(frame(f/FPS).convert('RGB')).tobytes())
    pp.stdin.close(); pp.wait(); sys.exit()
