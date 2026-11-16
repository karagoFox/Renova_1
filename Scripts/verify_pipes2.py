# -*- coding: utf-8 -*-
"""Проверка посадки перегенерированных труб: bounds + фото."""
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
    # IMAGE-строки в конце отрезаем
    if '\n' in out.strip():
        out = out.split('\n')[0]
    return json.loads(out)

for lab in ("АМ_12_0_Труба_0_0", "АМ_12_0_Стояк_0_a", "АМ_12_0_Кабель_0", "АМ_12_0_Отвод_0_0_0", "АМ_12_0_Узел_0_a_0"):
    refs = call(SCENE, "find_actors", {"name": lab, "tag": "", "collision_channels": []})["returnValue"]
    if not refs:
        print(lab, "НЕ НАЙДЕН")
        continue
    ref = {"refPath": refs[0]["refPath"]}
    b = call(ACT, "get_actor_bounds", {"actor": ref})["returnValue"]
    size = (round(b["max"]["x"]-b["min"]["x"],1), round(b["max"]["y"]-b["min"]["y"],1), round(b["max"]["z"]-b["min"]["z"],1))
    print(f"{lab}: size XYZ = {size}")

# фото: фокус на горизонтальную трубу R12
refs = call(SCENE, "find_actors", {"name": "АМ_12_0_Труба_0_0", "tag": "", "collision_channels": []})["returnValue"]
if refs:
    call(APP, "FocusOnActors", {"actors": [{"refPath": refs[0]["refPath"]}], "duration": 0.0})
    call(APP, "CaptureEditorImage", {})
    print("фото снято")
