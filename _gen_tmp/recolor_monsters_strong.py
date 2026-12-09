# -*- coding: utf-8 -*-
"""Strong recolor for monster SPRITE frames: force every pixel (including the
old white spots/bases) into the御风 cool palette, so monsters look truly new,
not just 'same mushroom with green cap'. Keeps alpha/silhouette/frames intact."""
import os, numpy as np
from PIL import Image

ROOT=r"D:/unitystudy/project/小小RPG"
SP=os.path.join(ROOT,"Assets","Sprites")

def rgb2hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]; mx=np.max(a[...,:3],-1); mn=np.min(a[...,:3],-1); df=mx-mn
    h=np.zeros_like(mx); m=df>1e-6; rm=m&(mx==r); gm=m&(mx==g)&~rm; bm=m&(mx==b)&~rm
    h[rm]=(60*((g-b)/df)%360)[rm]; h[gm]=(60*((b-r)/df)+120)[gm]; h[bm]=(60*((r-g)/df)+240)[bm]
    s=np.where(mx>1e-6,df/np.maximum(mx,1e-6),0); return h,s,mx
def hsv2rgb(h,s,v):
    h=h%360; c=v*s; x=c*(1-np.abs((h/60)%2-1)); m=v-c; z=np.zeros_like(h)
    cd=[h<60,h<120,h<180,h<240,h<300,h>=300]; pk=[(c,x,z),(x,c,z),(z,c,x),(z,x,c),(x,z,c),(c,z,x)]
    rgb=np.zeros(h.shape+(3,)); done=np.zeros(h.shape,bool)
    for c_,p in zip(cd,pk):
        mm=c_&~done
        for i in range(3): rgb[...,i][mm]=p[i][mm]
        done|=mm
    return rgb+m[...,None]
def force(path,hue,sat=0.72):
    img=Image.open(path).convert('RGBA'); a=np.asarray(img).astype(np.float32)/255; alpha=a[...,3]
    h,s,v=rgb2hsv(a)
    # whites (low sat, high val) -> pale jade instead of pure white
    white=(s<0.18)&(v>0.72)
    hh=np.full_like(h,float(hue))
    ss=np.where(white,0.32,np.clip(s*sat+0.16,0,1))
    vv=np.clip(v*0.98,0,1)
    out=hsv2rgb(hh,ss,vv)
    res=np.concatenate([np.clip(out*255,0,255),alpha[...,None]*255],-1).astype(np.uint8)
    Image.fromarray(res,'RGBA').save(path)

HUE={'mushroom_':168,'toxic_mushroom':205,'frog_':172,'dragon_':212,'snake_':185,
     'skeleton_':195,'spider':210,'acorn_':190,'fishman_':195,'ghost_':182,
     'leech_':208,'salamander':200,'strawberry':175,'woodlog_':198,'eye_':222}
n=0
for f in sorted(os.listdir(SP)):
    if not f.endswith('.png'): continue
    for pref,hue in sorted(HUE.items(),key=lambda kv:-len(kv[0])):
        if f.startswith(pref):
            force(os.path.join(SP,f),hue); n+=1; break
print('strong-recolor monster frames:',n)
