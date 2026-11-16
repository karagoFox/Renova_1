# -*- coding: utf-8 -*-
"""Живой дамп всех АМ_Сеть_* (после перекладки) для схемы сверху."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"


def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(p.stdout[-300:])
    return json.loads(p.stdout).get("returnValue")


refs = call(SCENE, "find_actors", {"name": "АМ_Сеть", "tag": "", "collision_channels": []})
out = []
for r in refs:
    lb = call(ACT, "get_label", {"actor": r})
    xf = call(ACT, "get_actor_transform", {"actor": r})
    out.append({"label": lb, "loc": xf["location"], "rot": xf["rotation"], "scale": xf["scale"]})
json.dump(out, open(r"E:\Games-with-AI\Renova 5.8\Scripts\m4_net_after.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("saved", len(out))
