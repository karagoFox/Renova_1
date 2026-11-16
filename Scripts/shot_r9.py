# -*- coding: utf-8 -*-
"""Скриншоты трубных стен R9."""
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

for name, pat in (("r9_wall0", "АМ_09_0_Труба_"), ("r9_wall1", "АМ_09_1_Труба_")):
    refs = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    if refs:
        call(APP, "FocusOnActors", {"actors": [{"refPath": r["refPath"]} for r in refs[:4]], "duration": 0.0})
        call(APP, "CaptureEditorImage", {})
        print(name, "снято,", len(refs), "труб")
