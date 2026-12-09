# -*- coding: utf-8 -*-
"""Recolor leftover warm red/gold images that were missed by family-prefix pass.
Same deterministic hue-to-cool transform; keeps alpha/slicing intact."""
import os, numpy as np
from PIL import Image

ROOT=r"D:/unitystudy/project/小小RPG"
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
def tint(path,hue=195,sat=0.82):
    img=Image.open(path).convert('RGBA'); a=np.asarray(img).astype(np.float32)/255; alpha=a[...,3]
    h,s,v=rgb2hsv(a); w=np.clip((s-0.10)/0.35,0,1)
    hh=np.where(w>0.02,(hue+(h-hue)*0.12*(1-w))%360,hue)
    ss=np.clip(s*(0.3+0.6*w)*sat/0.82,0,1); vv=np.clip(v,0,1)
    out=hsv2rgb(hh,ss,vv)
    res=np.concatenate([np.clip(out*255,0,255),alpha[...,None]*255],-1).astype(np.uint8)
    Image.fromarray(res,'RGBA').save(path)

SP='Assets/Sprites'; RUI='Assets/Resources/UI'; RW='Assets/Resources/weapons'
targets={
 SP:['btn_close','exclamation_mark02','exclamation_mark03','exclamation_mark04','exclamation_mark05','exclamation_mark06','exclamation_mark07','target_critical','target_weak','UI_btn_shop','chestPremium2','lootCoin','lootRuby','shopProductCoins1','shopProductCoins2','shopProductCoins3','shopProductRubiesVideo','UI_lock_on','UI_reward_lootCoin','UI_reward_lootRuby','UI_reward_weapon07'],
 RUI:['ui_coin','UI_btn_shop','chestPremium2','lootCoin','lootRuby'],
}
n=0
for d,names in targets.items():
    if not os.path.isdir(d): continue
    for nm in names:
        p=os.path.join(d,nm+'.png')
        if os.path.exists(p): tint(p,195); n+=1
# all weapon subfolder extra pngs not yet touched
for fam in os.listdir(RW):
    d=os.path.join(RW,fam)
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.endswith('.png'): tint(os.path.join(d,f),195); n+=1
print('recolored leftovers:',n)
