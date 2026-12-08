import numpy as np, random, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,24
FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
def font(sz):
    try: return ImageFont.truetype(FB,sz)
    except OSError: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
def caption(im,text,y,t0,t1,t,color=(255,230,40),size=66,sw=8):
    if not (t0<=t<t1): return
    al=int(255*min((t-t0)/0.25,1)*min((t1-t)/0.25,1))
    ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    pop=1+0.12*max(0,1-(t-t0)/0.3)
    lines=text.split('\n'); sz=int(size*pop)
    f=font(sz)
    while max(d.textlength(l,font=f) for l in lines)>W-50: sz-=2; f=font(sz)
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=f)
        d.text(((W-tw)/2,y+i*(sz+14)),l,font=f,fill=color+(al,),stroke_width=sw,stroke_fill=(0,0,0,al))
    im.alpha_composite(ov)
