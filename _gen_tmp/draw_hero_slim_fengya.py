# -*- coding: utf-8 -*-
"""COMPLETE hero redesign — replace the stubby Q-version shield-knight silhouette
with a TALL, flowing 云影剑客 (cloud-shadow swordsman):
  - long loose hair + jade brow-band (no round helmet / no M-shaped brows)
  - slim tall robe whose hem dissolves into cloud wisps (NO short legs)
  - a long jade sword (NO round shield)
  - wind ribbons trailing, standing on a cloud puff
Applies to the sprites the game ACTUALLY loads (verified by GUID/Resources.Load):
  Resources/heroes/UI_hero00.png, UI_hero00_happy.png, UI_hero01.png
  Sprites/hero00_* (14 frames), Resources/UI/UI_reward_hero00.png
  Sprites/knight01..06.png (side-view combat; sword, no shield)
All original pixel sizes preserved. Big color blocks for legibility at ~95px.
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")
HERO=os.path.join(ROOT,"Assets","Resources","heroes")
RUI=os.path.join(ROOT,"Assets","Resources","UI")

# dai-qing cloud palette
ROBE=(44,96,130); ROBE_D=(24,58,88); ROBE_L=(92,156,184)
MIST=(226,244,248); MIST_D=(168,210,224)
JADE=(104,206,190); JADE_L=(176,236,222)
SKIN=(242,206,172); HAIR=(42,80,110); HAIR_L=(96,150,180)
INK=(16,38,60); SWORD=(232,246,248); GOLD=(214,190,120)
S=5
def sc(v): return int(v*S)

def _outline(im,color=INK,w=2):
    al=im.split()[3]
    grow=al.filter(ImageFilter.MaxFilter(w*2+1))
    o=Image.new("RGBA",im.size,color+(255,)); o.putalpha(grow)
    o.alpha_composite(im)
    return o

def draw_front(w,h,expr="idle",action="idle"):
    """Tall cloud-shadow swordsman, front view, drawn on a 100x132 design grid."""
    DW,DH=100.0,132.0
    im=Image.new("RGBA",(int(DW*S),int(DH*S)),(0,0,0,0))
    d=ImageDraw.Draw(im)
    cx=int(DW*S*0.5)
    def X(v): return int(v*S)
    def Y(v): return int(v*S)

    # action offsets
    lean = {"idle":0,"run":X(6),"attack":X(-4),"hit":X(8),"jump":0,"win":0,"death":X(10)}.get(action,0)
    dx = lean

    # ---- wind ribbons streaming to the right (behind) ----
    for k,(yoff,wid,col,phase) in enumerate([(46,X(5),JADE,0),(56,X(4),MIST,1.4),(66,X(3),JADE_L,2.7)]):
        pts=[]
        for t in range(0,101,3):
            px=cx+X(14)+int(t*0.62*S)
            py=Y(yoff)+int(math.sin(t*0.05+phase)*Y(5)-t*0.03*S)
            pts.append((int(px),int(py)))
        d.line(pts,fill=col+(150,),width=wid,joint="curve")

    # ---- cloud puff under feet (踏云, replaces legs/ground) ----
    for ox,r in [(-26,X(13)),(-8,X(16)),(12,X(15)),(28,X(11))]:
        d.ellipse([cx+dx+X(ox)-r,Y(120)-r,cx+dx+X(ox)+r,Y(120)+r],fill=MIST+(235,))
    d.arc([cx+dx-X(34),Y(116),cx+dx+X(34),Y(130)],start=15,end=165,fill=MIST_D+(220,),width=X(3))

    # ---- robe body: tall narrow trapezoid, hem dissolves into cloud ----
    top_y,sh_y=Y(40),Y(98)
    d.polygon([(cx+dx-X(13),top_y),(cx+dx+X(13),top_y),
               (cx+dx+X(19),sh_y),(cx+dx-X(19),sh_y)],fill=ROBE+(255,))
    # robe shading (one side darker)
    d.polygon([(cx+dx+X(4),top_y),(cx+dx+X(13),top_y),
               (cx+dx+X(19),sh_y),(cx+dx+X(9),sh_y)],fill=ROBE_D+(255,))
    # central jade placket
    d.line([(cx+dx,top_y),(cx+dx,sh_y)],fill=JADE+(200,),width=X(2))
    # waist sash
    d.polygon([(cx+dx-X(15),Y(70)),(cx+dx+X(15),Y(70)),
               (cx+dx+X(15),Y(77)),(cx+dx-X(15),Y(77))],fill=MIST+(255,))
    d.ellipse([cx+dx-X(5),Y(69),cx+dx+X(5),Y(79)],fill=JADE_L+(255,))
    # sash ribbons trailing
    d.polygon([(cx+dx+X(12),Y(72)),(cx+dx+X(34),Y(78)),
               (cx+dx+X(40),Y(88)),(cx+dx+X(26),Y(84))],fill=MIST+(210,))
    d.polygon([(cx+dx+X(12),Y(74)),(cx+dx+X(30),Y(86)),
               (cx+dx+X(34),Y(96)),(cx+dx+X(22),Y(88))],fill=JADE_L+(190,))
    # ---- robe hem dissolving into cloud wisps (no legs) ----
    for ox,r in [(-18,X(10)),(-6,X(12)),(8,X(12)),(18,X(9))]:
        d.ellipse([cx+dx+X(ox)-r,sh_y-r//2,cx+dx+X(ox)+r,sh_y+r//2],fill=ROBE_L+(255,))
        d.ellipse([cx+dx+X(ox)-r+X(3),sh_y-r//2+X(2),cx+dx+X(ox)+r-X(3),sh_y+r//2-X(2)],fill=MIST+(180,))

    # ---- arms (sleeves) ----
    # left sleeve tucked, right arm raised holding sword
    d.polygon([(cx+dx-X(13),Y(43)),(cx+dx-X(24),Y(56)),
               (cx+dx-X(20),Y(74)),(cx+dx-X(9),Y(68))],fill=ROBE+(255,))
    d.polygon([(cx+dx+X(13),Y(43)),(cx+dx+X(26),Y(54)),
               (cx+dx+X(24),Y(70)),(cx+dx+X(11),Y(66))],fill=ROBE_L+(255,))
    # hand
    hx=cx+dx+X(24); hy=Y(66)
    d.ellipse([hx-X(5),hy-X(5),hx+X(5),hy+X(5)],fill=SKIN+(255,))

    # NO weapon here: the game overlays the equipped weapon sprite at runtime.
    # Drawing a sword on the character produces a duplicate "two swords" artifact.

    # ---- head: moderate oval (not huge round) ----
    hyc=Y(27)
    d.ellipse([cx+dx-X(16),hyc-Y(17),cx+dx+X(16),hyc+Y(17)],fill=SKIN+(255,))
    # long hair flowing back (right) - a swept mane
    d.polygon([(cx+dx-X(17),hyc-Y(6)),(cx+dx-X(20),hyc-Y(18)),
               (cx+dx-X(8),hyc-Y(23)),(cx+dx+X(14),hyc-Y(20)),
               (cx+dx+X(38),hyc-Y(10)),(cx+dx+X(44),hyc+Y(4)),
               (cx+dx+X(30),hyc-Y(2)),(cx+dx+X(18),hyc+Y(8)),
               (cx+dx+X(12),hyc+Y(2)),(cx+dx-X(12),hyc+Y(8))],fill=HAIR+(255,))
    # hair highlight streak
    d.line([(cx+dx-X(8),hyc-Y(18)),(cx+dx+X(20),hyc-Y(12)),
            (cx+dx+X(38),hyc-Y(2))],fill=HAIR_L+(255,),width=X(3))
    # jade brow-band (抹额) across forehead
    d.arc([cx+dx-X(16),hyc-Y(17),cx+dx+X(16),hyc+Y(4)],start=185,end=355,fill=JADE+(255,),width=X(4))
    d.polygon([(cx+dx-X(2),hyc-Y(19)),(cx+dx+X(2),hyc-Y(27)),(cx+dx+X(6),hyc-Y(18))],fill=JADE_L+(255,))
    # small topknot
    d.ellipse([cx+dx-X(6),hyc-Y(30),cx+dx+X(6),hyc-Y(22)],fill=HAIR+(255,))
    d.line([(cx+dx,hyc-Y(28)),(cx+dx+X(6),hyc-Y(34))],fill=GOLD+(255,),width=X(2))

    # ---- face: slim eyes, calm expression (no thick brows) ----
    ey=hyc+Y(2)
    if expr=="happy":
        d.arc([cx+dx-X(10),ey-Y(2),cx+dx-X(3),ey+Y(6)],start=190,end=350,fill=INK+(255,),width=X(2))
        d.arc([cx+dx+X(3),ey-Y(2),cx+dx+X(10),ey+Y(6)],start=190,end=350,fill=INK+(255,),width=X(2))
        d.arc([cx+dx-X(5),ey+Y(6),cx+dx+X(5),ey+Y(13)],start=0,end=180,fill=INK+(255,),width=X(2))
    elif expr=="hurt" or expr=="dead":
        d.line([cx+dx-X(9),ey,cx+dx-X(3),ey+Y(3)],fill=INK+(255,),width=X(2))
        d.line([cx+dx+X(3),ey+Y(3),cx+dx+X(9),ey],fill=INK+(255,),width=X(2))
        d.ellipse([cx+dx-X(3),ey+Y(7),cx+dx+X(3),ey+Y(12)],fill=INK+(255,))
    else:
        for s in (-1,1):
            ex=cx+dx+s*X(7)
            d.ellipse([ex-X(3),ey-Y(3),ex+X(3),ey+Y(4)],fill=INK+(255,))
            d.ellipse([ex-X(2),ey-Y(2),ex,ey],fill=(255,255,255,255))
        d.line([cx+dx-X(3),ey+Y(10),cx+dx+X(3),ey+Y(10)],fill=INK+(255,),width=X(2))

    # subtle mist around the figure (仙雾留白)
    for ox,oy,r in [(-30,96,X(8)),(34,100,X(9)),(-26,50,X(6))]:
        d.ellipse([cx+dx+X(ox)-r,Y(oy)-r//2,cx+dx+X(ox)+r,Y(oy)+r//2],fill=MIST+(120,))

    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

def draw_side(w,h,frame):
    """Side-view charging cloud swordsman — flowing robe, long hair, sword (NO shield)."""
    DW,DH=210.0,235.0
    im=Image.new("RGBA",(int(DW*S),int(DH*S)),(0,0,0,0))
    d=ImageDraw.Draw(im)
    def X(v):return int(v*S)
    def Y(v):return int(v*S)
    cx=int(DW*S*0.40); hy=Y(50)
    thrust=[X(60),X(72),X(88),X(82),X(68),X(56)][frame-1]
    lean=[0,X(6),X(12),X(9),X(4),X(-2)][frame-1]

    # trailing hair + wind ribbons (left)
    for k,(off,col) in enumerate([(0,HAIR),(Y(10),JADE),(Y(18),MIST)]):
        pts=[(cx-int(t*0.7*S)+lean,hy+off+int(math.sin(t*0.05+k)*Y(5)-t*0.02*S)) for t in range(0,101,3)]
        d.line(pts,fill=col+(170,),width=X(4),joint="curve")

    # flowing robe body (side)
    d.polygon([(cx-X(10),hy),(cx+X(16),hy),(cx+X(22)+lean,Y(120)),
               (cx-X(24)+lean,Y(140)),(cx-X(40),Y(120))],fill=ROBE+(255,))
    d.polygon([(cx+X(4),hy),(cx+X(16),hy),(cx+X(22)+lean,Y(120)),
               (cx+X(6)+lean,Y(130))],fill=ROBE_D+(255,))
    # robe hem to cloud
    for ox,r in [(-30,X(12)),(-10,X(14)),(14,X(13))]:
        d.ellipse([cx+X(ox)+lean-r,Y(132)-r//2,cx+X(ox)+lean+r,Y(132)+r//2],fill=MIST+(220,))
    # sash + trailing ribbons
    d.polygon([(cx-X(12),Y(86)),(cx+X(16),Y(86)),(cx+X(16),Y(93)),(cx-X(12),Y(93))],fill=MIST+(255,))
    d.polygon([(cx-X(12),Y(88)),(cx-X(50),Y(96)),(cx-X(62),Y(112)),(cx-X(40),Y(104))],fill=JADE_L+(200,))

    # head (side profile) with long hair + jade brow band
    d.ellipse([cx-X(14),hy-Y(18),cx+X(18),hy+Y(16)],fill=SKIN+(255,))
    d.polygon([(cx-X(16),hy-Y(4)),(cx-X(18),hy-Y(20)),(cx-X(4),hy-Y(24)),
               (cx+X(16),hy-Y(18)),(cx+X(30),hy-Y(6)),(cx+X(20),hy+Y(2)),
               (cx+X(8),hy-Y(6)),(cx-X(10),hy+Y(4))],fill=HAIR+(255,))
    d.arc([cx-X(15),hy-Y(20),cx+X(18),hy+Y(2)],start=185,end=355,fill=JADE+(255,),width=X(4))
    d.ellipse([cx+X(7),hy-Y(6),cx+X(12),hy-Y(1)],fill=INK+(255,))
    # topknot
    d.ellipse([cx-X(5),hy-Y(30),cx+X(7),hy-Y(22)],fill=HAIR+(255,))

    # arm + long sword thrust forward
    ax=cx+X(14); ay=Y(84)
    d.polygon([(cx+X(8),Y(72)),(ax+X(8),ay),(ax+X(4),ay+Y(10)),(cx+X(4),Y(84))],fill=ROBE_L+(255,))
    # NO weapon here either — equipped weapon is overlaid by the game at runtime.

    # cloud under feet
    for ox,r in [(-10,X(12)),(16,X(14)),(40,X(11))]:
        d.ellipse([cx+X(ox)+lean-r,Y(140)-r//2,cx+X(ox)+lean+r,Y(140)+r//2],fill=MIST+(220,))
    return _outline(im.resize((w,h),Image.LANCZOS),INK,2)

FRAME_ACTION={
 "idle":"idle","run01":"run","run02":"run","attack":"attack","jump":"jump",
 "dodge":"run","hit01":"hit","hit02":"hit","death01":"death","death02":"death",
 "death03":"death","win":"win","surprised":"hit","weapon":"idle",
}

def main():
    # main hero portrait used by Game.unity / HeroBox.prefab / Resources.Load
    p=os.path.join(HERO,"UI_hero00.png"); w,h=Image.open(p).size
    draw_front(w,h,"idle","idle").save(p); print("UI_hero00",(w,h))
    p=os.path.join(HERO,"UI_hero00_happy.png"); w,h=Image.open(p).size
    draw_front(w,h,"happy","win").save(p); print("UI_hero00_happy",(w,h))
    p=os.path.join(HERO,"UI_hero01.png"); w,h=Image.open(p).size
    draw_front(w,h,"idle","idle").save(p); print("UI_hero01",(w,h))
    # hero animation frames
    n=0
    for name,action in FRAME_ACTION.items():
        p=os.path.join(SP,"hero00_"+name+".png")
        if not os.path.exists(p): continue
        w,h=Image.open(p).size
        expr="happy" if action=="win" else ("hurt" if action in ("hit","death") else "idle")
        draw_front(w,h,expr,action).save(p); n+=1
    print("hero00 frames:",n)
    # reward portrait
    p=os.path.join(RUI,"UI_reward_hero00.png")
    if os.path.exists(p):
        w,h=Image.open(p).size
        draw_front(w,h,"happy","idle").save(p); print("reward hero",(w,h))
    # side combat frames
    for i in range(1,7):
        p=os.path.join(SP,"knight%02d.png"%i)
        if not os.path.exists(p): continue
        w,h=Image.open(p).size
        draw_side(w,h,i).save(p); print("knight%02d"%i,(w,h))

if __name__=="__main__": main()
