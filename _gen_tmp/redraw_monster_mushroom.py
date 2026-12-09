# -*- coding: utf-8 -*-
"""Redraw the task-button monster (mushroom) into a御风-themed 岚菇:
slate cap with wind-swirl/cloud spots (instead of old white dots), jade body,
eagle-feather detail. Keeps original silhouette & size so Unity UI is safe.
"""
import os, math
from PIL import Image, ImageDraw, ImageFilter

ROOT=r"D:/unitystudy/project/小小RPG"
D=os.path.join(ROOT,"Assets","Resources","monsters")

SLATE=(78,112,138); SLATE_D=(46,72,96); SLATE_L=(112,150,176)
JADE=(126,206,188); JADE_L=(184,232,216)
SILVER=(226,236,238); INK=(28,42,56)
S=4
def sc(v): return int(v*S)

def draw_langu(w,h):
    im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx=w*S//2
    # cap (dome) - slate with dark outline
    cap_top=int(h*S*0.10); cap_bot=int(h*S*0.58)
    d.pieslice([cx-sc(44),cap_top,cx+sc(44),cap_bot],180,360,fill=SLATE+(255,))
    d.arc([cx-sc(44),cap_top,cx+sc(44),cap_bot],180,360,fill=INK+(255,),width=sc(4))
    d.line([cx-sc(44),cap_bot,cx+sc(44),cap_bot],fill=INK+(255,),width=sc(4))
    # wind-swirl spots (instead of white dots)
    for (sx,sy,sr,rot) in [(cx-sc(22),int(h*S*0.34),sc(10),0),(cx+sc(16),int(h*S*0.30),sc(8),30),(cx+sc(2),int(h*S*0.46),sc(9),60)]:
        d.ellipse([sx-sr,sy-sr,sx+sr,sy+sr],fill=SILVER+(235,))
        # swirl inside
        d.arc([sx-sr//2,sy-sr//2,sx+sr//2,sy+sr//2],start=rot,end=rot+260,fill=JADE+(255,),width=sc(3))
    # little eagle feather on cap
    fx=cx+sc(30); fy=int(h*S*0.14)
    d.polygon([(fx-sc(5),fy+sc(12)),(fx+sc(2),fy-sc(10)),(fx+sc(10),fy-sc(2)),(fx+sc(8),fy+sc(12))],fill=JADE_L+(255,))
    d.line([(fx+sc(2),fy-sc(10)),(fx+sc(4),fy+sc(12))],fill=INK+(255,),width=sc(2))
    # body (jade) with outline
    by0=cap_bot-sc(2); by1=int(h*S*0.92)
    d.rounded_rectangle([cx-sc(34),by0,cx+sc(34),by1],radius=sc(16),fill=JADE+(255,))
    d.rounded_rectangle([cx-sc(34),by0,cx+sc(34),by1],radius=sc(16),outline=INK+(255,),width=sc(4))
    # face
    d.ellipse([cx-sc(18),by0+sc(12),cx-sc(8),by0+sc(22)],fill=INK+(255,))
    d.ellipse([cx+sc(8),by0+sc(12),cx+sc(18),by0+sc(22)],fill=INK+(255,))
    d.ellipse([cx-sc(16),by0+sc(13),cx-sc(13),by0+sc(16)],fill=(255,255,255,255))
    d.ellipse([cx+sc(10),by0+sc(13),cx+sc(13),by0+sc(16)],fill=(255,255,255,255))
    d.arc([cx-sc(8),by0+sc(20),cx+sc(8),by0+sc(32)],start=15,end=165,fill=INK+(255,),width=sc(3))
    # tiny feet
    for f in [-1,1]:
        d.rectangle([cx+f*sc(16)-sc(4),by1-sc(4),cx+f*sc(16)+sc(4),by1+sc(6)],fill=SLATE_D+(255,))
    return im.resize((w,h),Image.LANCZOS)

def main():
    p=os.path.join(D,"mushroom.png")
    w,h=Image.open(p).size
    draw_langu(w,h).save(p)
    print("redrawn mushroom -> 岚菇",(w,h))

if __name__=="__main__": main()
