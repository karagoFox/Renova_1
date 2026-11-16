# -*- coding: utf-8 -*-
"""Контроль v2: точное совпадение метки (get_label), без подстрочных ложных срабатываний."""
import json, subprocess, re

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
labels = []
for a in d:
    lab = a['label']
    f = a.get('folder') or ''
    if '_M2' in f or '_M3' in f:
        continue
    if lab.startswith('К09'):
        continue
    if (re.match(r'К\d\d_Труба', lab) or re.match(r'(Магистраль|Потолок_Труба|Потолок_Кабель)_', lab)
            or re.search(r'К\d\d_Перила', lab) or re.search(r'К\d\d_Поручень', lab)):
        if lab not in labels:
            labels.append(lab)
print("уникальных меток:", len(labels))

left = []
for lab in labels:
    refs = call(SCENE, "find_actors", {"name": lab, "tag": "", "collision_channels": []})["returnValue"]
    for ref in refs:
        try:
            cur = call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
        except Exception:
            continue
        if cur == lab:
            left.append(lab)
            break
print("осталось примитивов (точное совпадение):", len(left))
for lab in left:
    print(" ", lab)
