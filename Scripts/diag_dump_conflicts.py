# -*- coding: utf-8 -*-
"""Дамп трубных объектов АМ_*, дверей и шахты лифта с границами — для диагностики конфликтов."""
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
    out = p.stdout
    if '\n' in out.strip():
        out = out.split('\n')[0]
    return json.loads(out)

def label_of(ref):
    return call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]

def dump(refs, out):
    rows = []
    for ref in refs:
        lab = label_of(ref)
        b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}, "only_colliding_components": False})["returnValue"]
        rows.append({"label": lab, "min": b["min"], "max": b["max"]})
    json.dump(rows, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(out, len(rows))

# все АМ_ объекты
refs = call(SCENE, "find_actors", {"name": "АМ_", "tag": "", "collision_channels": []})["returnValue"]
pipe_refs = [r for r in refs if label_of(r).startswith("АМ_")]
dump(pipe_refs, "Scripts/diag_pipes_bounds.json")

# двери
refs = call(SCENE, "find_actors", {"name": "BP_Door", "tag": "", "collision_channels": []})["returnValue"]
door_refs = [r for r in refs if label_of(r).startswith("BP_Door")]
dump(door_refs, "Scripts/diag_doors_bounds.json")

# шахта лифта и стены Structures
refs = call(SCENE, "find_actors", {"name": "К02_Шахта", "tag": "", "collision_channels": []})["returnValue"]
shaft_refs = [r for r in refs if label_of(r).startswith("К02_Шахта")]
dump(shaft_refs, "Scripts/diag_shaft_bounds.json")

# стены (для проверки проходов сквозь стены): кубы из System/Structures
refs = call(SCENE, "find_actors", {"name": "Стена", "tag": "", "collision_channels": []})["returnValue"]
wall_refs = [r for r in refs if label_of(r).startswith(("П_Стена", "Стена"))]
dump(wall_refs, "Scripts/diag_walls_bounds.json")
print("done")
