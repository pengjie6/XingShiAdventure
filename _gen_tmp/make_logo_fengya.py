# -*- coding: utf-8 -*-
"""Composite AI emblem + 风崖追逐云影 title into the two logo assets.
Keeps original pixel sizes (Boot 1024x1024, Home 784x700) so GameLogoOverlay
layout stays valid. Deep outline for readability. No watermark.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:/unitystudy/project/小小RPG"
RAW = os.path.join(ROOT,"_gen_tmp","raw_fengya")
BRAND = os.path.join(ROOT,"Assets","Resources","Branding")
FONT = os.path.join(ROOT,"Assets","AdSDK","AdSDK","Font","汉仪蝶语体简 1.TTF")
FONT_FB = os.path.join(ROOT,"Assets","AdSDK","AdSDK","Font","DroidSansFallback.ttf")
TITLE = "风崖追逐云影"

JADE=(150,222,214); SILVER=(240,248,250); INK=(18,34,52); MIST=(206,230,236)

def font(size):
    for p in [FONT,FONT_FB]:
        try: return ImageFont.truetype(p,size)
        except Exception: pass
    return ImageFont.load_default()

def fit_emblem(raw, box, circular=True):
    im=Image.open(raw).convert("RGBA")
    w,h=im.size
    im=im.crop((0,0,w,int(h*0.95)))  # trim Pollinations bottom watermark band
    if circular:
        a=np.asarray(im).astype(int)
        # find circular crest bounding box against dark square bg
        bg=a[2,2,:3]
        diff=np.abs(a[:,:,:3]-bg).sum(2)
        mask=diff>38
        ys,xs=np.where(mask)
        if len(xs)>0:
            x0,x1=int(xs.min()),int(xs.max()); y0,y1=int(ys.min()),int(ys.max())
            cx,cy=(x0+x1)//2,(y0+y1)//2; r=int(min(x1-x0,y1-y0)//2)
            SS=4
            m=Image.new("L",(im.width*SS,im.height*SS),0)
            md=ImageDraw.Draw(m)
            md.ellipse([(cx-r)*SS,(cy-r)*SS,(cx+r)*SS,(cy+r)*SS],fill=255)
            m=m.resize(im.size,Image.LANCZOS)
            im.putalpha(m)
    W,H=box
    scale=min(W/im.width,H/im.height)*0.94
    nw,nh=int(im.width*scale),int(im.height*scale)
    return im.resize((nw,nh),Image.LANCZOS)

def draw_title(draw, cx, cy, size, text=TITLE):
    f=font(size)
    bbox=draw.textbbox((0,0),text,font=f)
    tw=bbox[2]-bbox[0]; th=bbox[3]-bbox[1]
    x=cx-tw/2-bbox[0]; y=cy-th/2-bbox[1]
    o=max(3,size//18)
    # deep ink outline (8 directions) for legibility over any scene
    for dx,dy in [(-o,0),(o,0),(0,-o),(0,o),(-o,-o),(o,-o),(-o,o),(o,o),(-o,0)]:
        draw.text((x+dx,y+dy),text,font=f,fill=INK+(255,))
    draw.text((x,y),text,font=f,fill=SILVER+(255,))
    draw.line([(cx-tw*0.42,y+th*0.96),(cx+tw*0.42,y+th*0.96)],fill=JADE+(210,),width=max(2,size//14))

def make_boot(raw_path,out_path):
    W,H=1024,1024
    cv=Image.new("RGBA",(W,H),(0,0,0,0))
    emb=fit_emblem(raw_path,(W,int(H*0.68)))
    cv.alpha_composite(emb,((W-emb.width)//2,int(H*0.02)))
    draw_title(ImageDraw.Draw(cv),W//2,int(H*0.85),122)
    cv.save(out_path); print("boot logo:",out_path,cv.size)

def make_home(raw_path,out_path):
    W,H=784,700
    cv=Image.new("RGBA",(W,H),(0,0,0,0))
    emb=fit_emblem(raw_path,(W,int(H*0.62)))
    cv.alpha_composite(emb,((W-emb.width)//2,int(H*0.01)))
    draw_title(ImageDraw.Draw(cv),W//2,int(H*0.83),106)
    cv.save(out_path); print("home logo:",out_path,cv.size)

def main():
    raw_boot=os.path.join(RAW,"GameLogo.png")
    raw_home=os.path.join(RAW,"GameLogoHome.png")
    if not os.path.exists(raw_home): raw_home=raw_boot
    if not os.path.exists(raw_boot):
        print("MISSING raw emblem, skip"); return
    make_boot(raw_boot,os.path.join(BRAND,"GameLogo.png"))
    make_home(raw_home,os.path.join(BRAND,"GameLogoHome.png"))

if __name__=="__main__": main()
