# -*- coding: utf-8 -*-
"""Геометрия стыковки уголков с трубами в R9: bounds и перекрытия."""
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

def bounds(pat):
    refs = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    out = []
    for ref in refs:
        lab = call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
        b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
        out.append((lab, {k: [round(b["min"][k], 0), round(b["max"][k], 0)] for k in ("x", "y", "z")}))
    return out

for pat in ("АМ_09_0_", "АМ_09_1_"):
    print("=== " + pat)
    for lab, bb in bounds(pat):
        xs, ys, zs = bb["x"], bb["y"], bb["z"]
        print(f"{lab:28s} x[{xs[0]:6.0f},{xs[1]:6.0f}] y[{ys[0]:6.0f},{ys[1]:6.0f}] z[{zs[0]:6.0f},{zs[1]:6.0f}]")
