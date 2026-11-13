# -*- coding: utf-8 -*-
"""Проверка замены: все 64 новых актора на месте, старых примитивов не осталось."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        return None
    return json.loads(p.stdout)

plan = json.load(open('Scripts/art_pass_plan.json', encoding='utf-8'))
miss_new, miss_old = [], []
for rec in plan:
    nl = ('А' + rec['old_label'][1:]) if rec['old_label'].startswith('К') else ('А_' + rec['old_label'])
    new = call("find_actors", {"name": nl, "tag": "", "collision_channels": []})
    if not new or not new["returnValue"]:
        miss_new.append(nl)
    old = call("find_actors", {"name": rec['old_label'], "tag": "", "collision_channels": []})
    if old and old["returnValue"]:
        miss_old.append(rec['old_label'])

print(f"новых на месте: {len(plan) - len(miss_new)}/{len(plan)}")
if miss_new: print("НЕТ НОВЫХ:", miss_new)
print(f"старых осталось: {len(miss_old)}")
if miss_old: print("ОСТАЛИСЬ:", miss_old)

# состав папок Art
for room in sorted(set(r['room'] for r in plan)):
    r = call("get_actors_in_folder", {"folder_path": f"Art/Room_{room}"})
    n = len(r["returnValue"]) if r else "?"
    print(f"Art/Room_{room}: {n} акторов")
