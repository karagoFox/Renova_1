# -*- coding: utf-8 -*-
"""Крупный план: уголки pipe6/pipe8/pipe05 в R8 (потолок)."""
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

refs = []
for pat in ("modular_industrial_pipes_01_modular_industrial_pipes_01_pipe6",
            "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe8",
            "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe05"):
    for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
        refs.append({"refPath": ref["refPath"]})
print("акторов:", len(refs), flush=True)
call(APP, "FocusOnActors", {"actors": refs, "duration": 0.0})
call(APP, "CaptureEditorImage", {})
print("снято", flush=True)
