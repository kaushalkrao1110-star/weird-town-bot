T=open('film_mcf.py').read()
A=T[:T.index("def build(t):")]
A=A.replace("; rev=np.load(f'rev_{EP}.npy')","").replace("EP=os.environ.get('EP','mc_facts1')","EP=os.environ.get('EP','mc_facts3')")
C=T[T.index("WORDS=[]"):T.index("def frame(t):")]
AU=T[T.index("n=int(END*SR); mix=np.zeros(n,np.float32)"):T.index("a1,b1=seg(1)")]
TAIL=T[T.index("def music():"):]
NEW1=r"""
mctex._TC['phantom']=_img(_noise((70,90,150),14,16,16,seed=51,dark=.15))
PF={'B':(70,90,150),'G':(120,240,120),'K':(20,25,50)}
mctex._TC['phantom_face']=_img(_nz(_px(["BBBBBBBB","BBBBBBBB","BGGBBGGB","BBBBBBBB","BKKKKKKB","BBBBBBBB","BBBBBBBB","BBBBBBBB"],PF),52,5))
_op3=mctex.pick
def mypick3(kind,face,fi,seed):
    if kind=='phantomhead': return 'phantom_face' if fi==1 else 'phantom'
    return _op3(kind,face,fi,seed)
mctex.pick=mypick3
def phantom(sc,pos,yaw=0,flap=0.0,k=1.6):
    Rb=Ry(yaw); T_=np.array(pos,float)
    tbox(sc,(0,0,0),(.8,.5,2.2),'phantom',Rb,T_,seed=1,n=2,k=k)
    tbox(sc,(0,.05,1.4),(.8,.7,.8),'phantomhead',Rb,T_,seed=2,n=8,k=k)
    tbox(sc,(0,0,-1.5),(.3,.25,1.0),'phantom',Rb,T_,seed=3,n=1,k=k)
    for s_ in (-1,1):
        R2=Rb@Rz(s_*flap)
        tbox(sc,(s_*1.6*k,0,0),(2.8,.12,1.4),'phantom',R2,T_,seed=4,n=2,k=k)
def sky(c,w=W,h=H):
    b=clamp(0.5+0.7*math.sin(2*math.pi*c),0.12,1.0)
    top=np.array((70,150,255))*b+np.array((6,8,28))*(1-b); bot=np.array((205,232,255))*b+np.array((26,30,64))*(1-b)
    yy=np.linspace(0,1,h)[:,None,None]
    im=Image.fromarray(((top*(1-yy)+bot*yy)*np.ones((h,w,3))).astype(np.uint8)).convert('RGBA'); d=ImageDraw.Draw(im)
    for cc,col in ((c%1.0,(255,246,160)),((c+0.5)%1.0,(235,238,250))):
        if cc<0.5:
            u=cc/0.5; x=w*(0.08+0.84*u); y=h*(0.42-0.3*math.sin(math.pi*u)); r=60
            d.rectangle([x-r,y-r,x+r,y+r],fill=col)
    if b<0.5:
        r_=random.Random(3)
        for _ in range(40): x=r_.uniform(0,w); y=r_.uniform(0,h*0.4); d.rectangle([x,y,x+4,y+4],fill=(255,255,255,int(255*(1-b*2))))
    return im
def build(t):
    i=max(j for j in range(NS) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=clamp((t-a)/(b-a)); sh=0 if u<0.5 else 1
    c=0.22; info={}; bob=(-5.5,0,4.0); byaw=math.pi*0.8; barms=0.2; bph=0; bwalk=0.0; mode='grass'
    if i==0:
        ang=-0.9+0.9*ease(u); cam=Cam((14*math.sin(ang),5.5,6-14*math.cos(ang)),(0,2.8,6)); info['teaser']=1; bob=(-3.0,0,3.5); byaw=math.pi*0.9; barms=0.9
    elif i==1:
        c=0.2+3.0*ease(u)*0.97; cam=Cam((5,4.4,-3.5),(0,3.4,7)); bob=(-1.5,0,5.0); byaw=math.pi; barms=0.3; bwalk=0.0; info['f1']=u
    elif i==2:
        mode='air'; cam=Cam((0,16+4*u,-6),(0,0,9)); bob=(-14,0,0); byaw=math.pi; info['f2']=u
    elif i==3:
        cam=Cam((14*math.sin(-0.6+1.2*u),7,10-14*math.cos(-0.6+1.2*u)),(0,5.0,9)); bob=(-6.5,0,3.0); byaw=math.pi*0.85; barms=0.8; info['f3']=u
    else:
        cam=Cam((0,5.0,-9.0+1.0*u),(0,3.6,9)); bob=(0,0,3.0); byaw=math.pi; barms=0.9; info['end']=u; c=0.25
    sc=Scene(cam); sc.fog=(205,232,255) if c%1<0.45 or c%1>0.95 else (60,70,120)
    if mode=='grass': world(sc,t); clouds(sc,t)
    hero(sc,bob,yaw=byaw,ph=bph,walk=bwalk,arms=barms)
    return sc,i,u,c,info
def exhibit(sc,t,i,u,info):
    if i==0:
        phantom(sc,(-4,7,9),yaw=math.pi*0.9,flap=0.5*math.sin(t*8)); 
        for q in range(5): tbox(sc,(5+0.6*q,0.6+1.2*q,9),(1.2,1.2,1.2),('grass','dirt','stone','cobble','log')[q],n=2,seed=q)
    if 'f1' in info:
        uu=info['f1']
        if uu>0.7:
            for q in range(3):
                ang=t*2.2+q*2.1; r=6.0-3.0*clamp((uu-0.7)/0.3)
                phantom(sc,(-1.5+r*math.cos(ang),6.5+math.sin(t*3+q),5+r*math.sin(ang)),yaw=-ang+math.pi,flap=0.55*math.sin(t*9+q))
    if 'f2' in info:
        uu=info['f2']
        tbox(sc,(-2.2,0.1,0),(4,0.2,4),'water',n=2); tbox(sc,(-2.2,0.22,0),(2,0.06,2.4),'grass',n=2)
        cnt=min(7,int(uu*9))
        for q in range(cnt):
            gx=2.2+4.4*(q%4); gz=-4.4*(q//4)*-1.0+0.0
            tbox(sc,(gx+1.0,0.1,gz-0.0),(4,0.2,4),'grass',seed=q,n=2)
    if 'f3' in info:
        uu=info['f3']; n_=int(8+uu*60); L_=('grass','dirt','stone','cobble','log')
        layer=0; k=0; side=9; cnt=0
        while side>0 and cnt<n_:
            for ix in range(side):
                for iz in range(side):
                    if cnt>=n_: break
                    tbox(sc,(-4.8+ix*1.3+layer*0.65,0.6+layer*1.3,3+iz*1.3+layer*0.65),(1.2,1.2,1.2),L_[(ix+iz+layer)%5],seed=cnt,n=2); cnt+=1
            layer+=1; side-=2
    if 'end' in info:
        for x,kd in ((-5,'phantom'),(0,'water'),(5,'grass')):
            tbox(sc,(0,0,0),(1.8,1.8,1.8),kd,Ry(t*1.2),(x,3.4+0.3*math.sin(t*3+x),9),seed=3,n=4)
def overlays(im,sc,t,i,u,info):
    d=ImageDraw.Draw(im,'RGBA')
    if 'f1' in info:
        uu=info['f1']; day=min(3,1+int(uu*3.2)); f=font(76); s_=f"NO SLEEP: DAY {day}"; tw=d.textlength(s_,font=f)
        d.rounded_rectangle([(W-tw)/2-30,170,(W+tw)/2+30,270],radius=22,fill=(0,0,0,170)); d.text(((W-tw)/2,180),s_,font=f,fill=(255,230,80,255))
        if uu>0.72: billboard(im,sc,(-1.5,9.5,5),"PHANTOMS!",70,(160,255,160))
    if 'f2' in info:
        uu=info['f2']; billboard(im,sc,(-2.2,2.0,0),"EARTH",64,(255,255,255))
        if uu>0.5: billboard(im,sc,(8,2.0,-1),"MINECRAFT = 7x",60,(120,255,120))
    if 'f3' in info:
        uu=info['f3']; f=font(78); s_=f"{int(300*clamp(uu*1.4)):03d},000,000+"; tw=d.textlength(s_,font=f)
        d.rounded_rectangle([(W-tw)/2-30,170,(W+tw)/2+30,280],radius=22,fill=(0,0,0,170)); d.text(((W-tw)/2,182),s_,font=f,fill=(255,230,80,255))
        d2=font(40); s2="COPIES SOLD"; tw2=d.textlength(s2,font=d2); d.text(((W-tw2)/2,300),s2,font=d2,fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if 'end' in info:
        for n_,x in (("1",-5),("2",0),("3",5)): billboard(im,sc,(x,6.4+0.3*math.sin(t*3+x),9),n_,110,(255,230,60))
    tags={0:"3 MORE FACTS",1:"FACT 1/3",2:"FACT 2/3",3:"FACT 3/3",4:"YOUR TURN"}
    txt=tags.get(i,""); f=font(44); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=(255,255,255,255))
"""
NEW2=r"""
EMPH.update({'phantoms','sleep','earth','seven','copies','million','sold','three','days'})
def frame(t):
    sc,i,u,c,info=build(t); exhibit(sc,t,i,u,info)
    im=sc.render(sky(c)); im=post(im,'mc'); overlays(im,sc,t,i,u,info); word_cap(im,t); return im
"""
SFX=r"""a1,b1=seg(1); a2,b2=seg(2); a3,b3=seg(3)
add(noise(2.0,60,lambda tt:np.sin(np.pi*tt/2.0)),a1+0.1,.25)
for q in range(6): add(sweep(180,120,.3,6),a1+0.7*(b1-a1)+q*0.3,.35)
add(sweep(400,900,.4,4)*.5,a2+0.5*(b2-a2),.5)
for q in range(14): add(sweep(700+q*30,700+q*30,.05,40),a3+q*(b3-a3)/15,.2)
add(sweep(200,900,.6,3)*.5,a3+0.9*(b3-a3),.5)
"""
OUT=A+NEW1+C+"\n"+NEW2+AU+SFX+TAIL
open('film_mcf3.py','w').write(OUT)
print('film_mcf3.py generated',len(OUT))
