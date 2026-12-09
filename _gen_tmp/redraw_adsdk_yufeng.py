# -*- coding: utf-8 -*-
"""Redraw AdSDK sidebar button / background panel / reward button + remove old
game-name text from sidebar screenshot images. Keep alpha shape for Unity."""
import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = r"D:/unitystudy/project/小小RPG"
AD = os.path.join(ROOT, "Assets", "AdSDK", "AdSDK", "Resources")

# 御风 palette
SLATE=(74,104,126); SLATE_D=(44,66,86); SLATE_L=(104,140,160)
JADE=(86,168,160); JADE_L=(132,204,192); SILVER=(214,226,230)
INK=(30,44,58); CREAM=(238,244,244)

def arr(img): return np.asarray(img).astype(np.float32)
def toimg(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")
def alpha(img): return np.asarray(img)[:,:,3]

def recolor(img, top, bottom, edge=None, edge_w=3):
    a=alpha(img); h,w=a.shape
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art=top*(1-t)+bottom*t
    art=np.repeat(art,w,axis=1)
    if edge:
        core=a>128
        er=np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(edge_w*2+1)))>128
        e=(core&~er)
        ec=np.array(edge,np.float32)
        art[e]=art[e]*(1-0.9)+ec*0.9
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    return toimg(out)

from PIL import ImageFilter

def gradient_button(img, top, bottom, edge, edge_w=4):
    a=alpha(img); h,w=a.shape
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art=(top*(1-t)+bottom*t); art=np.repeat(art,w,axis=1)
    # glossy highlight band
    hl=np.zeros((h,1),np.float32)
    yy=np.arange(h,dtype=np.float32)
    band=max(3,int(h*0.30))
    hl[:,0]=np.clip(1-np.abs(yy-band*0.6)/band,0,1)
    core=np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(edge_w*2+1)))>128
    hl3=hl*core*0.35
    art=art*(1-hl3[...,None])+np.array(CREAM,np.float32)*hl3[...,None]
    # edge
    edge_m=(a>128)&~(np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(edge_w*2+1)))>128)
    art[edge_m]=np.array(edge,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    return toimg(out)

def panel(img, top, bottom, border):
    a=alpha(img); h,w=a.shape
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art=np.repeat(top*(1-t)+bottom*t,w,axis=1)
    er=np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(7)))>128
    bm=(a>128)&~er
    art[bm]=np.array(border,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    return toimg(out)

def draw_menu_glyph(img, color):
    a=alpha(img); h,w=a.shape
    art=np.zeros((h,w,3),np.float32)
    art[:,:]=np.array(SLATE,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    # draw list lines on top
    S=4; im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx,cy=w*S//2,h*S//2
    r=int(min(w,h)*S*0.30); lw=max(2,w*S//14)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=color+(255,),width=lw)
    ys=[cy-h*S//6,cy,cy+h*S//6]
    for y in ys:
        d.ellipse([cx-r//2-lw,y-lw,cx-r//2+lw,y+lw],fill=color+(255,))
        d.line([cx-r//4,y,cx+r//2,y],fill=color+(255,),width=lw)
    im=im.resize((w,h),Image.LANCZOS)
    base=toimg(out); base.alpha_composite(im)
    return base

def cover_old_text(path, top, bottom, border=None):
    """Repaint the whole card area with a clean slate/jade gradient, no text."""
    img=Image.open(path).convert("RGBA")
    w,h=img.size
    art=np.zeros((h,w,4),np.float32)
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art[:,:,:3]=np.repeat(top*(1-t)+bottom*t,w,axis=1)
    art[:,:,3]=np.asarray(img)[:,:,3]
    out=toimg(art)
    # add a simple feather/wind motif (no text) so it's not a flat card
    d=ImageDraw.Draw(out)
    cx,cy=w//2,h//2
    d.line([(int(w*0.15),int(h*0.65)),(int(w*0.75),int(h*0.35))],fill=JADE_L+(150,),width=max(2,h//18))
    d.polygon([(int(w*0.72),int(h*0.34)),(int(w*0.80),int(h*0.30)),(int(w*0.76),int(h*0.42))],fill=JADE_L+(170,))
    return out

def main():
    # 1) reward button (red capsule) -> slate/jade
    p=os.path.join(AD,"领取按钮.png")
    img=Image.open(p).convert("RGBA")
    Image.fromarray(np.asarray(gradient_button(img,JADE,SLATE_D,SILVER,5))).save(p)
    print("redrawn 领取按钮")
    # 2) sidebar button (green capsule) -> slate/jade
    p=os.path.join(AD,"按钮.png")
    img=Image.open(p).convert("RGBA")
    Image.fromarray(np.asarray(gradient_button(img,SLATE_L,SLATE_D,SILVER,4))).save(p)
    print("redrawn 按钮")
    # 3) sidebar background panel (blue) -> slate
    p=os.path.join(AD,"侧边栏底板.png")
    img=Image.open(p).convert("RGBA")
    Image.fromarray(np.asarray(panel(img,CREAM,(222,234,236),SLATE))).save(p)
    print("redrawn 侧边栏底板")
    # 4) sidebar menu icon
    p=os.path.join(AD,"侧边栏 (2).png")
    img=Image.open(p).convert("RGBA")
    draw_menu_glyph(img,JADE).save(p)
    print("redrawn 侧边栏 (2)")
    # 5) old-name screenshots -> clean motif cards (remove 乐捏攻克难关 text)
    for nm in ["乐捏攻克难关cbl.png","ima1.png","ima2.png"]:
        p=os.path.join(AD,nm)
        if os.path.exists(p):
            cover_old_text(p,SLATE_D,SLATE).save(p)
            print("cleaned",nm)
    # 6) ad logo (600x600) -> recolor to jade slate
    p=os.path.join(AD,"logo.png")
    if os.path.exists(p):
        img=Image.open(p).convert("RGBA")
        a=alpha(img); h,w=a.shape
        out=np.zeros((h,w,4),np.float32)
        t=np.linspace(0,1,h).reshape(h,1,1)
        out[:,:,:3]=np.repeat(np.array(SLATE,np.float32)*(1-t)+np.array(JADE,np.float32)*t,w,axis=1)
        out[:,:,3]=a
        toimg(out).save(p)
        print("redrawn logo.png")

if __name__=="__main__": main()
