T=open('film_mcf.py').read()
A=T[:T.index("PK={")]
A=A.replace("; rev=np.load(f'rev_{EP}.npy')","").replace("EP=os.environ.get('EP','mc_facts1')","EP=os.environ.get('EP','town_space1')")
C=T[T.index("WORDS=[]"):T.index("def frame(t):")]
AU=T[T.index("n=int(END*SR); mix=np.zeros(n,np.float32)"):T.index("a1,b1=seg(1)")]
TAIL=T[T.index("def music():"):]
NEW1=r"""
from env import town, house, sky_for, post, glows
def billboard(im,sc,p,text,size=60,col=(255,255,255)):
    q=sc.cam.proj(p)
    if q[2]<1: return
    d=ImageDraw.Draw(im,'RGBA'); f=font(size); tw=d.textlength(text,font=f)
    d.text((q[0]-tw/2,q[1]-size/2),text,font=f,fill=col+(255,),stroke_width=8,stroke_fill=(0,0,0,255))
PALN=[(220,60,70),(60,190,120),(240,150,40),(150,90,220),(60,170,220),(230,100,170),(200,200,70),(120,120,130)]
def city(sc,t):
    town(sc,t); k=20
    for z in (8,18,28,38,48,58):
        for sx,x in ((-1,-24),(1,24),(-1,-36.5),(1,36.5)): house(sc,x,z,sx,k); k+=1
    sc.flat([(-48,1.12,62),(48,1.12,62),(48,1.12,70),(-48,1.12,70)],(98,94,94),1.6)
    sc.ell((0,1.05,38),(5.9,0.5,5.9),(150,145,140),None,(24,6),0.1)
    sc.ell((0,1.5,38),(5.2,0.3,5.2),(60,140,230),None,(24,6),0.35)
def crowd_ring(sc,t,cx,cz,rad,n=8):
    for q in range(n):
        a=q/n*6.283+0.3; x=cx+rad*math.cos(a); z=cz+rad*math.sin(a)
        yaw=math.atan2(-math.cos(a),-math.sin(a))
        person(sc,(x,1.1,z),yaw=yaw+0.2*math.sin(t*1.3+q),s=0.85,shirt=PALN[q%8],pants=(60,60,80),skin=((232,178,130),(200,140,100),(250,205,170),(160,110,80))[q%4],hair=(40,30,25),emo=0.3,blink=1.0 if ((t*1.1+q*.37)%2.6)<.12 else 0.0,look=(math.sin(t+q),0.5))
def guide(sc,pos,yaw,arms,t):
    person(sc,pos,yaw=yaw,arms=arms,s=0.95,cap=(210,40,40),emo=0.5,open_=0.3+0.2*math.sin(t*6),blink=1.0 if (t%2.4)<.12 else 0.0,tilt=0.05*math.sin(t*2))
def sph(sc,c,r,col,rim=0.2,seg=(26,18)): sc.ell(c,(r,r,r),col,None,seg,rim)
def build(t):
    i=max(j for j in range(NS) if t>=seg(j)[0]-1e-6); a,b=seg(i); u=clamp((t-a)/(b-a)); info={}
    if i==0: cam=Cam((-30+16*u,30-8*u,-14),(0,6,44)); gp=(-4,1.1,16); gy=0.3; ga=0.9
    elif i==1: cam=Cam((0,3.2,8),(-5,17,62)); gp=(-2.5,1.1,15); gy=0.0; ga=1.0; info['f1']=u
    elif i==2: cam=Cam((7,5,8),(10,13,66)); gp=(-1.5,1.1,17); gy=0.5; ga=0.9; info['f2']=u
    elif i==3:
        ang=-0.8+1.6*u; cam=Cam((13*math.sin(ang),6.5,38-13*math.cos(ang)),(0,3.2,38)); gp=(-9,1.1,33); gy=1.0; ga=0.5; info['f3']=u
    else: cam=Cam((26-52*u,24-4*u,-6),(0,8,42)); gp=(-3,1.1,18); gy=0.2; ga=1.0; info['end']=u
    sc=Scene(cam); city(sc,t)
    if i in (1,2): sc2=None
    guide(sc,gp,gy,ga,t)
    return sc,i,u,info
def exhibit(sc,t,i,u,info):
    if i in (0,1,2,3): crowd_ring(sc,t,0,38,8.2,8 if i==3 else 5)
    if i==0:
        sph(sc,(-30,40,90),9,(230,170,90)); sph(sc,(40,34,100),7,(255,245,180),0.0); sph(sc,(8,30,95),6,(215,190,140)); sc.glows.append(((40,34,100),55,(255,220,140)))
    if 'f1' in info:
        sph(sc,(-9,34,82),16,(230,170,90)); sph(sc,(-9,34,82),16.2,(250,200,120),0.6,(26,6))
    if 'f2' in info:
        uu=info['f2']; sc.glows.append(((52,30,112),60,(255,225,150))); sph(sc,(52,30,112),12,(255,246,185),0.0)
        s=clamp(uu/0.92); P=np.array((52,30,112.0)); Q=np.array((1.5,7.5,13.0))
        for q in range(10):
            ss=clamp(s-q*0.012); p=P+(Q-P)*ss; sph(sc,tuple(p),max(0.12,0.9-0.07*q),(255,245,200),0.0,(10,8))
        sc.glows.append((tuple(P+(Q-P)*s),9,(255,240,170)))
    if 'f3' in info:
        uu=info['f3']; y=4.6+0.35*math.sin(t*2.2)
        sph(sc,(0,y,38),2.7,(222,196,140)); sc.ell((0,y,38),(5.2,0.1,5.2),(206,176,120),Rx(0.38)@Rz(0.2),(34,4),0.2); sc.ell((0,y,38),(4.1,0.12,4.1),(236,212,160),Rx(0.38)@Rz(0.2),(34,4),0.2)
        for q in range(6):
            r_=random.Random(q); ph=(t*1.2+q*0.7)%2.0; sph(sc,(r_.uniform(-3,3),1.7+ph*1.2,38+r_.uniform(-3,3)),0.25*(1-ph/2.0),(200,235,255),0.0,(8,6))
    if 'end' in info:
        for x,col in ((-14,(230,170,90)),(0,(255,245,180)),(14,(222,196,140))): sph(sc,(x,24+math.sin(t*2+x),44),3.4,col,0.2)
def overlays(im,sc,t,i,u,info):
    d=ImageDraw.Draw(im,'RGBA')
    def bar(y,label,val,mx,col,uu):
        f=font(40); d.text((60,y-6),label,font=f,fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
        w=int(520*val/mx*ease(uu)); d.rounded_rectangle([60,y+52,60+max(w,8),y+92],radius=16,fill=col+(255,),outline=(0,0,0,255),width=4)
        d.text((60+max(w,8)+14,y+50),f"{int(val*ease(uu))}",font=font(40),fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if 'f1' in info:
        uu=clamp(info['f1']*1.6); bar(190,"VENUS: 1 DAY (days)",243,243,(240,150,40),uu); bar(330,"VENUS: 1 YEAR (days)",225,243,(90,170,255),clamp(uu-0.25)*1.3)
    if 'f2' in info:
        uu=info['f2']; s=clamp(uu/0.92); secs=int(500*s); f=font(84); s_=f"{secs//60:02d}:{secs%60:02d}"; tw=d.textlength(s_,font=f)
        d.rounded_rectangle([(W-tw)/2-30,180,(W+tw)/2+30,290],radius=22,fill=(0,0,0,170)); d.text(((W-tw)/2,190),s_,font=f,fill=(255,230,80,255))
        d2=font(36); s2="SUNLIGHT TRAVEL TIME"; tw2=d.textlength(s2,font=d2); d.text(((W-tw2)/2,305),s2,font=d2,fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if 'f3' in info:
        uu=clamp(info['f3']*1.5); bar(190,"WATER DENSITY",1.00,1.0,(70,150,240),1.0); 
        w=int(520*0.687*ease(uu)); f=font(40); d.text((60,330),"SATURN DENSITY",font=f,fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255)); d.rounded_rectangle([60,388,60+max(w,8),428],radius=16,fill=(222,196,140,255),outline=(0,0,0,255),width=4); d.text((60+max(w,8)+14,386),"0.69",font=font(40),fill=(255,255,255,255),stroke_width=5,stroke_fill=(0,0,0,255))
    if 'end' in info:
        for n_,x in (("1",-14),("2",0),("3",14)): billboard(im,sc,(x,30+math.sin(t*2+x),44),n_,120,(255,230,60))
    tags={0:"SPACE FACTS",1:"FACT 1/3",2:"FACT 2/3",3:"FACT 3/3",4:"YOUR TURN"}
    txt=tags.get(i,""); f=font(44); tw=d.textlength(txt,font=f)
    d.rounded_rectangle([W-tw-60,60,W-24,130],radius=16,fill=(0,0,0,150)); d.text((W-tw-42,66),txt,font=f,fill=(255,255,255,255))
"""
NEW2=r"""
EMPH.update({'venus','day','year','sunlight','eight','minutes','saturn','water','float','space','facts','three','one','two'})
def frame(t):
    sc,i,u,info=build(t); exhibit(sc,t,i,u,info)
    im=sc.render(sky_for('town',sc.cam)); glows(im,sc); im=post(im,'town'); overlays(im,sc,t,i,u,info); word_cap(im,t); return im
"""
SFX=r"""a1,b1=seg(1); a2,b2=seg(2); a3,b3=seg(3)
add(sweep(110,160,1.6,0.8)*.6,a1+0.05,.4)
for q in range(12): add(tick() if 'tick' in globals() else sweep(900,900,.04,40),a2+q*(b2-a2)*0.9/12,.2)
add(sweep(200,1400,(b2-a2)*0.85,0.6)*.35,a2+0.05,.4)
add(noise(0.8,18,lambda tt:np.exp(-tt*3)*np.clip(tt/0.05,0,1)),a3+0.3*(b3-a3),.6); add(sweep(500,300,.5,5)*.4,a3+0.3*(b3-a3),.4)
"""
OUT=A+NEW1+C+"\n"+NEW2+AU+SFX+TAIL
open('film_town.py','w').write(OUT)
print('film_town.py generated',len(OUT))
