# -*- coding: utf-8 -*-
"""Дамп трансформов и границ объектов R9 (АМ_09_*) + уголков pipe04 владельца."""
import json, subprocess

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

def label_of(ref):
    return call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]

rows = []
for pat in ("АМ_09_",):
    for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
        lab = label_of(ref)
        if not lab.startswith("АМ_09_"):
            continue
        t = call(ACT, "get_actor_transform", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
        b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}, "only_colliding_components": False})["returnValue"]
        rows.append({
            "label": lab,
            "loc": t["location"], "rot": t["rotation"], "scale": t["scale"],
            "min": b["min"], "max": b["max"],
        })
        print(lab, "| loc", {k: round(v,1) for k,v in t["location"].items()},
              "| rot", {k: round(v,1) for k,v in t["rotation"].items()},
              "| scale", {k: round(v,3) for k,v in t["scale"].items()}, flush=True)

json.dump(rows, open('Scripts/r9_live_full.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('всего:', len(rows), flush=True)
