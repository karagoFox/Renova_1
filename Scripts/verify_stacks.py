# -*- coding: utf-8 -*-
"""Проверка штабелей: каждый ярус либо на полу, либо на ярусе ниже (зазор < 1 см)."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACTOR = "editor_toolset.toolsets.actor.ActorTools"

def call(toolset, tool, args):
    p = subprocess.run(["python", UE, "call", toolset, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

plan = json.load(open('Scripts/art_pass_plan.json', encoding='utf-8'))
groups = {}
for rec in plan:
    lab = rec['old_label']
    if lab[-1].isdigit():
        groups.setdefault((round(rec['loc'][0]), round(rec['loc'][1])), []).append(rec)

bad = 0
for key, recs in sorted(groups.items()):
    if len(recs) < 2:
        continue
    recs = sorted(recs, key=lambda r: r['loc'][2])
    tiers = []
    for rec in recs:
        nl = 'А' + rec['old_label'][1:]
        found = call(SCENE, "find_actors", {"name": nl, "tag": "", "collision_channels": []})["returnValue"]
        if not found:
            print(f"ОТСУТСТВУЕТ {nl}")
            bad += 1
            continue
        bb = call(ACTOR, "get_actor_bounds", {"actor": {"refPath": found[0]["refPath"]}})["returnValue"]
        tiers.append((nl, bb["min"]["z"], bb["max"]["z"]))
    for i in range(1, len(tiers)):
        gap = tiers[i][1] - tiers[i - 1][2]
        ok = abs(gap) < 1.0
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'ПЛОХО'} {tiers[i][0]}: зазор к нижнему {gap:+.1f} см")
print(f"\nпроблем: {bad}")
