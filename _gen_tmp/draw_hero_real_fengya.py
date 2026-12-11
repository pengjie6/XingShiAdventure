# -*- coding: utf-8 -*-
"""Redraw the ACTUAL hero sprites used by the game:
  - Resources/heroes/UI_hero01.png  (home-screen standing hero, the one in the user's screenshot)
  - Sprites/knight01..06.png        (side-view charging combat frames)
  - hero00_* (already done by draw_hero_fengya.py) left as-is
Unified identity: 云影御风者 — deep dai-qing cloud cloak, jade wind crest,
flowing mist scarf, jade blade + cloud shield. NO black thick eyebrows,
NO grey knight helmet, NO white feather. Keeps exact original frame sizes.
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")
HERO=os.path.join(ROOT,"Assets","Resources","heroes")

CLOTH=(52,102,134); CLOTH_D=(28,60,88); CLOTH_L=(102,158,184)
MIST=(222,242,246); JADE=(112,206,194); JADE_L=(176,234,220)
SKIN=(244,208,172); HAIR=(34,52,72); INK=(20,40,60); SHIELD=(120,176,198)
S=4
def sc(v):return int(v*S)

def outline(im,color=INK,w=2):
    al=im.split()[3]; grow=al.filter(ImageFilter.MaxFilter(w*2+1))
    o=Image.new("RGBA",im.size,color+(255,)); o.putalpha(grow); o.alpha_composite(im)
    return o

def draw_front(w,h,expr="idle"):
    """Front-facing cloud-shadow wind-rider holding blade + round shield."""
    im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=w*S//2
    # wind ribbons behind
    for k,(off,col) in enumerate([(0,JADE),(sc(8),JADE_L),(sc(16),MIST)]):
        pts=[(cx+sc(10)+int(t*0.5*S), int(h*S*0.42+off)+int(math.sin(t*0.09+k)*sc(7)-t*0.05*S)) for t in range(0,101,4)]
        d.line(pts,fill=col+(170,),width=sc(4),joint="curve")
    # cloud wisp at feet
    d.ellipse([cx-sc(30),int(h*S*0.90),cx+sc(30),int(h*S*0.98)],fill=CLOTH_D+(150,))
    # cloak
    d.polygon([(cx-sc(20),int(h*S*0.34)),(cx+sc(20),int(h*S*0.34)),
               (cx+sc(30),int(h*S*0.80)),(cx+sc(10),int(h*S*0.86)),
               (cx-sc(12),int(h*S*0.85)),(cx-sc(31),int(h*S*0.79))],fill=CLOTH_D+(255,))
    d.line([cx-sc(28),int(h*S*0.78),cx+sc(28),int(h*S*0.80)],fill=MIST+(210,),width=sc(3))
    # body
    d.rounded_rectangle([cx-sc(19),int(h*S*0.40),cx+sc(19),int(h*S*0.70)],radius=sc(8),fill=CLOTH+(255,))
    # diagonal mist sash
    d.line([(cx-sc(14),int(h*S*0.43)),(cx+sc(12),int(h*S*0.60))],fill=MIST+(230,),width=sc(5))
    # head
    hy=int(h*S*0.24)
    d.ellipse([cx-sc(26),hy-sc(26),cx+sc(26),hy+sc(26)],fill=SKIN+(255,))
    # soft hood arc (not helmet)
    d.arc([cx-sc(29),hy-sc(29),cx+sc(29),hy+sc(29)],start=185,end=355,fill=CLOTH+(255,),width=sc(5))
    # soft rounded bangs (no M-shaped thick-brow look)
    d.pieslice([cx-sc(19),hy-sc(19),cx+sc(19),hy+sc(9)],180,360,fill=CLOTH_D+(255,))
    d.arc([cx-sc(19),hy-sc(19),cx+sc(19),hy+sc(9)],180,360,fill=CLOTH_D+(255,),width=sc(3))
    # two small jade cloud-tip curls in the fringe
    for s in (-1,1):
        d.arc([cx+s*sc(10)-sc(5),hy-sc(16),cx+s*sc(10)+sc(5),hy-sc(6)],200,520,fill=JADE+(255,),width=sc(2))
    # jade wind crest (curls up, replaces white feather)
    d.arc([cx+sc(6),hy-sc(40),cx+sc(30),hy-sc(14)],start=200,end=520,fill=JADE+(255,),width=sc(5))
    d.polygon([(cx+sc(18),hy-sc(34)),(cx+sc(28),hy-sc(46)),(cx+sc(30),hy-sc(30))],fill=JADE_L+(255,))
    # face — gentle eyes, no black thick brows
    if expr=="happy":
        d.arc([cx-sc(12),hy-sc(3),cx-sc(3),hy+sc(7)],start=190,end=350,fill=INK+(255,),width=sc(3))
        d.arc([cx+sc(3),hy-sc(3),cx+sc(12),hy+sc(7)],start=190,end=350,fill=INK+(255,),width=sc(3))
        d.arc([cx-sc(6),hy+sc(7),cx+sc(6),hy+sc(15)],start=0,end=180,fill=INK+(255,),width=sc(2))
    else:
        for s in (-1,1):
            ex=cx+s*sc(10)
            d.ellipse([ex-sc(4),hy-sc(2),ex+sc(4),hy+sc(6)],fill=INK+(255,))
            d.ellipse([ex-sc(3),hy-sc(1),ex,hy+sc(2)],fill=(255,255,255,255))
        d.arc([cx-sc(4),hy+sc(8),cx+sc(4),hy+sc(13)],start=10,end=170,fill=INK+(255,),width=sc(2))
    # mist scarf at neck
    d.polygon([(cx-sc(18),int(h*S*0.36)),(cx+sc(18),int(h*S*0.36)),
               (cx+sc(14),int(h*S*0.42)),(cx-sc(14),int(h*S*0.42))],fill=JADE+(255,))
    d.polygon([(cx-sc(16),int(h*S*0.37)),(cx-sc(40),int(h*S*0.32)),
               (cx-sc(50),int(h*S*0.38)),(cx-sc(38),int(h*S*0.43))],fill=MIST+(230,))
    # jade blade in one hand
    d.line([(cx+sc(26),int(h*S*0.66)),(cx+sc(28),int(h*S*0.30))],fill=MIST+(255,),width=sc(4))
    d.polygon([(cx+sc(24),int(h*S*0.34)),(cx+sc(28),int(h*S*0.24)),(cx+sc(32),int(h*S*0.34))],fill=JADE_L+(255,))
    # round cloud shield in other hand
    sx=cx-sc(28); sy=int(h*S*0.56)
    d.ellipse([sx-sc(20),sy-sc(24),sx+sc(20),sy+sc(24)],fill=SHIELD+(255,))
    d.ellipse([sx-sc(20),sy-sc(24),sx+sc(20),sy+sc(24)],outline=JADE+(255,),width=sc(3))
    d.arc([sx-sc(12),sy-sc(16),sx+sc(12),sy+sc(16)],start=210,end=510,fill=MIST+(255,),width=sc(3))
    # legs
    d.rounded_rectangle([cx-sc(13),int(h*S*0.68),cx-sc(2),int(h*S*0.88)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx+sc(2),int(h*S*0.68),cx+sc(13),int(h*S*0.88)],radius=sc(4),fill=CLOTH_D+(255,))
    return outline(im.resize((w,h),Image.LANCZOS),INK,2)

def draw_side(w,h,frame):
    """Side-view charging wind-rider with round shield + jade spear.
    frame 1..6 vary crouch/lean/spear thrust slightly for animation."""
    im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=int(w*S*0.40); hy=int(h*S*0.30)
    lean=[0,sc(4),sc(8),sc(6),sc(2),sc(-2)][frame-1]
    # wind ribbons trailing left
    for k,(off,col) in enumerate([(0,JADE),(sc(9),JADE_L)]):
        pts=[(cx-int(t*0.6*S),hy+off+int(math.sin(t*0.08+k)*sc(8)-t*0.04*S)) for t in range(0,101,4)]
        d.line(pts,fill=col+(170,),width=sc(5),joint="curve")
    # cloak behind
    d.polygon([(cx-sc(4),hy),(cx+sc(20),hy),(cx+sc(26),int(h*S*0.62)),
               (cx-sc(14-lean//S),int(h*S*0.72)),(cx-sc(30),int(h*S*0.55))],fill=CLOTH_D+(255,))
    # body (side)
    d.rounded_rectangle([cx-sc(6),hy+sc(8),cx+sc(20),int(h*S*0.60)],radius=sc(8),fill=CLOTH+(255,))
    # head side
    d.ellipse([cx-sc(10),hy-sc(20),cx+sc(18),hy+sc(14)],fill=SKIN+(255,))
    d.arc([cx-sc(12),hy-sc(22),cx+sc(20),hy+sc(16)],start=180,end=350,fill=CLOTH+(255,),width=sc(5))
    # jade wind crest curling back
    d.arc([cx-sc(24),hy-sc(34),cx+sc(2),hy-sc(8)],start=200,end=520,fill=JADE+(255,),width=sc(5))
    # face: single gentle eye, no brow
    d.ellipse([cx+sc(6),hy-sc(4),cx+sc(11),hy+sc(2)],fill=INK+(255,))
    # mist scarf trailing
    d.polygon([(cx-sc(8),hy+sc(10)),(cx-sc(34-lean//S),hy+sc(4)),
               (cx-sc(44-lean//S),hy+sc(12)),(cx-sc(30),hy+sc(18))],fill=MIST+(230,))
    # round shield front
    sx=cx+sc(12); sy=int(h*S*0.50)
    d.ellipse([sx-sc(4),sy-sc(30),sx+sc(44),sy+sc(20)],fill=SHIELD+(255,))
    d.ellipse([sx-sc(4),sy-sc(30),sx+sc(44),sy+sc(20)],outline=JADE+(255,),width=sc(3))
    d.arc([sx+sc(6),sy-sc(22),sx+sc(34),sy+sc(10)],start=210,end=510,fill=MIST+(255,),width=sc(3))
    # jade spear thrust forward (length varies by frame)
    spear_len=[sc(60),sc(72),sc(86),sc(80),sc(68),sc(56)][frame-1]
    d.line([(cx+sc(16),sy-sc(6)),(cx+sc(16)+spear_len,sy-sc(14))],fill=MIST+(255,),width=sc(4))
    d.polygon([(cx+sc(16)+spear_len-sc(2),sy-sc(18)),
               (cx+sc(16)+spear_len+sc(16),sy-sc(14)),
               (cx+sc(16)+spear_len-sc(2),sy-sc(9))],fill=JADE_L+(255,))
    # legs / crouch
    d.rounded_rectangle([cx-sc(6),int(h*S*0.58),cx+sc(6),int(h*S*0.82)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx+sc(8),int(h*S*0.58),cx+sc(20),int(h*S*0.80-lean)],radius=sc(4),fill=CLOTH_D+(255,))
    # cloud at feet
    d.ellipse([cx-sc(20),int(h*S*0.84),cx+sc(34),int(h*S*0.92)],fill=CLOTH_D+(150,))
    return outline(im.resize((w,h),Image.LANCZOS),INK,2)

def main():
    # UI_hero01 — the actual home-screen hero
    p=os.path.join(HERO,"UI_hero01.png")
    w,h=Image.open(p).size
    draw_front(w,h,"idle").save(p); print("redrawn UI_hero01",(w,h))
    # also refresh UI_hero00 family to same identity
    for name,expr in [("UI_hero00.png","idle"),("UI_hero00_happy.png","happy")]:
        p=os.path.join(HERO,name); w,h=Image.open(p).size
        draw_front(w,h,expr).save(p); print("redrawn",name)
    # knight combat frames
    for i in range(1,7):
        p=os.path.join(SP,"knight%02d.png"%i)
        if not os.path.exists(p): continue
        w,h=Image.open(p).size
        draw_side(w,h,i).save(p); print("redrawn knight%02d"%i,(w,h))

if __name__=="__main__": main()
