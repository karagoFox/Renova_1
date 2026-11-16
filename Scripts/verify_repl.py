# -*- coding: utf-8 -*-
"""Проверка заменённых магистралей и перил: bounds + фото перил."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"
APP = "EditorToolset.EditorAppToolset"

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

# собираем примеры заменённых объектов
samples = []
for pat in ("АМ_Магистраль_", "АМ_Потолок_Труба_", "АМ_Потолок_Кабель_", "АМ_К03_Перила_", "АМ_К08_Перила_", "АМ_К12_Поручень_"):
    found = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    if found:
        samples.append((pat, found[0]))

for pat, ref in samples:
    b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
    size = (round(b["max"]["x"]-b["min"]["x"],1), round(b["max"]["y"]-b["min"]["y"],1), round(b["max"]["z"]-b["min"]["z"],1))
    print(f"{pat}*: size = {size}")

# фото перил R08 (бассейн)
refs = []
for pat in ("АМ_К08_Перила_", "АМ_К08_Поручень_"):
    found = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    refs += found[:4]
if refs:
    call(APP, "FocusOnActors", {"actors": refs[:8], "duration": 0.0})
    call(APP, "CaptureEditorImage", {})
    print("фото перил снято, актёров:", len(refs))
