# -*- coding: utf-8 -*-
"""风崖追逐云影 recolor — convert sprite families / UI / weapons from the previous
青灰山岩 look to a DARKER dai-qing (deep teal-indigo) + cloud-sea mist palette.
Distinct from the 御风 grey-slate/jade version: hues pushed deeper into teal/indigo,
higher saturation on cloud-shadow families, misty silver-white preserved as negative space.
Deterministic per-pixel HSV transform => all animation frames in a family stay consistent.
Shapes / alpha / Unity slicing untouched. No watermark.
"""
import os
import numpy as np
from PIL import Image

ROOT = r"D:/unitystudy/project/小小RPG"
SP = os.path.join(ROOT, "Assets", "Sprites")
RW = os.path.join(ROOT, "Assets", "Resources", "weapons")
RUI = os.path.join(ROOT, "Assets", "Resources", "UI")
HERO = os.path.join(ROOT, "Assets", "Resources", "heroes")

def rgb2hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=np.max(a[...,:3],axis=-1); mn=np.min(a[...,:3],axis=-1); df=mx-mn
    h=np.zeros_like(mx); m=df>1e-6
    rm=m&(mx==r); gm=m&(mx==g)&~rm; bm=m&(mx==b)&~rm
    h[rm]=(60*((g-b)/df)%360)[rm]
    h[gm]=(60*((b-r)/df)+120)[gm]
    h[bm]=(60*((r-g)/df)+240)[bm]
    s=np.where(mx>1e-6,df/np.maximum(mx,1e-6),0)
    return h,s,mx

def hsv2rgb(h,s,v):
    h=h%360; c=v*s; x=c*(1-np.abs((h/60)%2-1)); m=v-c; z=np.zeros_like(h)
    conds=[h<60,h<120,h<180,h<240,h<300,h>=300]
    picks=[(c,x,z),(x,c,z),(z,c,x),(z,x,c),(x,z,c),(c,z,x)]
    rgb=np.zeros(h.shape+(3,)); done=np.zeros(h.shape,bool)
    for cd,p in zip(conds,picks):
        mm=cd&~done
        for i in range(3): rgb[...,i][mm]=p[i][mm]
        done|=mm
    return rgb+m[...,None]

def recolor_to(path, target_hue, sat=0.9, val=1.0, preserve_light=False):
    if not os.path.exists(path): return False
    img=Image.open(path).convert("RGBA")
    a=np.asarray(img).astype(np.float32)/255.0
    alpha=a[...,3]
    h,s,v=rgb2hsv(a)
    if preserve_light:
        w=np.clip((s-0.10)/0.32,0,1)
        hue=np.where(w>0.02,(target_hue + (h-target_hue)*0.10*(1-w))%360,target_hue)
        s=np.clip(s*(0.40+0.55*w),0,1)
    else:
        hue=(target_hue + (h-target_hue)*0.08)%360
        s=np.clip(s*sat,0,1)
    v=np.clip(v*val,0,1)
    out=hsv2rgb(hue,s,v)
    res=np.concatenate([np.clip(out*255,0,255),alpha[...,None]*255],axis=-1).astype(np.uint8)
    Image.fromarray(res,"RGBA").save(path)
    return True

# DEEP dai-qing cloud-cliff palette: 195-250 (teal->indigo) + 165-185 (mist jade).
# Darker & more saturated than the previous 160-230 slate/jade version.
FAMILY_HUE = {
    "hero00_":222, "knight0":225, "knight1":232, "trompettiste":214,
    "chest_":214, "chest_locked":214, "unlock_chest_anim":196,
    "acorn_":200, "dragon_":238, "eye_":246, "fishman_":208, "frog_":178,
    "ghost_":196, "leech_":228, "mushroom_":180, "toxic_mushroom":240,
    "salamander":218, "skeleton_":212, "snake_":198, "spider":230,
    "strawberry":182, "woodlog_":210, "petrified":208, "petrifying_spell":208,
    "explosion":200, "impact0":200, "flame0":196, "critical_hit":194, "w_arrow_hit":200,
    "heal_fx":172, "splash":206, "underwater":206, "toxic_gaz":240,
    "critical_anim":214, "miss_anim":214, "weak_anim":214, "rays":198, "sparkling":182,
    "attack_ico":198, "coin_ico":182, "ruby_ico":214, "heart_ico":178,
    "heart_empty":210, "heart_full":178, "lootCoin":182, "lootCoinsPack01":182,
    "lootCoinsPack02":182, "lootCoinsPack03":182, "lootKey":200, "lootKingToken":214,
    "lootLife":172, "cards_item_":196, "UI_ads_ico":190, "UI_surprise_ico":182,
    "UI_reward_questionmark":208, "UI_chest_box":212, "ico_skull_border":222,
    "exclamation_mark01":208, "UI_mini_arrow":198, "UI_pink_arrow":178,
    "upgrade_available":176, "Bomb":222, "UI_cards_mini":196, "UI_price_badge":212,
    "UI_round_counter":214, "UI_mission_banner":212, "UI_bubble":208,
    "btn_blue_large":220, "btn_buy":214, "btn_buy_large":214, "btn_options":214,
    "btn_pause":214, "btn_upgrade":214, "btn_disabled":222, "tab_selected":196,
    "header_footer":222, "popup_slice9":222, "slice9_popup":222, "popup_weapons":222,
    "popup_weapons_small":222, "UI_weapon_menu_bg":220, "InputFieldBackground":222,
    "notification":214, "box":222, "square_round":222, "box_header":214,
    "UI_weapon_bg":222, "UI_weapon_attk_box":222, "UI_weapon_empty":222,
    "UI_weapon_selected_bg":196, "KT_bar_bg":222, "KT_bar_fill":182, "KT_bar_box":200,
    "UI_lifebar":222, "UI_lifebar_monster":214, "roundedBar":222, "boxWhite":222,
    "UI_vignette":230, "UI_vignette_empty":230, "box_shadow":230, "target_triangle":196,
    "SpiderAttack":230, "France":222, "United-Kingdom":222,
}

RUI_HUE = {
    "UI_chest_ico":212, "chestAds":208, "UI_shop_chest03":214, "UI_reward_hero00":222,
    "shopProductRubies5":214, "btn_red":214, "btn_selection":196, "play_button":182,
    "UI_weaponStatusOverlay":208, "UI_weaponStatusRepair":200, "UI_weaponStatusClock":214,
    "UI_weaponStatusUpgrade":176,
}

WEAPON_HUES = {"weapon01":200,"weapon02":182,"weapon03":214,"weapon04":230,
    "weapon04bomb":196,"weapon05":214,"weapon06":240,"weapon07":190,
    "weapon08":222,"weapon09":210}

def main():
    n=0
    sp_files=sorted(os.listdir(SP))
    for f in sp_files:
        if not f.endswith(".png"): continue
        hit=None
        for pref in sorted(FAMILY_HUE,key=len,reverse=True):
            if f.startswith(pref): hit=pref; break
        if hit is None: continue
        if recolor_to(os.path.join(SP,f),FAMILY_HUE[hit],preserve_light=True): n+=1
    print("sprites:",n)
    w=0
    for fam,hue in WEAPON_HUES.items():
        d=os.path.join(RW,fam)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".png"):
                if recolor_to(os.path.join(d,f),hue,sat=0.9): w+=1
    print("weapons:",w,"total:",n+w)
    u=0
    for f in sorted(os.listdir(RUI)):
        if not f.endswith(".png"): continue
        stem=f[:-4]
        pref=None
        for k in sorted(RUI_HUE,key=len,reverse=True):
            if stem.startswith(k): pref=k; break
        if pref and recolor_to(os.path.join(RUI,f),RUI_HUE[pref],preserve_light=True): u+=1
    print("Resources/UI:",u,"total:",n+w+u)
    h=0
    for f in sorted(os.listdir(HERO)):
        if f.endswith(".png") and recolor_to(os.path.join(HERO,f),222,preserve_light=True): h+=1
    # Resources/monsters UI portraits
    RM=os.path.join(ROOT,"Assets","Resources","monsters")
    if os.path.isdir(RM):
        for f in sorted(os.listdir(RM)):
            if f.endswith(".png") and recolor_to(os.path.join(RM,f),214,preserve_light=True): h+=1
    print("heroes+monsterUI:",h,"GRAND TOTAL:",n+w+u+h)

if __name__=="__main__": main()
