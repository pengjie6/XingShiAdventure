# -*- coding: utf-8 -*-
"""Draw a NEW Q-version 御风攀登者 hero (not a recolor) with PIL, then derive
all animation frames from it. Keeps exact original frame sizes so Unity is safe.
Design: big head, slate hood/cloak, jade wind ribbons, eagle-feather crest, sword.
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")
HERO=os.path.join(ROOT,"Assets","Resources","heroes")

# palette
CLOTH=(86,124,150)      # slate blue cloak
CLOTH_D=(52,82,106)
CLOTH_L=(120,158,182)
SKIN=(244,206,170)
SKIN_D=(222,178,142)
HAIR=(48,60,76)
JADE=(120,206,190)
JADE_L=(176,232,216)
SILVER=(214,228,232)
GOLD=(222,190,118)
INK=(28,42,56)
BOOT=(56,74,92)

S=4  # supersample

def sc(v): return int(v*S)

def draw_base(expression="idle"):
    """Draw the hero at supersampled resolution, transparent bg. Returns RGBA."""
    W,H=96,128
    im=Image.new("RGBA",(W*S,H*S),(0,0,0,0))
    d=ImageDraw.Draw(im)
    cx=W*S//2

    # ---- wind ribbons behind (flowing to the right) ----
    for k,(off,w,col) in enumerate([(2,6,JADE),(10,4,JADE_L),(18,3,SILVER)]):
        pts=[]
        for t in range(0,101,4):
            x=cx+sc(14)+sc(t*0.55)
            y=sc(56+off)+math.sin(t*0.09+k)*sc(7)-t*0.04*S
            pts.append((int(x),int(y)))
        d.line(pts,fill=col+(190,),width=sc(w),joint="curve")

    # ---- cloak (back) ----
    d.polygon([(cx-sc(20),sc(50)),(cx+sc(20),sc(50)),(cx+sc(28),sc(104)),
               (cx+sc(10),sc(112)),(cx-sc(12),sc(110)),(cx-sc(30),sc(102))],fill=CLOTH_D+(255,))
    # cloak folds
    d.line([(cx-sc(6),sc(60)),(cx-sc(12),sc(104))],fill=CLOTH+(255,),width=sc(3))
    d.line([(cx+sc(8),sc(60)),(cx+sc(16),sc(104))],fill=CLOTH+(255,),width=sc(3))

    # ---- legs ----
    d.rounded_rectangle([cx-sc(14),sc(96),cx-sc(2),sc(122)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx+sc(2),sc(96),cx+sc(14),sc(122)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx-sc(17),sc(118),cx-sc(3),sc(127)],radius=sc(3),fill=BOOT+(255,))
    d.rounded_rectangle([cx+sc(3),sc(118),cx+sc(17),sc(127)],radius=sc(3),fill=BOOT+(255,))

    # ---- body / tunic ----
    d.rounded_rectangle([cx-sc(20),sc(58),cx+sc(20),sc(100)],radius=sc(8),fill=CLOTH+(255,))
    # belt
    d.rectangle([cx-sc(20),sc(82),cx+sc(20),sc(88)],fill=CLOTH_D+(255,))
    d.ellipse([cx-sc(5),sc(81),cx+sc(5),sc(89)],fill=GOLD+(255,))
    # diagonal wind sash across the chest
    d.line([(cx-sc(15),sc(60)),(cx+sc(13),sc(80))],fill=JADE_L+(210,),width=sc(5))
    d.polygon([(cx+sc(13),sc(80)),(cx+sc(22),sc(84)),(cx+sc(15),sc(75))],fill=JADE+(220,))

    # ---- arms ----
    d.rounded_rectangle([cx-sc(28),sc(60),cx-sc(17),sc(92)],radius=sc(5),fill=CLOTH+(255,))
    d.rounded_rectangle([cx+sc(17),sc(60),cx+sc(28),sc(92)],radius=sc(5),fill=CLOTH+(255,))
    # hands
    d.ellipse([cx-sc(30),sc(88),cx-sc(18),sc(98)],fill=SKIN+(255,))
    d.ellipse([cx+sc(18),sc(88),cx+sc(30),sc(98)],fill=SKIN+(255,))

    # ---- head (big Q版) ----
    hx,hy=cx,sc(42)
    d.ellipse([hx-sc(27),hy-sc(27),hx+sc(27),hy+sc(27)],fill=SKIN+(255,))
    # hood: thin rim only on top, sides fall behind the face (no big black mask)
    d.arc([hx-sc(30),hy-sc(31),hx+sc(30),hy+sc(31)],start=185,end=355,fill=CLOTH_D+(255,),width=sc(5))
    # hair fringe: small neat bangs on the forehead, not covering the face
    d.polygon([(hx-sc(22),hy-sc(12)),(hx-sc(12),hy-sc(19)),(hx-sc(2),hy-sc(11)),
               (hx+sc(9),hy-sc(18)),(hx+sc(21),hy-sc(11)),(hx+sc(17),hy-sc(5)),
               (hx-sc(17),hy-sc(5))],fill=HAIR+(255,))

    # ---- eagle feather crest (curved feather with shaft) ----
    fx=hx+sc(15)
    d.polygon([(fx-sc(5),hy-sc(18)),(fx+sc(1),hy-sc(46)),(fx+sc(13),hy-sc(38)),
               (fx+sc(14),hy-sc(22)),(fx+sc(6),hy-sc(16))],fill=SILVER+(255,))
    d.polygon([(fx-sc(3),hy-sc(20)),(fx+sc(1),hy-sc(44)),(fx+sc(7),hy-sc(38)),
               (fx+sc(7),hy-sc(22))],fill=JADE_L+(255,))
    d.line([(fx+sc(1),hy-sc(44)),(fx+sc(4),hy-sc(18))],fill=INK+(255,),width=sc(2))

    # ---- wind scarf at neck, trailing left ----
    d.polygon([(cx-sc(18),sc(54)),(cx+sc(18),sc(54)),(cx+sc(14),sc(62)),
               (cx-sc(14),sc(62))],fill=JADE+(255,))
    d.polygon([(cx-sc(16),sc(54)),(cx-sc(40),sc(48)),(cx-sc(52),sc(54)),
               (cx-sc(38),sc(60)),(cx-sc(16),sc(60))],fill=JADE_L+(230,))
    d.polygon([(cx-sc(40),sc(48)),(cx-sc(52),sc(54)),(cx-sc(44),sc(52))],fill=SILVER+(230,))

    # ---- face ----
    if expression=="happy":
        d.arc([hx-sc(12),hy-sc(4),hx-sc(2),hy+sc(6)],start=190,end=350,fill=INK+(255,),width=sc(3))
        d.arc([hx+sc(2),hy-sc(4),hx+sc(12),hy+sc(6)],start=190,end=350,fill=INK+(255,),width=sc(3))
        d.arc([hx-sc(6),hy+sc(6),hx+sc(6),hy+sc(16)],start=0,end=180,fill=INK+(255,),width=sc(2))
    elif expression=="hurt":
        d.line([hx-sc(11),hy+sc(0),hx-sc(3),hy+sc(4)],fill=INK+(255,),width=sc(3))
        d.line([hx+sc(3),hy+sc(4),hx+sc(11),hy+sc(0)],fill=INK+(255,),width=sc(3))
        d.ellipse([hx-sc(4),hy+sc(12),hx+sc(4),hy+sc(18)],fill=INK+(255,))
    else:
        d.ellipse([hx-sc(11),hy-sc(2),hx-sc(3),hy+sc(6)],fill=INK+(255,))
        d.ellipse([hx+sc(3),hy-sc(2),hx+sc(11),hy+sc(6)],fill=INK+(255,))
        d.ellipse([hx-sc(9),hy-sc(1),hx-sc(6),hy+sc(2)],fill=(255,255,255,255))
        d.ellipse([hx+sc(5),hy-sc(1),hx+sc(8),hy+sc(2)],fill=(255,255,255,255))
        d.arc([hx-sc(4),hy+sc(8),hx+sc(4),hy+sc(14)],start=10,end=170,fill=INK+(255,),width=sc(2))

    # ---- sword in right hand ----
    sx=hx+sc(24)
    d.line([(sx,sc(92)),(sx+sc(2),sc(48))],fill=SILVER+(255,),width=sc(4))
    d.polygon([(sx-sc(3),sc(52)),(sx+sc(2),sc(40)),(sx+sc(7),sc(52))],fill=JADE_L+(255,))
    d.line([(sx-sc(7),sc(78)),(sx+sc(11),sc(78))],fill=GOLD+(255,),width=sc(4))

    return im.resize((W,H),Image.LANCZOS)

def add_outline(img,color=INK,width=2):
    al=img.split()[3]
    grow=al.filter(ImageFilter.MaxFilter(width*2+1))
    o=Image.new("RGBA",img.size,color+(255,)); o.putalpha(grow)
    o.alpha_composite(img)
    return o

def fit_to(img,size,dy=0,dx=0,rot=0,scale=1.0):
    """Fit the WHOLE body (including feather crest) inside the frame.
    Old code bottom-aligned a 128px body into a 112px frame -> top 16px (hood +
    eagle feather) got cut off. Now we always scale to fit before aligning."""
    W,H=size
    body=img
    if scale!=1.0:
        body=body.resize((max(1,int(body.width*scale)),max(1,int(body.height*scale))),Image.LANCZOS)
    if rot:
        body=body.rotate(rot,resample=Image.BICUBIC,expand=True)
    # hard fit: never let body overflow frame (leave small margin for outline)
    max_w=int(W*0.96); max_h=int(H*0.96)
    if body.width>max_w or body.height>max_h:
        k=min(max_w/body.width,max_h/body.height)
        body=body.resize((max(1,int(body.width*k)),max(1,int(body.height*k))),Image.LANCZOS)
    cv=Image.new("RGBA",size,(0,0,0,0))
    x=(W-body.width)//2+int(dx*W); y=H-body.height+int(dy)
    x=max(0,min(x,W-body.width)); y=max(0,min(y,H-body.height))
    cv.alpha_composite(body,(x,y))
    return cv

FRAMES={
 "idle":      (0,  0.0, 0, 1.00,"idle"),
 "run01":     (-8, 0.02,0, 0.98,"idle"),
 "run02":     (8,  0.02,0, 0.98,"idle"),
 "attack":    (-12,0.03,0, 1.02,"idle"),
 "jump":      (-4, 0.00,-4,0.98,"idle"),
 "dodge":     (16, -0.04,0, 0.97,"idle"),
 "hit01":     (14, 0.00,0, 1.00,"hurt"),
 "hit02":     (28, -0.02,0, 0.99,"hurt"),
 "death01":   (75, 0.00,2, 0.96,"hurt"),
 "death02":   (88, 0.00,4, 0.94,"hurt"),
 "death03":   (95, 0.00,5, 0.92,"hurt"),
 "win":       (0,  0.00,0, 1.00,"happy"),
 "surprised": (0,  0.00,-1,1.00,"hurt"),
 "weapon":    (0,  0.02,0, 1.00,"idle"),
}

def main():
    BASE=draw_base("idle"); BASE_HAPPY=draw_base("happy"); BASE_HURT=draw_base("hurt")
    expr_map={"idle":BASE,"happy":BASE_HAPPY,"hurt":BASE_HURT}
    n=0
    for name,(rot,dx,dy,sc_,expr) in FRAMES.items():
        p=os.path.join(SP,"hero00_"+name+".png")
        if not os.path.exists(p): continue
        W,H=Image.open(p).size
        src=expr_map[expr]
        body=fit_to(src,(W,H),dy=dy,dx=dx,rot=rot,scale=sc_)
        body=add_outline(body)
        body.save(p)
        n+=1
    print("hero frames redrawn:",n)
    # UI portraits
    for fname,size,expr in [("UI_hero00.png",(95,112),"idle"),("UI_hero00_happy.png",(95,108),"happy"),("UI_hero01.png",(112,145),"idle")]:
        p=os.path.join(HERO,fname)
        if not os.path.exists(p): continue
        body=fit_to(expr_map[expr],size)
        add_outline(body).save(p)
        print("portrait",fname)
    # reward hero
    p=os.path.join(ROOT,"Assets","Resources","UI","UI_reward_hero00.png")
    if os.path.exists(p):
        W,H=Image.open(p).size
        body=fit_to(BASE,(W,H))
        add_outline(body).save(p)
        print("reward hero")

if __name__=="__main__": main()
