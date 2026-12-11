# -*- coding: utf-8 -*-
"""Redraw the mushroom monster family into 云影灵 — a floating cloud-shadow
wisp spirit: puffy cloud body, big lively eyes, swirling wind crest, trailing
mist tail. NO mushroom cap / dots. Keeps exact original frame sizes so Unity
animation & hitboxes stay valid. All frames derive from one base => consistent.

Covers the frames actually rendered in-game:
  Assets/Sprites/mushroom_* / toxic_mushroom_*  (battle sprites)
  Assets/Resources/monsters/mushroom.png / mushroomToxic.png  (UI portraits)
"""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")
RM=os.path.join(ROOT,"Assets","Resources","monsters")

# palette — cloud-shadow spirit: misty white body, deep teal underside, jade eyes
MIST=(238,248,250); CLOUD=(208,234,240); CLOUD_D=(150,198,214)
TEAL=(58,120,150); TEAL_D=(32,72,102); JADE=(104,200,188); JADE_L=(168,230,216)
INK=(22,46,68); POISON=(164,120,210); POISON_L=(206,178,238)
S=4
def sc(v): return int(v*S)

def draw_wisp(w,h,expr="idle",toxic=False,pose="idle"):
    """Draw one cloud-shadow wisp at target size. pose affects silhouette stretch."""
    im=Image.new("RGBA",(w*S,h*S),(0,0,0,0))
    d=ImageDraw.Draw(im)
    cx=w*S//2
    body_col=(POISON_L,POISON) if toxic else (CLOUD,CLOUD_D)
    accent=POISON if toxic else JADE

    # pose-dependent body box (stretched / compressed for attack/hit/jump)
    scale_map={
        "idle":(1.00,1.00),"attack":(1.12,0.92),"hit":(0.90,1.10),
        "jump":(0.94,1.18),"dead":(1.15,0.55),
    }
    sx,sy=scale_map.get(pose,(1.0,1.0))
    bw=int(w*S*0.40*sx); bh=int(h*S*0.34*sy)
    byc=int(h*S*0.62)

    # ---- trailing mist tail (below body) ----
    for k,(ox,wid) in enumerate([(-0.10,0.16),(0.06,0.13)]):
        tx=cx+int(w*S*ox)
        pts=[]
        for t in range(0,101,5):
            px=tx+int(math.sin(t*0.08+k)*w*S*0.05)
            py=byc+bh+int(t/100*h*S*0.16)
            pts.append((int(px),int(py)))
        d.line(pts,fill=body_col[0]+(140,),width=int(w*S*wid*0.35),joint="curve")

    # ---- puffy cloud body: overlapping circles (no cap!) ----
    blobs=[(-0.30,0.02,0.20),(0.30,0.02,0.20),(0.00,-0.10,0.26),
           (-0.16,-0.18,0.18),(0.16,-0.18,0.18),(0.00,0.10,0.24)]
    for i,(ox,oy,r) in enumerate(blobs):
        px=cx+int(ox*bw*2); py=byc+int(oy*bh)
        rr=int(r*bw*2)
        d.ellipse([px-rr,py-rr,px+rr,py+rr],fill=(body_col[0] if i%2==0 else body_col[1])+(255,))

    # body outline (soft dark edge)
    core=d  # circles already drawn; add a thin base shade crescent at bottom
    d.arc([cx-bw,byc-bh,cx+bw,byc+bh],start=10,end=170,fill=TEAL_D+(200,),width=sc(3))

    # ---- swirling wind crest on top (replaces mushroom stem top) ----
    topy=byc-bh-sc(6)
    for k,(ox,rad,col) in enumerate([(-0.12,sc(11),accent),(0.10,sc(9),JADE_L if not toxic else POISON_L)]):
        px=cx+int(ox*bw*2)
        d.arc([px-rad,topy-rad,px+rad,topy+rad],start=200,end=520,fill=col+(255,),width=sc(4))
    # little leaf/wisp tip
    d.polygon([(cx+sc(4),topy-sc(6)),(cx+sc(16),topy-sc(20)),(cx+sc(20),topy-sc(6))],
              fill=(JADE_L if not toxic else POISON_L)+(255,))

    # ---- eyes & expression ----
    ey=byc+sc(2)
    if expr=="hurt":
        d.line([cx-sc(20),ey-sc(4),cx-sc(6),ey+sc(2)],fill=INK+(255,),width=sc(4))
        d.line([cx+sc(6),ey+sc(2),cx+sc(20),ey-sc(4)],fill=INK+(255,),width=sc(4))
        d.ellipse([cx-sc(5),ey+sc(12),cx+sc(5),ey+sc(20)],fill=INK+(255,))
    elif expr=="happy":
        d.arc([cx-sc(18),ey-sc(2),cx-sc(6),ey+sc(10)],start=190,end=350,fill=INK+(255,),width=sc(4))
        d.arc([cx+sc(6),ey-sc(2),cx+sc(18),ey+sc(10)],start=190,end=350,fill=INK+(255,),width=sc(4))
        d.arc([cx-sc(8),ey+sc(8),cx+sc(8),ey+sc(20)],start=0,end=180,fill=INK+(255,),width=sc(3))
    else:
        # big bright eyes
        for s in (-1,1):
            ex=cx+s*sc(13)
            d.ellipse([ex-sc(9),ey-sc(10),ex+sc(9),ey+sc(10)],fill=(255,255,255,255))
            d.ellipse([ex-sc(6),ey-sc(6),ex+sc(6),ey+sc(8)],fill=INK+(255,))
            d.ellipse([ex-sc(4),ey-sc(5),ex-sc(1),ey-sc(2)],fill=(255,255,255,255))
        # small smile
        d.arc([cx-sc(7),ey+sc(10),cx+sc(7),ey+sc(20)],start=10,end=170,fill=INK+(255,),width=sc(3))
    # rosy/cloud cheeks
    for s in (-1,1):
        ex=cx+s*sc(24)
        d.ellipse([ex-sc(6),ey+sc(6),ex+sc(6),ey+sc(13)],fill=(accent+(90,)) if not toxic else (POISON_L+(120,)))

    # outline pass
    al=im.split()[3]
    grow=al.filter(ImageFilter.MaxFilter(sc(1)*2+1))
    o=Image.new("RGBA",im.size,TEAL_D+(255,)); o.putalpha(grow)
    o.alpha_composite(im)
    return o.resize((w,h),Image.LANCZOS)

import math

def redraw(path,expr="idle",toxic=False,pose="idle"):
    if not os.path.exists(path): return False
    w,h=Image.open(path).size
    draw_wisp(w,h,expr,toxic,pose).save(path)
    return True

def main():
    n=0
    # normal mushroom battle frames
    jobs={
      "mushroom_idle.png":("idle",False,"idle"),
      "mushroom_attack01.png":("idle",False,"attack"),
      "mushroom_attack02.png":("idle",False,"attack"),
      "mushroom_hit01.png":("hurt",False,"hit"),
      "mushroom_hit02.png":("hurt",False,"hit"),
      "toxic_mushroom_idle.png":("idle",True,"idle"),
      "toxic_mushroom_attack.png":("idle",True,"attack"),
      "toxic_mushroom_hit01.png":("hurt",True,"hit"),
      "toxic_mushroom_hit02.png":("hurt",True,"hit"),
      "toxic_mushroom_jump.png":("idle",True,"jump"),
    }
    for name,(expr,toxic,pose) in jobs.items():
        if redraw(os.path.join(SP,name),expr,toxic,pose): n+=1
    # UI portraits
    for name,toxic in [("mushroom.png",False),("mushroomToxic.png",True)]:
        if redraw(os.path.join(RM,name),"idle",toxic,"idle"): n+=1
    print("cloud-wisp frames redrawn:",n)

if __name__=="__main__": main()
