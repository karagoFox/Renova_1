# -*- coding: utf-8 -*-
"""Пост-проверка сети: дамп новых АМ_Сеть_M1_Запад / M2_R8 / Спуск_* и схема."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"


def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout[-300:]} {p.stderr[-300:]}")
    return json.loads(p.stdout).get("returnValue")


out = []
for pattern in ("АМ_Сеть_M1_Запад", "АМ_Сеть_M1_Спуск_R14",
                "АМ_Сеть_M2_R8", "АМ_Сеть_M2_Спуск_R8"):
    refs = call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})
    for r in refs:
        lb = call(ACT, "get_label", {"actor": r})
        xf = call(ACT, "get_actor_transform", {"actor": r})
        b = call(ACT, "get_actor_bounds", {"actor": r})
        out.append({"label": lb,
                    "loc": xf["location"],
                    "bb": {"min": b["min"], "max": b["max"]}})
        print(lb, "loc=", {k: round(v, 1) for k, v in xf["location"].items()},
              "bb_x=", round(b["min"]["x"], 1), round(b["max"]["x"], 1),
              "bb_y=", round(b["min"]["y"], 1), round(b["max"]["y"], 1),
              "bb_z=", round(b["min"]["z"], 1), round(b["max"]["z"], 1))
json.dump(out, open(r"E:\Games-with-AI\Renova 5.8\Scripts\verify_net2.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("saved", len(out))
