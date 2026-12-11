# -*- coding: utf-8 -*-
"""Redraw AdSDK sidebar button / background panel / reward button to the
风崖追逐云影 dai-qing cloud look, keeping alpha shapes for Unity.
CRITICAL: ima1.png and ima2.png are teaching images and MUST NOT be touched.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = r"D:/unitystudy/project/小小RPG"
AD = os.path.join(ROOT, "Assets", "AdSDK", "AdSDK", "Resources")

# 风崖 dai-qing palette (deeper/bluer than the old slate version)
DEEP=(34,74,104); TEAL=(62,116,142); JADE=(96,186,176); JADE_L=(150,220,210)
SILVER=(224,238,242); MIST=(236,246,248); INK=(20,40,60)

def alpha(img): return np.asarray(img)[:,:,3]
def toimg(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8),"RGBA")

def gradient_button(img, top, bottom, edge, edge_w=4):
    a=alpha(img); h,w=a.shape
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art=np.repeat(top*(1-t)+bottom*t,w,axis=1)
    band=max(3,int(h*0.30)); yy=np.arange(h,dtype=np.float32)
    hl=np.clip(1-np.abs(yy-band*0.6)/band,0,1)[:,None,None]
    core=np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(edge_w*2+1)))>128
    hl3=hl*core[:,:,None]*0.32
    art=art*(1-hl3)+np.array(MIST,np.float32)*hl3
    em=(a>128)&~core
    art[em]=np.array(edge,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    return toimg(out)

def panel(img, top, bottom, border):
    a=alpha(img); h,w=a.shape
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art=np.repeat(top*(1-t)+bottom*t,w,axis=1)
    er=np.asarray(Image.fromarray(a,"L").filter(ImageFilter.MinFilter(7)))>128
    art[(a>128)&~er]=np.array(border,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    return toimg(out)

def draw_menu_glyph(img, color):
    a=alpha(img); h,w=a.shape
    art=np.zeros((h,w,3),np.float32); art[:,:]=np.array(DEEP,np.float32)
    out=np.zeros((h,w,4),np.float32); out[:,:,:3]=art; out[:,:,3]=a
    S=4; im=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    cx,cy=w*S//2,h*S//2
    r=int(min(w,h)*S*0.30); lw=max(2,w*S//14)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=color+(255,),width=lw)
    for y in [cy-h*S//6,cy,cy+h*S//6]:
        d.ellipse([cx-r//2-lw,y-lw,cx-r//2+lw,y+lw],fill=color+(255,))
        d.line([cx-r//4,y,cx+r//2,y],fill=color+(255,),width=lw)
    im=im.resize((w,h),Image.LANCZOS)
    base=toimg(out); base.alpha_composite(im)
    return base

def cover_old_text(path, top, bottom):
    """Repaint whole card with clean dai-qing gradient + a wind/cloud motif (no text)."""
    img=Image.open(path).convert("RGBA"); w,h=img.size
    art=np.zeros((h,w,4),np.float32)
    t=np.linspace(0,1,h).reshape(h,1,1)
    top=np.array(top,np.float32).reshape(1,1,3); bottom=np.array(bottom,np.float32).reshape(1,1,3)
    art[:,:,:3]=np.repeat(top*(1-t)+bottom*t,w,axis=1)
    art[:,:,3]=np.asarray(img)[:,:,3]
    out=toimg(art)
    d=ImageDraw.Draw(out)
    # cloud-shadow wind stroke (no text)
    d.line([(int(w*0.14),int(h*0.66)),(int(w*0.74),int(h*0.34))],fill=JADE_L+(160,),width=max(2,h//18))
    d.polygon([(int(w*0.70),int(h*0.33)),(int(w*0.80),int(h*0.29)),(int(w*0.74),int(h*0.42))],fill=JADE_L+(180,))
    return out

def main():
    # 1) reward button (激励按钮)
    p=os.path.join(AD,"领取按钮.png")
    if os.path.exists(p):
        toimg(np.asarray(gradient_button(Image.open(p).convert("RGBA"),JADE,DEEP,SILVER,5))).save(p)
        print("redrawn 领取按钮")
    # 2) sidebar button (侧边栏按钮)
    p=os.path.join(AD,"按钮.png")
    if os.path.exists(p):
        toimg(np.asarray(gradient_button(Image.open(p).convert("RGBA"),TEAL,DEEP,SILVER,4))).save(p)
        print("redrawn 按钮")
    # 3) sidebar background panel (背景栏图)
    p=os.path.join(AD,"侧边栏底板.png")
    if os.path.exists(p):
        toimg(np.asarray(panel(Image.open(p).convert("RGBA"),MIST,(210,232,238),DEEP))).save(p)
        print("redrawn 侧边栏底板")
    # 4) sidebar menu icon
    p=os.path.join(AD,"侧边栏 (2).png")
    if os.path.exists(p):
        draw_menu_glyph(Image.open(p).convert("RGBA"),JADE_L).save(p)
        print("redrawn 侧边栏 (2)")
    # 5) old-name screenshot card (not a teaching image) -> clean motif
    for nm in ["乐捏攻克难关cbl.png"]:
        p=os.path.join(AD,nm)
        if os.path.exists(p):
            cover_old_text(p,DEEP,TEAL).save(p)
            print("cleaned",nm)
    # 6) ad logo -> dai-qing
    p=os.path.join(AD,"logo.png")
    if os.path.exists(p):
        img=Image.open(p).convert("RGBA"); a=alpha(img); h,w=a.shape
        out=np.zeros((h,w,4),np.float32)
        t=np.linspace(0,1,h).reshape(h,1,1)
        out[:,:,:3]=np.repeat(np.array(DEEP,np.float32)*(1-t)+np.array(JADE,np.float32)*t,w,axis=1)
        out[:,:,3]=a
        toimg(out).save(p)
        print("redrawn logo.png")
    # ima1.png / ima2.png intentionally untouched
    print("ima1/ima2 left untouched")

if __name__=="__main__": main()
