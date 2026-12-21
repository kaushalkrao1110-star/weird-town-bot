T=open('film_mcf.py').read()
A=T[:T.index("def build(t):")]
A=A.replace("; rev=np.load(f'rev_{EP}.npy')","").replace("EP=os.environ.get('EP','mc_facts1')","EP=os.environ.get('EP','mc_facts2')")
C=T[T.index("WORDS=[]"):T.index("def frame(t):")]
AU=T[T.index("n=int(END*SR); mix=np.zeros(n,np.float32)"):T.index("a1,b1=seg(1)")]
TAIL=T[T.index("def music():"):]
NEW1=r"""
mctex._TC['obsidian']=_img(_noise((22,10,36),6,16,16,seed=41,dark=.15))
mctex._TC['portal']=_img(_noise((150,50,210),40,16,16,seed=42,dark=.2,light=.2))
mctex._TC['netherrack']=_img(_noise((120,44,44),20,16,16,seed=43,dark=.2,light=.1))
mctex._TC['lava']=_img(_noise((235,110,20),30,16,16,seed=44,dark=.1,light=.3))
mctex._TC['cat_body']=_img(_nz(_px(["OOOOOOOO","ODOODOOD","OOOOOOOO","ODOODOOD","OOOOOOOO","ODOODOOD","OOOOOOOO","OOOOOOOO"],{'O':(228,142,62),'D':(170,92,30)}),45,8))
CF={'O':(228,142,62),'D':(170,92,30),'K':(30,30,30),'G':(120,200,90),'P':(240,150,160),'W':(250,250,250)}
mctex._TC['cat_face']=_img(_nz(_px(["DOOOOOOD","DOOOOOOD","OGKOOKGO","OOOOOOOO","OOOPPOOO","OOWDDWOO","OOOOOOOO","OOOOOOOO"],CF),46,5))
_op2=mctex.pick
def mypick2(kind,face,fi,seed):
    if kind=='cathead': return 'cat_face' if fi==1 else 'cat_body'
    if kind=='cat': return 'cat_body'
    return _op2(kind,face,fi,seed)
mctex.pick=mypick2
def cat(sc,pos,yaw=0,ph=0,k=1.0):
    Rb=Ry(yaw); T_=np.array(pos,float); sw=math.sin(ph)*.5
    for sx,zz,s_ in ((-.2,-.5,sw),(.2,-.5,-sw),(-.2,.5,-sw),(.2,.5,sw)): tbox(sc,(sx,.3,zz),(.22,.6,.22),'cat',Rb,T_,pivot=(sx,.6,zz),ang=s_,seed=1,n=2,k=k)
    tbox(sc,(0,.8,0),(.6,.55,1.5),'cat',Rb,T_,seed=2,n=3,k=k)
    tbox(sc,(0,1.15,.95),(.6,.6,.6),'cathead',Rb,T_,seed=3,n=8,k=k)
    tbox(sc,(0,.95,-1.1),(.18,.18,.9),'cat',Rb,T_,pivot=(0,.95,-.7),ang=0.6+0.4*math.sin(ph*0.7),seed=4,n=1,k=k)
def ground(sc,left,right):
    for ix in range(-5,6):
        for iz in range(-3,8):
            kd=left if 2*ix<0 else right
            tbox(sc,(2*ix,-0.01,2*iz),(2,0.02,2),kd,seed=ix*7+iz,n=3)
def build(t):
    i=max(j for j in range(NS) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=clamp((t-a)/(b-a)); sh=0 if u<0.5 else 1
    c=0.22; info={}; bob=(-5.5,0,4.0); byaw=math.pi*0.8; barms=0.2; bph=0; bwalk=0.0; mode='grass'
    if i==0:
        ang=-0.9+0.9*ease(u); cam=Cam((14*math.sin(ang),5.5,6-14*math.cos(ang)),(0,2.8,6)); info['teaser']=1; bob=(-3.0,0,3.5); byaw=math.pi*0.9; barms=0.9
    elif i==1:
        c=0.7; mode='stone'; cam=Cam((0,3.8,-4+4*u),(0,4.2,9)); bob=(-1.8,0,5.0); byaw=math.pi; barms=0.9; info['f1']=u
    elif i==2:
        mode='nether'; cam=Cam((-2+4*u,4.4,-3.5),(0,3.0,8)); bob=(-9+8*clamp(u/0.6),0,4.0); byaw=math.pi/2; bwalk=1.0 if u<0.6 else 0.0; bph=t*9; barms=0.1; info['f2']=u
    elif i==3:
        cam=Cam((0,2.8,-4.5),(-1,1.6,6)) if sh==0 else Cam((4,1.8,2.6),(2,1.2,6)); bob=(6.5,0,2.0); byaw=math.pi*0.8; barms=0.4; info['f3']=u
    else:
        cam=Cam((0,5.0,-9.0+1.0*u),(0,3.6,9)); bob=(0,0,3.0); byaw=math.pi; barms=0.9; info['end']=u; c=0.25
    sc=Scene(cam); sc.fog=(205,232,255) if c%1<0.45 or c%1>0.95 else (60,70,120)
    if mode=='grass': world(sc,t); clouds(sc,t)
    elif mode=='stone': ground(sc,'stone','stone')
    else: ground(sc,'grass','netherrack')
    hero(sc,bob,yaw=byaw,ph=bph,walk=bwalk,arms=barms)
    return sc,i,u,c,info
def exhibit(sc,t,i,u,info):
    if i==0:
        cat(sc,(-4,0,9),yaw=math.pi*0.9,ph=t*3,k=1.8); creeper(sc,(5,0,9),yaw=-math.pi*0.9,ph=t*2)
    if 'f1' in info:
        for y in (1,3,5):
            tbox(sc,(-4.5,y,9),(2,2,2),'stone',seed=y,n=3); tbox(sc,(4.5,y,9),(2,2,2),'stone',seed=y+5,n=3)
        for x in (-2.2,0,2.2): tbox(sc,(x,7,9),(2.2,2,2),'stone',seed=int(x*3),n=3)
        tbox(sc,(0,3.2,11.5),(9,7,1),'ender',n=1)
        for x in (-3.0,3.0): tbox(sc,(x,3,8.2),(.25,1.1,.25),'plank',n=1)
    if 'f2' in info:
        uu=info['f2']
        for y in (0.8,2.4,4.0,5.6,7.2):
            tbox(sc,(-2.4,y,9),(1.6,1.6,1.6),'obsidian',n=2); tbox(sc,(2.4,y,9),(1.6,1.6,1.6),'obsidian',n=2)
        for x in (-2.4,-0.8,0.8,2.4): tbox(sc,(x,8.8,9),(1.6,1.6,1.6),'obsidian',n=2)
        for x in (-0.8,0.8): tbox(sc,(x,0.8,9),(1.6,1.6,1.6),'obsidian',n=2)
        tbox(sc,(0,4.8,9),(3.2,6.4,0.25),'portal',n=3)
        for kk in range(min(8,int(uu*16))): tbox(sc,(-9.5+kk*1.25,0.15,6.0),(1.0,0.3,1.0),'stone',seed=kk,n=2)
        if uu>0.55: tbox(sc,(4.6,0.15,6.0),(1.0,0.3,1.0),'netherrack',seed=2,n=2)
        for ix in (4,5):
            for iz in (5,6): tbox(sc,(2*ix,0.02,2*iz),(2,0.02,2),'lava',seed=ix+iz,n=2)
    if 'f3' in info:
        uu=info['f3']; hiss=0.4<uu<0.55
        cat(sc,(2.8,0,6),yaw=-math.pi/2,ph=t*2,k=1.8*(1.2 if hiss else 1.0))
        if uu<0.45: cx=-8+7.0*clamp(uu/0.45); yw=math.pi/2
        else: cx=-1.0-12.0*(uu-0.45)/0.55; yw=-math.pi/2
        creeper(sc,(cx,0,6),yaw=yw,ph=t*12 if uu>0.45 else t*8,flash=1.0 if (hiss and int(t*14)%2==0) else 0.0)
    if 'end' in info:
        for x,kd in ((-5,'obsidian'),(0,'portal'),(5,'cat_body')):
            tbox(sc,(0,0,0),(1.8,1.8,1.8),kd,Ry(t*1.2),(x,3.4+0.3*math.sin(t*3+x),9),seed=3,n=4)
def overlays(im,sc,t,i,u,info):
    d=ImageDraw.Draw(im,'RGBA')
    if 'f1' in info:
        uu=info['f1']
        for x in (-3.0,3.0):
            q=sc.cam.proj((x,3.8,8.2))
            if q[2]>1: d.ellipse([q[0]-110,q[1]-110,q[0]+110,q[1]+110],fill=(255,190,60,55))
        billboard(im,sc,(0,9.8,9),"CAVE GAME" if uu<0.5 else "MINECRAFT",72,(255,255,255) if uu<0.5 else (120,255,120))
        if 0.48<uu<0.56: d.rectangle([0,0,W,H],fill=(255,255,255,120))
    if 'f2' in info:
        uu=info['f2']
        if uu>0.15: billboard(im,sc,(-6,2.8,6),"8 STEPS",52,(255,255,255))
        if uu>0.55: billboard(im,sc,(4.6,2.4,6),"1 STEP",52,(255,160,160))
        f=font(80); s_="1 = 8"; tw=d.textlength(s_,font=f)
        d.rounded_rectangle([(W-tw)/2-30,170,(W+tw)/2+30,280],radius=22,fill=(0,0,0,170)); d.text(((W-tw)/2,182),s_,font=f,fill=(230,120,255,255))
    if 'f3' in info:
        uu=info['f3']
        if 0.38<uu<0.6: billboard(im,sc,(2.8,3.4,6),"HISS!",58,(255,255,255))
    if 'end' in info:
        for n_,x in (("1",-5),("2",0),("3",5)): billboard(im,sc,(x,6.4+0.3*math.sin(t*3+x),9),n_,110,(255,230,60))
    tags={0:"3 MORE FACTS",1:"FACT 1/3",2:"FACT 2/3",3:"FACT 3/3",4:"YOUR TURN"}
    txt=tags.get(i,""); f=font(44); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=(255,255,255,255))
"""
NEW2=r"""
EMPH.update({'cave','game','nether','cats','creepers','steps','eight','seriously','more'})
def frame(t):
    sc,i,u,c,info=build(t); exhibit(sc,t,i,u,info)
    im=sc.render(sky(c)); im=post(im,'mc'); overlays(im,sc,t,i,u,info); word_cap(im,t); return im
"""
SFX=r"""a1,b1=seg(1); a2,b2=seg(2); a3,b3=seg(3)
add(sweep(900,300,.3,8)*.5,a1+0.5*(b1-a1),.7); add(noise(1.5,40,lambda tt:np.exp(-tt*1.5)*np.clip(tt/0.2,0,1)),a1+0.1,.2)
for q in range(9): add(sweep(520,520,.06,30),a2+0.05*(b2-a2)+0.5*(b2-a2)*(q/9),.28)
add(sweep(90,130,1.5,1.2)*.8,a2+0.05,.35)
add(noise(1.0,14,lambda tt:np.clip(tt/0.3,0,1)*np.exp(-tt*1.0)),a3+0.25*(b3-a3),.5)
add(sweep(700,950,.18,6)*.6,a3+0.4*(b3-a3),.7); add(sweep(950,520,.25,5)*.6,a3+0.4*(b3-a3)+0.18,.7)
for q in range(10): add(sweep(300,200,.12,18),a3+0.5*(b3-a3)+q*0.08,.25)
"""
OUT=A+NEW1+C+"\n"+NEW2+AU+SFX+TAIL
open('film_mcf2.py','w').write(OUT)
print('film_mcf2.py generated',len(OUT))
