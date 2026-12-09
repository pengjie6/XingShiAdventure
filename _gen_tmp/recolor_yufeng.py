# -*- coding: utf-8 -*-
"""御风跨越险途 recolor — convert sprite families / UI icons / weapons from the
old crimson/gold theme to a cool slate / jade / silver 御风攀登 palette.
Each family gets its OWN target hue (keeps monster/hero distinguishability), but
all hues live in the cool blue-green-gray range => unified wind-climbing look.
Deterministic per-pixel HSV transform => every animation frame in a family stays
pixel-consistent. Shapes / alpha / Unity slicing untouched. No watermark.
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

def recolor_to(path, target_hue, sat=0.85, val=1.0, preserve_light=False):
    """Map all pixels' hue toward target_hue but keep luminance variation.
    preserve_light: gray/low-sat pixels keep near-neutral (silver), else full tint.
    """
    if not os.path.exists(path): return False
    img=Image.open(path).convert("RGBA")
    a=np.asarray(img).astype(np.float32)/255.0
    alpha=a[...,3]
    h,s,v=rgb2hsv(a)
    if preserve_light:
        # keep low-sat pixels neutral-ish (silver rock), tint saturated pixels
        w=np.clip((s-0.12)/0.35,0,1)
        hue=np.where(w>0.02,(target_hue + (h-target_hue)*0.12*(1-w))%360,target_hue)
        s2=np.clip(s*(0.35+0.55*w),0,1)
        s=s2
    else:
        hue=(target_hue + (h-target_hue)*0.10)%360
        s=np.clip(s*sat,0,1)
    v=np.clip(v*val,0,1)
    out=hsv2rgb(hue,s,v)
    res=np.concatenate([np.clip(out*255,0,255),alpha[...,None]*255],axis=-1).astype(np.uint8)
    Image.fromarray(res,"RGBA").save(path)
    return True

def files(prefixes, folder=SP):
    out=[]
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".png"): continue
        for p in prefixes:
            if f.startswith(p): out.append(os.path.join(folder,f)); break
    return out

# cool palette (hue degrees). All in 160-230 (cyan/teal/blue/indigo) + silver-gray.
FAMILY_HUE = {
    "hero00_":205, "knight0":205, "knight1":212, "trompettiste":198,  # hero & knights -> slate blue
    "chest_":200, "chest_locked":200, "unlock_chest_anim":185,        # chests -> blue-slate
    "acorn_":190, "dragon_":215, "eye_":225, "fishman_":195, "frog_":170,
    "ghost_":180, "leech_":210, "mushroom_":168, "toxic_mushroom":220,
    "salamander":205, "skeleton_":200, "snake_":185, "spider":210,
    "strawberry":172, "woodlog_":198, "petrified":195, "petrifying_spell":195,
    "explosion":190, "impact0":190, "flame0":188, "critical_hit":185, "w_arrow_hit":190,
    "heal_fx":165, "splash":195, "underwater":195, "toxic_gaz":220,
    "critical_anim":200, "miss_anim":200, "weak_anim":200, "rays":190, "sparkling":175,
    "attack_ico":190, "coin_ico":175, "ruby_ico":200, "heart_ico":172,
    "heart_empty":198, "heart_full":172, "lootCoin":175, "lootCoinsPack01":175,
    "lootCoinsPack02":175, "lootCoinsPack03":175, "lootKey":190, "lootKingToken":200,
    "lootLife":165, "cards_item_":185, "UI_ads_ico":180, "UI_surprise_ico":175,
    "UI_reward_questionmark":195, "UI_chest_box":198, "ico_skull_border":205,
    "exclamation_mark01":195, "UI_mini_arrow":190, "UI_pink_arrow":172,
    "upgrade_available":170, "Bomb":205, "UI_cards_mini":185, "UI_price_badge":198,
    "UI_round_counter":200, "UI_mission_banner":198, "UI_bubble":195,
    # structural UI -> silver/slate
    "btn_blue_large":202, "btn_buy":200, "btn_buy_large":200, "btn_options":200,
    "btn_pause":200, "btn_upgrade":200, "btn_disabled":205, "tab_selected":185,
    "header_footer":205, "popup_slice9":205, "slice9_popup":205, "popup_weapons":205,
    "popup_weapons_small":205, "UI_weapon_menu_bg":202, "InputFieldBackground":205,
    "notification":200, "box":205, "square_round":205, "box_header":200,
    "UI_weapon_bg":205, "UI_weapon_attk_box":205, "UI_weapon_empty":205,
    "UI_weapon_selected_bg":185, "KT_bar_bg":205, "KT_bar_fill":175, "KT_bar_box":190,
    "UI_lifebar":205, "UI_lifebar_monster":200, "roundedBar":205, "boxWhite":205,
    "UI_vignette":210, "UI_vignette_empty":210, "box_shadow":210, "target_triangle":185,
    "SpiderAttack":210, "France":205, "United-Kingdom":205,
}

# Resources/UI family
RUI_HUE = {
    "UI_chest_ico":198, "chestAds":195, "UI_shop_chest03":200, "UI_reward_hero00":205,
    "shopProductRubies5":200, "btn_red":200, "btn_selection":185, "play_button":175,
    "UI_weaponStatusOverlay":195, "UI_weaponStatusRepair":190, "UI_weaponStatusClock":200,
    "UI_weaponStatusUpgrade":170,
}

WEAPON_HUES = {"weapon01":190,"weapon02":175,"weapon03":200,"weapon04":210,
    "weapon04bomb":185,"weapon05":200,"weapon06":215,"weapon07":180,
    "weapon08":205,"weapon09":195}

def main():
    n=0
    # sprites in Assets/Sprites — longest prefix wins, each file processed once
    sp_files=sorted(os.listdir(SP))
    for f in sp_files:
        if not f.endswith(".png"): continue
        hit=None
        for pref in sorted(FAMILY_HUE,key=len,reverse=True):
            if f.startswith(pref): hit=pref; break
        if hit is None: continue
        if recolor_to(os.path.join(SP,f),FAMILY_HUE[hit],preserve_light=True): n+=1
    print("sprites:",n)
    # weapons
    w=0
    for fam,hue in WEAPON_HUES.items():
        d=os.path.join(RW,fam)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if f.endswith(".png"):
                if recolor_to(os.path.join(d,f),hue,sat=0.85): w+=1
    print("weapons:",w,"total:",n+w)
    # Resources/UI
    u=0
    for f in sorted(os.listdir(RUI)):
        if not f.endswith(".png"): continue
        stem=f[:-4]
        pref=None
        for k in sorted(RUI_HUE,key=len,reverse=True):
            if stem.startswith(k): pref=k; break
        if pref and recolor_to(os.path.join(RUI,f),RUI_HUE[pref],preserve_light=True): u+=1
    print("Resources/UI:",u,"total:",n+w+u)
    # hero portraits
    h=0
    for f in sorted(os.listdir(HERO)):
        if f.endswith(".png") and recolor_to(os.path.join(HERO,f),205,preserve_light=True): h+=1
    print("heroes:",h,"GRAND TOTAL:",n+w+u+h)

if __name__=="__main__": main()
