# -*- coding: utf-8 -*-
"""Скриншоты ключевых исправленных участков."""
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

for tag in ("02_1", "13_0", "04_0", "08_1", "10_0", "11_1"):
    refs = []
    for pat in (f"АМ_{tag}_Труба_", f"АМ_{tag}_Фитинг_"):
        for ref in call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]:
            if call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"].startswith(f"АМ_{tag}"):
                refs.append({"refPath": ref["refPath"]})
    print(tag, "акторов:", len(refs), flush=True)
    if refs:
        call(APP, "FocusOnActors", {"actors": refs[:10], "duration": 0.0})
        call(APP, "CaptureEditorImage", {})
        print(tag, "снято", flush=True)
