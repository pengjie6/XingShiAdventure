# -*- coding: utf-8 -*-
"""Recolor referenced warm/neutral UI icons in AdSDK/Resources dirs that the
family-prefix pass misses, into the 风崖 dai-qing cloud palette.
Touches ONLY used UI images; skips ima1/ima2 teaching images and 3rd-party logos.
Keeps alpha/slicing intact.
"""
import os
import numpy as np
from PIL import Image

ROOT=r"D:/unitystudy/project/小小RPG"

def rgb2hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=np.max(a[...,:3],-1); mn=np.min(a[...,:3],-1); df=mx-mn
    h=np.zeros_like(mx); m=df>1e-6
    rm=m&(mx==r); gm=m&(mx==g)&~rm; bm=m&(mx==b)&~rm
    h[rm]=(60*((g-b)/np.maximum(df,1e-6))%360)[rm]
    h[gm]=(60*((b-r)/np.maximum(df,1e-6))+120)[gm]
    h[bm]=(60*((r-g)/np.maximum(df,1e-6))+240)[bm]
    s=np.where(mx>1e-6,df/np.maximum(mx,1e-6),0)
    return h,s,mx

def hsv2rgb(h,s,v):
    h=h%360; c=v*s; x=c*(1-np.abs((h/60)%2-1)); m=v-c; z=np.zeros_like(h)
    cd=[h<60,h<120,h<180,h<240,h<300,h>=300]; pk=[(c,x,z),(x,c,z),(z,c,x),(z,x,c),(x,z,c),(c,z,x)]
    rgb=np.zeros(h.shape+(3,)); done=np.zeros(h.shape,bool)
    for c_,p in zip(cd,pk):
        mm=c_&~done
        for i in range(3): rgb[...,i][mm]=p[i][mm]
        done|=mm
    return rgb+m[...,None]

def tint(path,hue,sat=0.9,preserve_light=True):
    if not os.path.exists(path): return False
    img=Image.open(path).convert("RGBA")
    a=np.asarray(img).astype(np.float32)/255; alpha=a[...,3]
    h,s,v=rgb2hsv(a)
    if preserve_light:
        w=np.clip((s-0.10)/0.32,0,1)
        hh=np.where(w>0.02,(hue+(h-hue)*0.10*(1-w))%360,hue)
        ss=np.clip(s*(0.40+0.55*w)*sat/0.9,0,1)
    else:
        hh=(hue+(h-hue)*0.08)%360; ss=np.clip(s*sat,0,1)
    out=hsv2rgb(hh,ss,v)
    res=np.concatenate([np.clip(out*255,0,255),alpha[...,None]*255],-1).astype(np.uint8)
    Image.fromarray(res,"RGBA").save(path)
    return True

AD="Assets/AdSDK/AdSDK/Resources"
IM="Assets/Images"
JOBS={
 os.path.join(AD,"close (2).png"):214,
 os.path.join(AD,"ui_coin.png"):182,
 os.path.join(AD,"ui_upgrades_frame.png"):214,
 os.path.join(AD,"vd (2).png"):200,
 os.path.join(AD,"×.png"):214,
 os.path.join(IM,"coinFx.png"):182,
 os.path.join(IM,"delete.png"):214,
 os.path.join(IM,"game.png"):214,
 os.path.join(IM,"home.png"):214,
 os.path.join(IM,"info.png"):182,
 os.path.join(IM,"instrument.png"):214,
 os.path.join(IM,"question.png"):214,
 os.path.join(IM,"shining_star.png"):182,
 os.path.join(IM,"shining_star2.png"):182,
 os.path.join(IM,"update_orange.png"):182,
 os.path.join(IM,"user.png"):214,
}
n=0
for p,hue in JOBS.items():
    if tint(p,hue): n+=1
print("tinted leftover UI:",n)
