# -*- coding: utf-8 -*-
"""Целевой живой дамп -4 (2026-11-14): стены, потолки, двери, шахта, отстойник,
вода, перила, мостики, АМ_-трубы/перила/кабели, оборудование. С границами."""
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

PATTERNS = [
    "LevelBorder", "Потолок", "Дверь", "К02_", "К06_", "К01_", "К05_",
    "П_Вода", "П_Бассейн", "П_Канал", "Магистраль", "АМ_",
    "Насос", "Бак", "Фильтр", "Коллектор", "Компрессор", "Вентиль",
]

seen = {}
for pat in PATTERNS:
    refs = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    print(pat, "refs:", len(refs), flush=True)
    for ref in refs:
        rp = ref["refPath"]
        if rp in seen:
            continue
        try:
            lab = call(ACT, "get_label", {"actor": {"refPath": rp}})["returnValue"]
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": rp}, "only_colliding_components": False})["returnValue"]
        except Exception as e:
            print("  skip:", e, flush=True)
            continue
        seen[rp] = {"label": lab, "min": b["min"], "max": b["max"]}

out = r"E:\Games-with-AI\Renova 5.8\Scripts\m4_struct_2026-11-14.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(list(seen.values()), f, ensure_ascii=False, indent=1)
print("TOTAL:", len(seen), flush=True)
