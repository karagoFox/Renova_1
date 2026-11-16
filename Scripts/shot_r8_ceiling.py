# -*- coding: utf-8 -*-
"""Скриншот потолочного узла R8: уголки pipe6/pipe8/pipe05 + трубы 39/50/52/55."""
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

kit = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\diag_kit_actors.json", encoding='utf-8'))
wanted_kit = [k for k in kit if k["loc"]["y"] < 5300 and k["loc"]["x"] > 3000]
labels = ["АМ_Потолок_Труба_LevelBorder39", "АМ_Потолок_Труба_LevelBorder50",
          "АМ_Потолок_Труба_LevelBorder52", "АМ_Потолок_Труба_LevelBorder55"]
refs = []
for k in wanted_kit:
    refs.append({"refPath": k["refPath"]}) if "refPath" in k else None
# kit-модели ищем по имени
for pat in ("modular_industrial_pipes_01_modular_industrial_pipes_01_pipe6",
            "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe8",
            "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe05"):
    for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
        refs.append({"refPath": ref["refPath"]})
for pat in labels:
    for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
        if call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"] == pat:
            refs.append({"refPath": ref["refPath"]})
print("акторов:", len(refs), flush=True)
call(APP, "FocusOnActors", {"actors": refs, "duration": 0.0})
call(APP, "CaptureEditorImage", {})
print("снято", flush=True)
