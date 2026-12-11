# -*- coding: utf-8 -*-
"""Redraw the three highlighted weapons (sword=weapon01, hammer=weapon02,
bow=weapon03) into 风崖云影 models — while KEEPING the original cute face,
orientation and exact pixel sizes so Unity UI/animation stay valid.

  sword : jade cloud-blade with misty glow + cloud-wing guard
  hammer: floating-cliff stone mallet with jade runes
  bow   : wind-curl bow with jade string and cloud-feather arrow

Each weapon family derives all its variants (main, b, UI, UI_broken) from one
base drawing => consistent look. target-shape / Shape (attack FX) are recolored
only (they are silhouettes/trails, not the weapon model).
"""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
W=os.path.join(ROOT,"Assets","Resources","weapons")

# cloud-shadow palette
DAI=(46,102,138); DAI_D=(24,60,90); DAI_L=(96,158,186)
JADE=(104,208,190); JADE_L=(176,236,220)
MIST=(232,246,250); SILVER=(206,230,238)
INK=(18,40,62); GOLD=(220,194,124); BLUSH=(236,164,168)
S=5
def sc(v): return int(v*S)

def _outline(im,color=INK,w=2):
    al=im.split()[3]
    grow=al.filter(ImageFilter.MaxFilter(w*2+1))
    o=Image.new("RGBA",im.size,color+(255,)); o.putalpha(grow); o.alpha_composite(im)
    return o

def _face(d,cx,cy,scale=1.0,happy=False,hurt=False):
    """cute eyes + blush, matching the original weapon mascots"""
    r=int(sc(5)*scale)
    if hurt:
        d.line([cx-sc(7),cy,cx-sc(2),cy+sc(3)],fill=INK+(255,),width=max(2,int(sc(2)*scale)))
        d.line([cx+sc(2),cy+sc(3),cx+sc(7),cy],fill=INK+(255,),width=max(2,int(sc(2)*scale)))
    else:
        for s in (-1,1):
            ex=cx+s*int(sc(9)*scale)
            d.ellipse([ex-r,cy-r,ex+r,cy+r],fill=INK+(255,))
            d.ellipse([ex-r+sc(2),cy-r+sc(2),ex-r+sc(4),cy-r+sc(4)],fill=(255,255,255,255))
    for s in (-1,1):
        bx=cx+s*int(sc(18)*scale)
        d.ellipse([bx-r,cy+int(sc(7)*scale)-r//2,bx+r,cy+int(sc(7)*scale)+r//2],fill=BLUSH+(200,))

def draw_sword(w,h,mode="main"):
    """Jade cloud-blade sword pointing UP, cute face near guard."""
    im=Image.new("RGBA",(int(w*S),int(h*S)),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=int(w*S*0.5)
    def X(v):return int(v*S)
    top=int(h*S*0.05); bot=int(h*S*0.95)
    # blade: tall narrow jade crystal with misty highlight
    bw=X(16)
    d.polygon([(cx,top),(cx+bw,top+int(h*S*0.18)),(cx+bw*0.7,int(h*S*0.62)),
               (cx-bw*0.7,int(h*S*0.62)),(cx-bw,top+int(h*S*0.18))],fill=JADE_L+(255,))
    d.polygon([(cx,top),(cx,top+int(h*S*0.6)),(cx-bw*0.7,int(h*S*0.62)),
               (cx-bw,top+int(h*S*0.18))],fill=JADE+(255,))
    d.line([(cx,top+int(h*S*0.04)),(cx,top+int(h*S*0.58))],fill=MIST+(255,),width=X(2))
    # cloud-wing guard
    gy=int(h*S*0.63)
    for s in (-1,1):
        d.polygon([(cx+s*X(4),gy),(cx+s*X(22),gy-X(6)),(cx+s*X(26),gy+X(4)),
                   (cx+s*X(12),gy+X(8)),(cx+s*X(4),gy+X(6))],fill=DAI_L+(255,))
    d.ellipse([cx-X(7),gy-X(6),cx+X(7),gy+X(10)],fill=GOLD+(255,))
    # grip
    d.rounded_rectangle([cx-X(6),gy+X(8),cx+X(6),int(h*S*0.88)],radius=X(3),fill=DAI_D+(255,))
    d.line([(cx-X(6),gy+X(16)),(cx+X(6),gy+X(16))],fill=JADE+(220,),width=X(2))
    # pommel cloud
    d.ellipse([cx-X(9),int(h*S*0.86),cx+X(9),int(h*S*0.94)],fill=MIST+(255,))
    # face on blade
    _face(d,cx,int(h*S*0.34),scale=1.0,hurt=("broken" in mode))
    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

def draw_hammer(w,h,mode="main"):
    """Cloud-cliff stone mallet, head up, cute face."""
    im=Image.new("RGBA",(int(w*S),int(h*S)),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=int(w*S*0.5)
    def X(v):return int(v*S)
    hy=int(h*S*0.34)
    # handle
    d.rounded_rectangle([cx-X(7),hy,cx+X(7),int(h*S*0.92)],radius=X(3),fill=DAI_D+(255,))
    d.line([(cx-X(4),hy+X(20)),(cx-X(4),int(h*S*0.88))],fill=DAI_L+(255,),width=X(2))
    # mallet head: floating cliff stone block
    hw=int(w*S*0.36); hh=int(h*S*0.20)
    d.polygon([(cx-hw,hy-hh),(cx+hw,hy-hh),(cx+hw+X(6),hy+X(4)),
               (cx+hw-X(4),hy+hh),(cx-hw+X(4),hy+hh),(cx-hw-X(6),hy+X(4))],fill=DAI+(255,))
    d.polygon([(cx-hw,hy-hh),(cx,hy-hh),(cx,hy+hh),(cx-hw+X(4),hy+hh),(cx-hw-X(6),hy+X(4))],fill=DAI_L+(255,))
    # jade rune + cloud motifs on head
    d.line([(cx,hy-hh+X(6)),(cx,hy+hh-X(6))],fill=JADE+(230,),width=X(3))
    for s in (-1,1):
        d.arc([cx+s*X(12)-X(6),hy-X(8),cx+s*X(12)+X(6),hy+X(4)],start=200,end=520,fill=JADE_L+(255,),width=X(3))
    # face
    _face(d,cx,hy,scale=1.0,hurt=("broken" in mode))
    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

def draw_bow(w,h,mode="main"):
    """Wind-curl bow, vertical, cute face, cloud-feather arrow."""
    im=Image.new("RGBA",(int(w*S),int(h*S)),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=int(w*S*0.5)
    def X(v):return int(v*S)
    top=int(h*S*0.08); bot=int(h*S*0.92); mid=(top+bot)//2
    # bow limbs: two wind curls (upper + lower), bowed to the left
    d.arc([cx-X(30),top-X(10),cx+X(24),mid+int(h*S*0.10)],start=200,end=20,fill=DAI_L+(255,),width=X(9))
    d.arc([cx-X(30),mid-int(h*S*0.10),cx+X(24),bot+X(10)],start=340,end=160,fill=DAI_L+(255,),width=X(9))
    # curl tips (cloud spirals)
    for ty,start in [(top,200),(bot,20)]:
        d.arc([cx+X(4)-X(12),ty-X(12),cx+X(4)+X(12),ty+X(12)],start=start,end=start+300,fill=JADE+(255,),width=X(5))
    # bowstring (wind line)
    d.line([(cx+X(18),top+X(10)),(cx-X(14),mid),(cx+X(18),bot-X(10))],fill=MIST+(255,),width=X(3))
    # arrow: cloud-feather shaft pointing up
    d.line([(cx-X(14),mid),(cx-X(14),top-X(4))],fill=SILVER+(255,),width=X(4))
    d.polygon([(cx-X(14)-X(7),top+X(6)),(cx-X(14),top-X(8)),(cx-X(14)+X(7),top+X(6))],fill=JADE_L+(255,))
    d.polygon([(cx-X(14),mid),(cx-X(24),mid+int(h*S*0.06)),(cx-X(24),mid-int(h*S*0.06))],fill=MIST+(255,))
    # face on bow body
    _face(d,cx-X(2),mid,scale=1.0,hurt=("broken" in mode))
    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

def draw_bow_horizontal(w,h,mode="main"):
    """Horizontal wind bow for character-held animation (weapon03c/cb)."""
    im=Image.new("RGBA",(int(w*S),int(h*S)),(0,0,0,0)); d=ImageDraw.Draw(im)
    def X(v):return int(v*S)
    cy=int(h*S*0.5); lx=int(w*S*0.18); rx=int(w*S*0.84)
    # bow stave: vertical curl at right, arc bulging left
    d.arc([lx-X(6),cy-int(h*S*0.46),rx+X(6),cy+int(h*S*0.46)],start=285,end=75,fill=DAI_L+(255,),width=X(8))
    # curl tips top-right / bottom-right
    for ty in (cy-int(h*S*0.42),cy+int(h*S*0.42)):
        d.arc([rx-X(14),ty-X(11),rx+X(12),ty+X(11)],start=20,end=320,fill=JADE+(255,),width=X(5))
    # string (wind line) from tips to left-center
    d.line([(rx-X(4),cy-int(h*S*0.42)),(lx,cy),(rx-X(4),cy+int(h*S*0.42))],fill=MIST+(255,),width=X(3))
    # arrow pointing left, cloud-feather tail right
    d.line([(lx-X(8),cy),(rx+X(4),cy)],fill=SILVER+(255,),width=X(4))
    d.polygon([(lx-X(10),cy),(lx+X(2),cy-X(6)),(lx+X(2),cy+X(6))],fill=JADE_L+(255,))
    d.polygon([(rx+X(2),cy),(rx-X(6),cy-X(9)),(rx-X(6),cy+X(9))],fill=MIST+(255,))
    # face near center
    _face(d,int(w*S*0.52),cy,scale=0.85,hurt=("broken" in mode or "b" in mode))
    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

DRAWERS={"weapon01":draw_sword,"weapon02":draw_hammer,"weapon03":draw_bow}

def main():
    n=0
    for fam,drawer in DRAWERS.items():
        d=os.path.join(W,fam)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".png"): continue
            # only redraw the weapon MODEL variants; leave target-shape/Shape (FX) as recolor
            if "Shape" in f or "target-shape" in f: continue
            mode="broken" if ("broken" in f or f.endswith("cb.png")) else "main"
            if fam=="weapon03" and ("weapon03c" in f):
                drawer=draw_bow_horizontal
            else:
                drawer=DRAWERS[fam]
            p=os.path.join(d,f)
            w,h=Image.open(p).size
            drawer(w,h,mode).save(p)
            n+=1
            print("redrawn",fam,f,(w,h))
    print("weapon models redrawn:",n)

if __name__=="__main__": main()
