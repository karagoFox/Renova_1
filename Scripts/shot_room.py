# -*- coding: utf-8 -*-
"""Общий план трубной стены: фокус на несколько актёров комнаты."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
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

names = ["АМ_12_0_Труба_0_0", "АМ_12_0_Труба_0_2", "АМ_12_0_Стояк_0_a", "АМ_12_0_Стояк_0_b",
         "АМ_12_0_Кабель_0", "АМ_12_1_Труба_0_0"]
refs = []
for n in names:
    found = call(SCENE, "find_actors", {"name": n, "tag": "", "collision_channels": []})["returnValue"]
    if found:
        refs.append({"refPath": found[0]["refPath"]})
print("фокус на", len(refs), "акторах")
if refs:
    call(APP, "FocusOnActors", {"actors": refs, "duration": 0.0})
    call(APP, "CaptureEditorImage", {})
    print("фото снято")
