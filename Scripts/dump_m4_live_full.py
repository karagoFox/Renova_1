# -*- coding: utf-8 -*-
"""Полный живой дамп -4: все акторы с метками и границами (2026-11-14)."""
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

refs = call(SCENE, "find_actors", {"name": "", "tag": "", "collision_channels": []})["returnValue"]
print("refs:", len(refs), flush=True)

n = 0
with open(r"E:\Games-with-AI\Renova 5.8\Scripts\m4_live_full_2026-11-14.json", 'w', encoding='utf-8') as f:
    f.write('[\n')
    first = True
    for i, ref in enumerate(refs):
        try:
            lab = call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
            tr = call(ACT, "get_actor_transform", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}, "only_colliding_components": False})["returnValue"]
        except Exception as e:
            print(i, "skip:", e, flush=True)
            continue
        rec = {"label": lab, "loc": tr["location"], "rot": tr["rotation"], "scale": tr["scale"],
               "min": b["min"], "max": b["max"]}
        f.write(('' if first else ',\n') + json.dumps(rec, ensure_ascii=False))
        f.flush()
        first = False
        n += 1
        if n % 200 == 0:
            print("done:", n, flush=True)
    f.write('\n]\n')
print("TOTAL:", n, flush=True)
