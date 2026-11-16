# -*- coding: utf-8 -*-
"""Камера вручную над потолочным узлом R8 + снимок."""
import json, subprocess, time

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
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

print(json.dumps(call(APP, "GetCameraTransform", {}), ensure_ascii=False), flush=True)
# узел: pipe05 (3354,5125), pipe6/8 (3962,5144/5105); оси z 430-470
call(APP, "SetCameraTransform", {
    "transform": {
        "location": {"x": 3660.0, "y": 4870.0, "z": 120.0},
        "rotation": {"pitch": 42.0, "yaw": 90.0, "roll": 0.0},
        "scale": {"x": 1.0, "y": 1.0, "z": 1.0},
    }
})
time.sleep(1.0)
call(APP, "CaptureEditorImage", {})
print("снято", flush=True)
