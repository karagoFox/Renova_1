# -*- coding: utf-8 -*-
"""Удаление старых одиночных труб/кабелей −4, не имеющих маршрута (заменены системами АТ_).
НЕ трогает: К09_Труба_обломанная, К14_Труба_лежит (обломки), CeilingLines (потолочные), перила."""
import json, subprocess, os, re

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

PATTERNS = [
    (re.compile(r'^К\d\d_Труба_(толстая|средняя|тонкая)(_\d+)?$'), 'трубы комнат'),
    (re.compile(r'^Кор_(Труба|Кабель)(_\d+)?$'), 'коридорные одиночные'),
    (re.compile(r'^Магистраль_R\d\d$'), 'магистрали блокаута'),
]
KEEP = {'К09_Труба_обломанная', 'К14_Труба_лежит'}

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
labels = set()
for a in d:
    f = a.get('folder') or ''
    if '_M2' in f or '_M3' in f:
        continue
    lab = a['label']
    for pat, _ in PATTERNS:
        if pat.match(lab) and lab not in KEEP:
            labels.add(lab)

removed = 0
missing = []
for lab in sorted(labels):
    refs = call("find_actors", {"name": lab, "tag": "", "collision_channels": []})["returnValue"]
    if not refs:
        missing.append(lab)
        continue
    for ref in refs:
        call("remove_from_scene", {"actor": ref})
        removed += 1
    print(f"удалён {lab} (x{len(refs)})")
print(f"\nвсего удалено акторов: {removed}, не найдено: {missing}")
