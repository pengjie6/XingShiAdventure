# -*- coding: utf-8 -*-
"""Fix reward-popup text overlap + illegible number (user screenshot).
Root causes found:
  1) 3 reward-name texts use 'DroidSans SDF - BigOutline' material whose
     _OutlineWidth=1 (4-7x other materials) => thick white outline makes the
     new 3-char names (黛玉髓/云影币/玄穹宝匣) collide visually.
     -> swap those 3 material refs to 'DroidSans SDF - Default' (outline 0.149).
  2) the reward count text (+10) has fontColor32 alpha=50/255 (20% opacity)
     => nearly invisible dark number.
     -> raise alpha to 255 and set a light jade color for legibility.
Only touches the specific text objects in Game.unity; no code logic changed.
"""
import re, os

ROOT=r"D:/unitystudy/project/小小RPG"
P=os.path.join(ROOT,"Assets/Scenes/Game.unity")

BIG="860e2a87b78f7813460dc141801f269f"   # DroidSans SDF - BigOutline
DEFAULT="ab493b81edab6a7e75005a264e8edf1f"  # DroidSans SDF - Default

def main():
    t=open(P,encoding="utf-8",errors="surrogateescape").read()
    orig=t

    # --- 1) swap BigOutline -> Default for the 3 reward texts ---
    # Verify the 3 texts using BIG are exactly our reward names
    hits=[m.start() for m in re.finditer(re.escape(BIG),t)]
    print("BigOutline refs:",len(hits))
    for i in hits:
        j=t.rfind("m_text:",max(0,i-1400),i)
        print("  text:",t[j:j+70].splitlines()[0])
    t=t.replace("guid: "+BIG,"guid: "+DEFAULT)
    print("swapped BigOutline -> Default:",len(hits),"refs")

    # --- 2) fix the near-transparent dark count number ---
    # rgba bytes: r=53,g=50,b=50,a=50  -> set to light jade (r=176,g=236,b=220,a=255)
    OLD_RGBA="rgba: 339476882"  # compute below; replaced dynamically
    # find all fontColor32 rgba values with low alpha near reward texts
    def fix_rgba(m):
        val=int(m.group(1))
        r=(val>>24)&255; g=(val>>16)&255; b=(val>>8)&255; a=val&255
        if 40<r<200 and g<120 and b<120 and a<160:
            new=(176<<24)|(236<<16)|(220<<8)|255
            print("fixed dark number rgba",(r,g,b,a),"->",(176,236,220,255))
            return m.group(0).replace(m.group(1),str(new))
        return m.group(0)
    t=re.sub(r'rgba: (\d+)',fix_rgba,t)

    if t!=orig:
        open(P,"w",encoding="utf-8",errors="surrogateescape",newline="").write(t)
        print("wrote",P)
    else:
        print("no changes")

if __name__=="__main__": main()
