# -*- coding: utf-8 -*-
"""Дамп дверей, шахты лифта и стен с границами (инкрементальная запись)."""
import json, subprocess, sys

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

def dump_section(pattern, pred, out):
    refs = call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})["returnValue"]
    rows, n = [], 0
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n')
        first = True
        for ref in refs:
            try:
                lab = label_of(ref)
            except Exception:
                continue
            if not pred(lab):
                continue
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}, "only_colliding_components": False})["returnValue"]
            row = {"label": lab, "min": b["min"], "max": b["max"]}
            f.write(('' if first else ',\n') + json.dumps(row, ensure_ascii=False))
            f.flush()
            first = False
            n += 1
        f.write('\n]\n')
    print(f"{out}: {n}", flush=True)

dump_section("BP_Door", lambda l: l.startswith("BP_Door"), "Scripts/diag_doors_bounds.json")
dump_section("К02_Шахта", lambda l: l.startswith("К02_Шахта"), "Scripts/diag_shaft_bounds.json")
dump_section("Стена", lambda l: l.startswith(("П_Стена", "Стена", "Коридор_Стена")), "Scripts/diag_walls_bounds.json")
print("done", flush=True)
