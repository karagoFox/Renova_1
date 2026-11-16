# -*- coding: utf-8 -*-
"""Дамп трубных объектов R9 (−4): АМ_09_*, АТ_09_*, К09-трубы — метка/папка/трансформ."""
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

out = []
seen = set()
for pat in ("АМ_09_", "АТ_09_"):
    refs = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    for ref in refs:
        rp = ref["refPath"]
        if rp in seen:
            continue
        seen.add(rp)
        lab = call(ACT, "get_label", {"actor": {"refPath": rp}})["returnValue"]
        tr = call(ACT, "get_actor_transform", {"actor": {"refPath": rp}})["returnValue"]
        out.append({"label": lab, "loc": [tr["location"][k] for k in ("x","y","z")],
                    "rot": [tr["rotation"][k] for k in ("pitch","yaw","roll")],
                    "scale": [tr["scale"][k] for k in ("x","y","z")]})

json.dump(out, open('Scripts/r9_pipes_live.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("записано:", len(out))
for a in sorted(out, key=lambda a: a['label']):
    L = [round(v,1) for v in a['loc']]
    R = a['rot']
    S = a['scale']
    print(f"{a['label']:32s} loc={L} rot={R} scale={[round(s,3) for s in S]}")
