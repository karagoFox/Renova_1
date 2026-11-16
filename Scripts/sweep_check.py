# -*- coding: utf-8 -*-
"""Контроль: не осталось ли примитивных труб/перил/кабелей −4 (кроме защищённых)."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
import re
left = []
for a in d:
    lab = a['label']
    f = a.get('folder') or ''
    if '_M2' in f or '_M3' in f:
        continue
    if lab.startswith('К09'):
        continue
    if (re.match(r'К\d\d_Труба', lab) or re.match(r'(Магистраль|Потолок_Труба|Потолок_Кабель)_', lab)
            or re.search(r'К\d\d_Перила', lab) or re.search(r'К\d\d_Поручень', lab)):
        refs = call("find_actors", {"name": lab, "tag": "", "collision_channels": []})["returnValue"]
        if refs:
            left.append(lab)
print("осталось примитивов:", len(left))
for lab in left[:40]:
    print(" ", lab)
