# -*- coding: utf-8 -*-
"""Fit generated cloud-cliff backgrounds back to the EXACT original pixel sizes.
Some scenes hardcode SpriteRenderer m_Size (924x1298 @PPU100) and prefabs use
m_PreserveAspect, so changing pixel dimensions causes black bars / distortion.
Center-crop (not stretch) to keep the cliff subject intact.
"""
import os
from PIL import Image, ImageOps

ROOT=r"D:/unitystudy/project/小小RPG"
RAW=os.path.join(ROOT,"_gen_tmp","raw_fengya")

JOBS=[
 ("bg_w00","Assets/Sprites/bg_w00.png",(924,1298)),
 ("bg_w01","Assets/Sprites/bg_w01.png",(924,1298)),
 ("bg_w02","Assets/Sprites/bg_w02.png",(924,1298)),
 ("bg_w00_menu","Assets/Resources/world/bg_w00_menu.png",(924,1298)),
 ("bg_w01_menu","Assets/Resources/world/bg_w01_menu.png",(924,1298)),
 ("bg_w02_menu","Assets/Resources/world/bg_w02_menu.png",(924,1298)),
 ("Background","Assets/Sprites/Background.png",(384,672)),
]

def main():
    n=0
    for name,dst,size in JOBS:
        src=os.path.join(RAW,name+".png")
        if not os.path.exists(src):
            print("MISSING",src); continue
        im=Image.open(src).convert("RGB")
        out=ImageOps.fit(im,size,method=Image.LANCZOS,centering=(0.5,0.42))
        out.save(os.path.join(ROOT,dst),"PNG")
        print("fit",name,"->",dst,size); n+=1
    print("backgrounds fitted:",n)

if __name__=="__main__": main()
