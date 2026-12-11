# -*- coding: utf-8 -*-
"""Draw a NEW Q-version 云影追风者 hero (not a recolor) with PIL, then derive
all animation frames from it. Keeps exact original frame sizes so Unity is safe.
Design (distinct from previous slate-blue hooded knight): deep dai-qing teal
cloak, cloud-mist white trim, jade wind ribbons, a cloud-shadow feather crest,
追影 mask-scarf, holding a jade blade.
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")
HERO=os.path.join(ROOT,"Assets","Resources","heroes")

# palette — deep dai-qing cloud-cliff (darker/bluer than the old slate version)
CLOTH=(54,96,124)      # deep teal cloak
CLOTH_D=(30,58,84)
CLOTH_L=(96,150,174)
MIST=(216,238,242)     # cloud-mist white trim
SKIN=(244,208,172)
SKIN_D=(220,178,142)
HAIR=(38,54,74)
JADE=(120,214,200)
JADE_L=(178,236,222)
INK=(20,38,56)
BOOT=(38,62,86)

S=4
def sc(v): return int(v*S)

def draw_base(expression="idle"):
    W,H=96,128
    im=Image.new("RGBA",(W*S,H*S),(0,0,0,0))
    d=ImageDraw.Draw(im)
    cx=W*S//2

    # ---- wind ribbons + cloud mist trails behind (flowing right) ----
    for k,(off,w,col) in enumerate([(2,6,JADE),(10,4,JADE_L),(16,4,MIST),(22,3,JADE_L)]):
        pts=[]
        for t in range(0,101,4):
            x=cx+sc(14)+sc(t*0.55)
            y=sc(56+off)+math.sin(t*0.09+k)*sc(7)-t*0.04*S
            pts.append((int(x),int(y)))
        d.line(pts,fill=col+(180,),width=sc(w),joint="curve")

    # ---- cloud-shadow wisp at feet ----
    d.ellipse([cx-sc(26),sc(116),cx+sc(26),sc(126)],fill=CLOTH_D+(150,))

    # ---- cloak (back) ----
    d.polygon([(cx-sc(20),sc(50)),(cx+sc(20),sc(50)),(cx+sc(29),sc(104)),
               (cx+sc(10),sc(112)),(cx-sc(12),sc(110)),(cx-sc(30),sc(102))],fill=CLOTH_D+(255,))
    d.line([(cx-sc(6),sc(60)),(cx-sc(13),sc(104))],fill=CLOTH+(255,),width=sc(3))
    d.line([(cx+sc(8),sc(60)),(cx+sc(16),sc(104))],fill=CLOTH+(255,),width=sc(3))
    # mist-white hem
    d.line([(cx-sc(28),sc(101)),(cx+sc(27),sc(103))],fill=MIST+(200,),width=sc(3))

    # ---- legs ----
    d.rounded_rectangle([cx-sc(14),sc(96),cx-sc(2),sc(122)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx+sc(2),sc(96),cx+sc(14),sc(122)],radius=sc(4),fill=CLOTH_D+(255,))
    d.rounded_rectangle([cx-sc(17),sc(118),cx-sc(3),sc(127)],radius=sc(3),fill=BOOT+(255,))
    d.rounded_rectangle([cx+sc(3),sc(118),cx+sc(17),sc(127)],radius=sc(3),fill=BOOT+(255,))

    # ---- body / tunic ----
    d.rounded_rectangle([cx-sc(20),sc(58),cx+sc(20),sc(100)],radius=sc(8),fill=CLOTH+(255,))
    d.rectangle([cx-sc(20),sc(82),cx+sc(20),sc(88)],fill=CLOTH_D+(255,))
    d.ellipse([cx-sc(5),sc(81),cx+sc(5),sc(89)],fill=JADE_L+(255,))
    # diagonal cloud-shadow sash
    d.line([(cx-sc(15),sc(60)),(cx+sc(13),sc(80))],fill=MIST+(220,),width=sc(5))
    d.polygon([(cx+sc(13),sc(80)),(cx+sc(22),sc(84)),(cx+sc(15),sc(75))],fill=JADE+(230,))

    # ---- arms ----
    d.rounded_rectangle([cx-sc(28),sc(60),cx-sc(17),sc(92)],radius=sc(5),fill=CLOTH+(255,))
    d.rounded_rectangle([cx+sc(17),sc(60),cx+sc(28),sc(92)],radius=sc(5),fill=CLOTH+(255,))
    d.ellipse([cx-sc(30),sc(88),cx-sc(18),sc(98)],fill=SKIN+(255,))
    d.ellipse([cx+sc(18),sc(88),cx+sc(30),sc(98)],fill=SKIN+(255,))

    # ---- head (big Q version) ----
    hx,hy=cx,sc(42)
    d.ellipse([hx-sc(27),hy-sc(27),hx+sc(27),hy+sc(27)],fill=SKIN+(255,))
    d.arc([hx-sc(30),hy-sc(31),hx+sc(30),hy+sc(31)],start=185,end=355,fill=CLOTH_D+(255,),width=sc(5))
    d.polygon([(hx-sc(22),hy-sc(12)),(hx-sc(12),hy-sc(19)),(hx-sc(2),hy-sc(11)),
               (hx+sc(9),hy-sc(18)),(hx+sc(21),hy-sc(11)),(hx+sc(17),hy-sc(5)),
               (hx-sc(17),hy-sc(5))],fill=HAIR+(255,))

    # ---- cloud-shadow feather crest (jade wisp, curved) ----
    fx=hx+sc(15)
    d.polygon([(fx-sc(5),hy-sc(18)),(fx+sc(1),hy-sc(48)),(fx+sc(14),hy-sc(38)),
               (fx+sc(14),hy-sc(22)),(fx+sc(6),hy-sc(16))],fill=MIST+(255,))
    d.polygon([(fx-sc(3),hy-sc(20)),(fx+sc(1),hy-sc(45)),(fx+sc(8),hy-sc(38)),
               (fx+sc(7),hy-sc(22))],fill=JADE_L+(255,))
    d.line([(fx+sc(1),hy-sc(45)),(fx+sc(5),hy-sc(18))],fill=INK+(255,),width=sc(2))

    # ---- 追影 scarf at neck, trailing left (mist white) ----
    d.polygon([(cx-sc(18),sc(54)),(cx+sc(18),sc(54)),(cx+sc(14),sc(62)),
               (cx-sc(14),sc(62))],fill=JADE+(255,))
    d.polygon([(cx-sc(16),sc(54)),(cx-sc(42),sc(47)),(cx-sc(54),sc(54)),
               (cx-sc(40),sc(60)),(cx-sc(16),sc(60))],fill=MIST+(235,))
    d.polygon([(cx-sc(42),sc(47)),(cx-sc(54),sc(54)),(cx-sc(45),sc(52))],fill=JADE_L+(235,))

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

    # ---- jade blade in right hand ----
    sx=hx+sc(24)
    d.line([(sx,sc(92)),(sx+sc(2),sc(46))],fill=MIST+(255,),width=sc(4))
    d.polygon([(sx-sc(3),sc(50)),(sx+sc(2),sc(38)),(sx+sc(7),sc(50))],fill=JADE_L+(255,))
    d.line([(sx-sc(7),sc(78)),(sx+sc(11),sc(78))],fill=JADE+(255,),width=sc(4))

    return im.resize((W,H),Image.LANCZOS)

def add_outline(img,color=None,width=2):
    if color is None: color=INK
    al=img.split()[3]
    grow=al.filter(ImageFilter.MaxFilter(width*2+1))
    o=Image.new("RGBA",img.size,color+(255,)); o.putalpha(grow)
    o.alpha_composite(img)
    return o

def fit_to(img,size,dy=0,dx=0,rot=0,scale=1.0):
    W,H=size
    body=img
    if scale!=1.0:
        body=body.resize((max(1,int(body.width*scale)),max(1,int(body.height*scale))),Image.LANCZOS)
    if rot:
        body=body.rotate(rot,resample=Image.BICUBIC,expand=True)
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
        body=fit_to(expr_map[expr],(W,H),dy=dy,dx=dx,rot=rot,scale=sc_)
        add_outline(body).save(p)
        n+=1
    print("hero frames redrawn:",n)
    for fname,size,expr in [("UI_hero00.png",(95,112),"idle"),("UI_hero00_happy.png",(95,108),"happy"),("UI_hero01.png",(112,145),"idle")]:
        p=os.path.join(HERO,fname)
        if not os.path.exists(p): continue
        add_outline(fit_to(expr_map[expr],size)).save(p)
        print("portrait",fname)
    p=os.path.join(ROOT,"Assets","Resources","UI","UI_reward_hero00.png")
    if os.path.exists(p):
        W,H=Image.open(p).size
        add_outline(fit_to(BASE,(W,H))).save(p)
        print("reward hero")

if __name__=="__main__": main()
