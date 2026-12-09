# -*- coding: utf-8 -*-
"""Diagnose text corruption: compare current vs backup decoded texts."""
import os, re, subprocess

ROOT=r"D:/unitystudy/project/小小RPG"
BK=open(os.path.join(ROOT,"_gen_tmp","_last_backup_path.txt")).read().strip()

def texts(p):
    if not os.path.exists(p): return []
    t=open(p,encoding="utf-8",errors="replace").read()
    out=[]
    for m in re.findall(r'm_text:\s*"((?:[^"\\]|\\.)*)"',t):
        d=re.sub(r"\\u([0-9A-Fa-f]{4})",lambda x:chr(int(x.group(1),16)),m)
        d=d.replace("\\n","\n")
        if d.strip(): out.append(d)
    return out

files=["Assets/Resources/UI/ShopBox.prefab","Assets/Resources/UI/ShopChestBox.prefab",
       "Assets/Resources/UI/WorldPage.prefab","Assets/Scenes/Game.unity",
       "Assets/Resources/UI/RewardsPanel.prefab"]
for f in files:
    cur=texts(os.path.join(ROOT,f))
    bk=texts(os.path.join(ROOT,BK,f))
    print("="*60)
    print(f)
    print("  CURRENT:",cur[:25])
    print("  BACKUP :",bk[:25])
