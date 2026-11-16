# -*- coding: utf-8 -*-
"""Скриншот колонны 09_0 правый конец: Отвод_0_1_2 + Труба_0_2 + Узел_0_b_1."""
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

refs = []
for pat in ("АМ_09_0_Отвод_0_1_2", "АМ_09_0_Труба_0_2", "АМ_09_0_Узел_0_b_1"):
    for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
        if call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"] == pat:
            refs.append({"refPath": ref["refPath"]})
print("акторов:", len(refs), flush=True)
call(APP, "FocusOnActors", {"actors": refs, "duration": 0.0})
call(APP, "CaptureEditorImage", {})
print("снято", flush=True)
