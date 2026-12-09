# -*- coding: utf-8 -*-
"""Composite AI emblem + 御风跨越险途 title text into the two logo assets.
Keeps original pixel sizes (Boot 1024x1024, Home 784x700) so GameLogoOverlay's
layout/aspect logic stays valid. Deep outline for readability. No watermark.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = r"D:/unitystudy/project/小小RPG"
RAW = os.path.join(ROOT,"_gen_tmp","raw_yufeng")
BRAND = os.path.join(ROOT,"Assets","Resources","Branding")
FONT = os.path.join(ROOT,"Assets","AdSDK","AdSDK","Font","汉仪蝶语体简 1.TTF")
FONT_FB = os.path.join(ROOT,"Assets","AdSDK","AdSDK","Font","DroidSansFallback.ttf")
TITLE = "御风跨越险途"

JADE=(150,220,210); SILVER=(236,244,244); SLATE_D=(22,34,46); GOLD=(226,196,120)

def font(size):
    for p in [FONT,FONT_FB]:
        try: return ImageFont.truetype(p,size)
        except Exception: pass
    return ImageFont.load_default()

def fit_emblem(raw, box, circular=True):
    """Fit raw emblem into target box. The AI emblem is a circular badge on an
    opaque dark-square background -> cut it to a real circle with transparency
    so it blends into the scene instead of showing a hard grey square."""
    im=Image.open(raw).convert("RGBA")
    w,h=im.size
    im=im.crop((0,0,w,int(h*0.96)))  # trim possible bottom watermark strip
    if circular:
        a=np.asarray(im).astype(int)
        bg=np.array([88,98,107])
        diff=np.abs(a[:,:,:3]-bg).sum(2)
        mask=diff>40
        ys,xs=np.where(mask)
        x0,x1=int(xs.min()),int(xs.max()); y0,y1=int(ys.min()),int(ys.max())
        cx,cy=(x0+x1)//2,(y0+y1)//2; r=int(min(x1-x0,y1-y0)//2)
        # supersampled ellipse mask for smooth edge
        SS=4
        m=Image.new("L",(im.width*SS,im.height*SS),0)
        md=ImageDraw.Draw(m)
        md.ellipse([(cx-r)*SS,(cy-r)*SS,(cx+r)*SS,(cy+r)*SS],fill=255)
        m=m.resize(im.size,Image.LANCZOS)
        im.putalpha(m)
    W,H=box
    scale=min(W/im.width,H/im.height)*0.94
    nw,nh=int(im.width*scale),int(im.height*scale)
    im=im.resize((nw,nh),Image.LANCZOS)
    return im

def draw_title(draw, cx, cy, size, text=TITLE):
    f=font(size)
    # deep slate outline + soft shadow for legibility on any background
    bbox=draw.textbbox((0,0),text,font=f)
    tw=bbox[2]-bbox[0]; th=bbox[3]-bbox[1]
    x=cx-tw/2-bbox[0]; y=cy-th/2-bbox[1]
    # outline thickness scales with font size (big title needs a bold dark edge)
    o=max(3,size//20)
    for dx,dy in [(-o,0),(o,0),(0,-o),(0,o),(-o,-o),(o,-o),(-o,o),(o,o)]:
        draw.text((x+dx,y+dy),text,font=f,fill=SLATE_D+(255,))
    draw.text((x,y),text,font=f,fill=SILVER+(255,))
    # thin jade highlight line under
    draw.line([(cx-tw*0.42,y+th*0.96),(cx+tw*0.42,y+th*0.96)],fill=JADE+(200,),width=max(2,size//14))

def make_boot(raw_path, out_path):
    """Boot logo 1024x1024: big emblem + LARGE title (user requested bigger)."""
    W,H=1024,1024
    cv=Image.new("RGBA",(W,H),(0,0,0,0))
    emb=fit_emblem(raw_path,(W,int(H*0.70)))
    cv.alpha_composite(emb,((W-emb.width)//2,int(H*0.02)))
    d=ImageDraw.Draw(cv)
    # Title must fit inside W with 6 glyphs. 6*132=792, leaves margin.
    draw_title(d,W//2,int(H*0.85),132)
    cv.save(out_path)
    print("boot logo:",out_path,cv.size)

def make_home(raw_path, out_path):
    """Home logo 784x700: emblem smaller, title much larger for legibility.
    GameLogoOverlay scales whole image to 17.5% of canvas height, so the title
    needs ~130px in-image to read well on phone. 6*130=780 ~ fits 784 width."""
    W,H=784,700
    cv=Image.new("RGBA",(W,H),(0,0,0,0))
    emb=fit_emblem(raw_path,(W,int(H*0.62)))
    cv.alpha_composite(emb,((W-emb.width)//2,int(H*0.01)))
    d=ImageDraw.Draw(cv)
    # 112px: ~2x the old 72px, but leaves ~24px margin each side (no clipping)
    draw_title(d,W//2,int(H*0.82),112)
    cv.save(out_path)
    print("home logo:",out_path,cv.size)

def main():
    raw_boot=os.path.join(RAW,"GameLogo.png")
    raw_home=os.path.join(RAW,"GameLogoHome.png")
    if not os.path.exists(raw_home):
        raw_home=raw_boot  # fallback
    make_boot(raw_boot,os.path.join(BRAND,"GameLogo.png"))
    make_home(raw_home,os.path.join(BRAND,"GameLogoHome.png"))

if __name__=="__main__": main()
