import numpy as np, math, random, subprocess, sys, os, json
import soundfile as sf
from PIL import Image, ImageDraw
from kokoro_onnx import Kokoro
from eng3d2 import *
from common import font, FPS
import env as _env
from env import post
import mctex
from mctex import Scene3, tbox, _img, _noise, _px, _nz, clamp
Scene=Scene3
SR=24000
EP=os.environ.get('EP','mc_facts1')
E=json.load(open('episodes.json'))['episodes'][EP]
DISP=E['disp']
VOICE=E.get('voice','am_puck')
if sys.argv[1]=='prep':
    k=Kokoro('kokoro.onnx','voices.bin'); aud=[]
    for tx in E['texts']:
        a_,_=k.create(tx,voice=VOICE,speed=E.get('speed',1.1),lang='en-us'); aud.append(a_)
    rv,_=k.create("Hey. What's up.",voice='am_onyx',speed=0.9,lang='en-us')
    np.save(f'aud_{EP}.npy',np.array(aud,dtype=object),allow_pickle=True); np.save(f'rev_{EP}.npy',rv); sys.exit()
aud=list(np.load(f'aud_{EP}.npy',allow_pickle=True)); rev=np.load(f'rev_{EP}.npy')
gap=0.10; starts=[]; t=0.1
for a in aud: starts.append(t); t+=len(a)/SR+gap
ENDS=starts[1:]+[t+0.5]; END=ENDS[-1]
seg=lambda i:(starts[i]-0.06 if i>0 else 0, ENDS[i]-0.06 if i<len(aud)-1 else END)
NS=len(aud)
print('END',round(END,2),[round(x,1) for x in starts])
def ease(u): u=min(max(u,0),1); return u*u*(3-2*u)
PK={'P':(240,160,170),'K':(30,30,30),'W':(255,255,255),'S':(226,124,134),'N':(150,60,70)}
mctex._TC['pig_body']=_img(_noise((240,160,170),9,8,8,seed=31))
mctex._TC['pig_face']=_img(_nz(_px(["PPPPPPPP","PPPPPPPP","PKWPPWKP","PPPPPPPP","PPSSSSPP","PPSNSNPP","PPSSSSPP","PPPPPPPP"],PK),32,6))
mctex._TC['ender']=_img(_noise((20,20,26),4,8,8,seed=33))
EK={'K':(18,18,24),'V':(232,90,250)}
mctex._TC['ender_face']=_img(_nz(_px(["KKKKKKKK","KKKKKKKK","KKKKKKKK","VVKKKKVV","KKKKKKKK","KKKKKKKK","KKKKKKKK","KKKKKKKK"],EK),34,3))
mctex._TC['water']=_img(_noise((50,110,220),14,16,16,seed=35))
mctex._TC['plank']=_img(_noise((165,132,80),12,16,16,seed=36))
_op=mctex.pick
def mypick(kind,face,fi,seed):
    if kind=='pighead': return 'pig_face' if fi==1 else 'pig_body'
    if kind=='pig': return 'pig_body'
    if kind=='enderhead': return 'ender_face' if fi==1 else 'ender'
    return _op(kind,face,fi,seed)
mctex.pick=mypick
PAL=mctex.PAL
def hero(sc,pos,yaw=0,ph=0,walk=0.0,arms=0.0,k=1.0,seed=5):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*0.85*walk
    tbox(sc,(-.25,.75,0),(.5,1.5,.5),'pants',Rb,T,pivot=(-.25,1.5,0),ang=sw,seed=seed,n=2,k=k)
    tbox(sc,(.25,.75,0),(.5,1.5,.5),'pants',Rb,T,pivot=(.25,1.5,0),ang=-sw,seed=seed+1,n=2,k=k)
    tbox(sc,(0,2.25,0),(1,1.5,.5),'shirt',Rb,T,seed=seed+2,n=3,k=k)
    tbox(sc,(-.75,2.25,0),(.5,1.5,.5),'skin',Rb,T,pivot=(-.75,3.0,0),ang=-sw-arms*2.6,seed=seed+3,n=2,k=k)
    tbox(sc,(.75,2.25,0),(.5,1.5,.5),'skin',Rb,T,pivot=(.75,3.0,0),ang=sw-arms*2.6,seed=seed+4,n=2,k=k)
    tbox(sc,(0,3.5,0),(1,1,1),'head',Rb,T,seed=seed+5,n=8,k=k)
def creeper(sc,pos,yaw=0,ph=0,flash=0.0,puff=1.0):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*.6
    for sx,sz,s_ in ((-.3,-.5,sw),(.3,-.5,-sw),(-.3,.5,-sw),(.3,.5,sw)):
        tbox(sc,(sx,.4,sz),(.5,.8,.5),'boomer',Rb,T,pivot=(sx,.8,sz),ang=s_,seed=8,n=2,flash=flash,k=puff)
    tbox(sc,(0,1.55,0),(1,1.5,.5),'boomer',Rb,T,seed=9,n=3,flash=flash,k=puff)
    tbox(sc,(0,2.8,0),(1,1,1),'boomhead',Rb,T,seed=10,n=8,flash=flash,k=puff)
def pig(sc,pos,yaw=0,ph=0,sy=1.0,sz=1.0,flash=0.0):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*.5
    for sx,zz,s_ in ((-.4,-.7,sw),(.4,-.7,-sw),(-.4,.7,-sw),(.4,.7,sw)):
        tbox(sc,(sx,.4,zz*sz),(.5,.8,.5),'pig',Rb,T,pivot=(sx,.8,zz*sz),ang=s_,seed=4,n=2,flash=flash)
    tbox(sc,(0,1.3*sy,0),(1.25,1.0*sy,2.0*sz),'pig',Rb,T,seed=5,n=3,flash=flash)
    tbox(sc,(0,1.5*sy+.1,1.5*sz),(1,1,1),'pighead',Rb,T,seed=6,n=8,flash=flash)
def ender(sc,pos,yaw=0,ph=0,flash=0.0):
    Rb=Ry(yaw); T=np.array(pos,float); sw=math.sin(ph)*.45
    for sx,s_ in ((-.25,sw),(.25,-sw)): tbox(sc,(sx,1.9,0),(.28,3.8,.28),'ender',Rb,T,pivot=(sx,3.8,0),ang=s_,seed=1,n=2,flash=flash)
    tbox(sc,(0,4.55,0),(1,1.5,.5),'ender',Rb,T,seed=2,n=2,flash=flash)
    for sx,s_ in ((-.72,-sw),(.72,sw)): tbox(sc,(sx,3.4,0),(.28,3.6,.28),'ender',Rb,T,pivot=(sx,5.2,0),ang=s_,seed=3,n=2,flash=flash)
    tbox(sc,(0,5.8,0),(1,1,1),'enderhead',Rb,T,seed=7,n=8,flash=flash)
def tree(sc,x,z):
    for h in range(4): tbox(sc,(x,1+h*2,z),(2,2,2),'log',seed=h,n=3)
    for dx,dz,dy in [(-2,0,0),(2,0,0),(0,-2,0),(0,2,0),(-2,-2,0),(2,2,0),(-2,2,0),(2,-2,0),(0,0,2),(-2,0,2),(2,0,2),(0,-2,2),(0,2,2)]:
        tbox(sc,(x+dx,8+dy,z+dz),(2,2,2),'leaves',seed=dx*7+dz*3+dy,n=3)
    tbox(sc,(x,10,z),(2,2,2),'leaves',seed=77,n=3)
def world(sc,t):
    for ix in range(-5,6):
        for iz in range(-3,8):
            kind='water' if (ix in (3,4) and iz in (5,6)) else 'grass'
            if kind=='water': tbox(sc,(2*ix,-0.35,2*iz),(2,0.02,2),'water',seed=1,n=2)
            else: tbox(sc,(2*ix,-0.01,2*iz),(2,0.02,2),'grass',seed=ix*7+iz,n=3)
    for ix in range(-5,6):
        tbox(sc,(2*ix,-1.5,-6),(2,3,2),'dirt',seed=ix,n=2); tbox(sc,(2*ix,-1.5,16),(2,3,2),'dirt',seed=ix+50,n=2)
    for iz in range(-3,8):
        tbox(sc,(-10,-1.5,2*iz),(2,3,2),'dirt',seed=iz+9,n=2); tbox(sc,(10,-1.5,2*iz),(2,3,2),'dirt',seed=iz+70,n=2)
    tree(sc,-8,10); tree(sc,8,0)
    for q in range(14):
        r=random.Random(q); x=r.uniform(-9,9); z=r.uniform(-4,14)
        if not (5<x<9 and 8<z<13): tbox(sc,(x,0.3,z),(.3,.6,.3),'conf',seed=q,n=1)
def clouds(sc,t):
    for i in range(10):
        r=random.Random(40+i); x=r.uniform(-30,60); z=r.uniform(10,60); y=r.uniform(14,22)
        tbox(sc,((x+t*0.8*(1+i%3))%110-45,y,z),(r.uniform(6,12),1.6,r.uniform(4,7)),'cloud',seed=i,n=1)
def sky(c,w=W,h=H):
    b=clamp(0.5+0.7*math.sin(2*math.pi*c),0.12,1.0)
    top=np.array((70,150,255))*b+np.array((6,8,28))*(1-b); bot=np.array((205,232,255))*b+np.array((26,30,64))*(1-b)
    if 0.42<c<0.58 or c>0.94 or c<0.06: bot=bot*0.7+np.array((255,140,80))*0.3
    yy=np.linspace(0,1,h)[:,None,None]
    im=Image.fromarray(((top*(1-yy)+bot*yy)*np.ones((h,w,3))).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
    for body,cc,col in (('sun',c%1.0,(255,246,160)),('moon',(c+0.5)%1.0,(235,238,250))):
        if cc<0.5:
            u=cc/0.5; x=w*(0.08+0.84*u); y=h*(0.42-0.3*math.sin(math.pi*u)); r=60
            d.rectangle([x-r,y-r,x+r,y+r],fill=col)
    if b<0.5:
        r_=random.Random(3)
        for _ in range(40): x=r_.uniform(0,w); y=r_.uniform(0,h*0.4); d.rectangle([x,y,x+4,y+4],fill=(255,255,255,int(255*(1-b*2))))
    return im
def billboard(im,sc,p,text,size=60,col=(255,255,255)):
    q=sc.cam.proj(p)
    if q[2]<1: return
    d=ImageDraw.Draw(im,'RGBA'); f=font(size); tw=d.textlength(text,font=f)
    d.text((q[0]-tw/2,q[1]-size/2),text,font=f,fill=col+(255,),stroke_width=8,stroke_fill=(0,0,0,255))
def build(t):
    i=max(j for j in range(NS) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=clamp((t-a)/(b-a)); sh=0 if u<0.5 else 1
    c=0.22; info={}
    bob=(-5.5,0,4.0); byaw=math.pi*0.8; barms=0.2; bph=0; bwalk=0.0
    if i==0:
        ang=-0.9+0.9*ease(u); cam=Cam((14*math.sin(ang),5.5,2-14*math.cos(ang)+4),(0,2.8,6)); info['teaser']=1
        bob=(-3.0,0,3.5); byaw=math.pi*0.9; barms=0.9
    elif i==1:
        m=clamp((u-0.28)/0.4); fl=1.0 if 0.64<u<0.72 else 0.0
        cam=Cam((7*math.sin(-0.7+0.8*u),4.2,6-7*math.cos(-0.7+0.8*u)),(0,1.6,6)) if sh==0 else Cam((1.2,2.4,1.5),(0,1.7,6))
        bob=(-5.0,0,3.0); byaw=math.pi*0.75; barms=0.35+0.15*math.sin(t*5)
        info['f1']=(m,fl,u)
    elif i==2:
        c=0.6
        cam=Cam((-5,1.4,0.5),(0,4.5,6)) if sh==0 else Cam((1.5,5.4,2.5),(0,5.8,6))
        bob=(-6.5,0,2.0); byaw=math.pi*0.7; barms=0.3
        info['f2']=u
    elif i==3:
        c=0.1+2.0*ease(u)
        cam=Cam((4+2*math.sin(t*0.7),5.5,-4),(0,2.6,6))
        bob=(-1.2,0,5.0); byaw=math.pi; bwalk=1.0; bph=t*7; barms=0.1
        info['f3']=u
    else:
        cam=Cam((0,5.0,-9.0+1.0*u),(0,3.6,9)); bob=(0,0,3.0); byaw=math.pi; barms=0.9
        info['end']=u; c=0.25
    sc=Scene(cam); sc.fog=(205,232,255) if c%1<0.45 or c%1>0.95 else (60,70,120)
    world(sc,t); clouds(sc,t)
    hero(sc,bob,yaw=byaw,ph=bph,walk=bwalk,arms=barms)
    return sc,i,u,c,info
def exhibit(sc,t,i,u,info):
    if i==0:
        pig(sc,(-4,0,9),yaw=math.pi*0.9,ph=t*3); ender(sc,(5,0,9),yaw=-math.pi*0.9,ph=t*2)
    if 'f1' in info:
        m,fl,uu=info['f1']
        if uu<0.64: pig(sc,(0,0,6),yaw=math.pi*0.8,ph=t*5 if m<0.01 else 0,sy=1+0.9*m,sz=1-0.55*m,flash=0.0)
        elif uu<0.72: pig(sc,(0,0,6),yaw=math.pi*0.8,sy=1.9,sz=0.45,flash=1.0)
        else: creeper(sc,(0,0,6),yaw=math.pi*0.9,ph=t*3,puff=1.0+0.08*math.sin(t*20))
    if 'f2' in info:
        uu=info['f2']
        if uu<0.85: ender(sc,(0,0,6),yaw=math.pi*0.9+0.3*math.sin(t*1.5),ph=t*2)
        else:
            for q in range(26):
                r=random.Random(q); tt=(uu-0.85)*3.0
                tbox(sc,(r.uniform(-1,1)+0,1+r.uniform(0,5)+tt*2,6+r.uniform(-1,1)),(.25,.25,.25),'conf',seed=3,n=1)
    if 'end' in info:
        for x,kd in ((-5,'boomer'),(0,'ender'),(5,'stone')):
            tbox(sc,(0,0,0),(1.8,1.8,1.8),kd,Ry(t*1.2),(x,3.4+0.3*math.sin(t*3+x),9),seed=3,n=4)
def overlays(im,sc,t,i,u,info):
    d=ImageDraw.Draw(im,'RGBA')
    if 'f1' in info:
        uu=info['f1'][2]
        if uu>0.15: billboard(im,sc,(0,3.9,6),"PIG" if uu<0.64 else ("???" if uu<0.72 else "CREEPER"),68,(255,200,210) if uu<0.7 else (120,255,120))
        if 0.3<uu<0.64: billboard(im,sc,(0,4.9,6),"TALL, NOT LONG",40,(255,255,255))
    if 'f2' in info:
        uu=info['f2']; txt="?PU S'TAHW  ...  YEH" if uu<0.55 else "HEY ... WHAT'S UP?"
        if uu<0.85: billboard(im,sc,(0,8.2,6),txt,40,(230,120,255))
    if 'f3' in info:
        uu=info['f3']; mins=int(20*uu*1.0)
        f=font(76); s_=f"{mins:02d}:00"; tw=d.textlength(s_,font=f)
        d.rounded_rectangle([(W-tw)/2-30,170,(W+tw)/2+30,270],radius=22,fill=(0,0,0,170)); d.text(((W-tw)/2,180),s_,font=f,fill=(255,230,80,255))
        d2=font(36); s2="REAL MINUTES = ONE DAY"; tw2=d.textlength(s2,font=d2); d.text(((W-tw2)/2,290),s2,font=d2,fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if 'end' in info:
        for n_,x in (("1",-5),("2",0),("3",5)): billboard(im,sc,(x,6.4+0.3*math.sin(t*3+x),9),n_,110,(255,230,60))
    tags={0:"3 FACTS",1:"FACT 1/3",2:"FACT 2/3",3:"FACT 3/3",4:"YOUR TURN"}
    txt=tags.get(i,""); f=font(44); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=(255,255,255,255))
WORDS=[]
EMPH={'creepers','mistake','pig','endermen','english','backwards','twenty','minutes','three','minecraft','one','two','number','fake','real'}
for i_,(a,tx) in enumerate(zip(aud,DISP)):
    ws=tx.split(); wt=[len(w)+(5 if w[-1] in '.,!?' else 0) for w in ws]; dur=len(a)/SR; tot=sum(wt); tcur=starts[i_]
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
            d.text(((W-tw)/2,H*0.7),txt,font=f,fill=(255,222,40,255),stroke_width=11,stroke_fill=(0,0,0,255))
            return
def frame(t):
    sc,i,u,c,info=build(t); exhibit(sc,t,i,u,info)
    im=sc.render(sky(c)); im=post(im,'mc'); overlays(im,sc,t,i,u,info); word_cap(im,t); return im
n=int(END*SR); mix=np.zeros(n,np.float32)
for a,s0 in zip(aud,starts): ii=int(s0*SR); mix[ii:ii+len(a)]+=a
def add(snd,at,g=1.0):
    ii=int(at*SR)
    if 0<=ii<n: mix[ii:ii+len(snd)]+=snd[:max(0,n-ii)]*g
def sweep(f0,f1,d,dec=10):
    tt=np.linspace(0,d,int(d*SR)); f=f0+(f1-f0)*tt/d; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*dec)).astype(np.float32)
def noise(d,lp=40,env=None):
    tt=np.linspace(0,d,int(d*SR)); nz=np.convolve(np.random.randn(len(tt)),np.ones(lp)/lp,'same'); return (nz*(np.sin(np.pi*tt/d) if env is None else env(tt))).astype(np.float32)
a1,b1=seg(1); a2,b2=seg(2); a3,b3=seg(3)
add(sweep(300,220,.25,6)*.6,a1+0.05*(b1-a1),.5); add(sweep(500,120,.5,4)*.5+noise(.5,5,lambda x:np.exp(-x*7)),a1+0.64*(b1-a1),.7)
add(noise(1.0,14,lambda tt:np.clip(tt/0.3,0,1)*np.exp(-tt*1.2)),a1+0.74*(b1-a1),.5)
rs=np.interp(np.linspace(0,len(rev)-1,int(len(rev)*1.25)),np.arange(len(rev)),rev[::-1]).astype(np.float32)
add(rs*0.9,a2+0.12*(b2-a2),.9)
add(sweep(1400,300,.4,6)*.6,a2+0.85*(b2-a2),.6)
for q in range(8): add(sweep(500+q*60,500+q*60,.08,30),a3+q*(b3-a3)/9,.25)
add(noise(1.2,60,lambda tt:np.sin(np.pi*tt/1.2)),a3+0.1,.25)
def music():
    out=np.zeros(n,np.float32); notes=[392.0,440.0,523.3,440.0,392.0,329.6,349.2,392.0,293.7,329.6,392.0,329.6]
    t0=0.0; k_=0
    while t0<END:
        f=notes[k_%len(notes)]; tt=np.linspace(0,1.0,int(SR*1.0)); w=(2/np.pi*np.arcsin(np.sin(2*np.pi*f*tt)))*np.exp(-tt*3.5)
        i0=int(t0*SR); sg=w[:max(0,n-i0)]; out[i0:i0+len(sg)]+=sg*0.06; t0+=0.35; k_+=1
    return out
mix+=music()
mix=mix/max(np.abs(mix).max()/0.89,1); sf.write(f'film_{EP}.wav',mix,SR)
if sys.argv[1]=='test':
    for j,tt in enumerate([END*f for f in (.03,.1,.17,.25,.32,.38,.46,.55,.63,.7,.8,.92)]):
        frame(tt).convert('RGB').resize((240,427)).save(f't2_{j:02d}.jpg')
    sys.exit()
if sys.argv[1]=='part':
    a0,b0=int(sys.argv[2]),int(sys.argv[3])
    cmdp=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',f'part_{EP}_{a0}.mp4']
    pp=subprocess.Popen(cmdp,stdin=subprocess.PIPE)
    for f in range(a0,min(b0,int(END*FPS))): pp.stdin.write(np.asarray(frame(f/FPS).convert('RGB')).tobytes())
    pp.stdin.close(); pp.wait(); sys.exit()
