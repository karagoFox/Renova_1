# -*- coding: utf-8 -*-
"""CaptureViewport: вид вдоль потолочной трассы R8 на узел соединителей."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
APP = "EditorToolset.EditorAppToolset"

def shot(loc, rot, fname_note):
    p = subprocess.run(["python", UE, "call", APP, "CaptureViewport", "-"],
                       input=json.dumps({
                           "captureTransform": {
                               "location": {"x": loc[0], "y": loc[1], "z": loc[2]},
                               "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                               "scale": {"x": 1.0, "y": 1.0, "z": 1.0},
                           },
                           "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0,
                                           "maxLabelDistance": 1500},
                       }), capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = p.stdout
    print(fname_note, out[:200].replace("\n", " "))

shot((3200.0, 5125.0, 455.0), (0.0, 0.0, 0.0), "A: вдоль +X на узел")
shot((3962.0, 4800.0, 455.0), (0.0, 90.0, 0.0), "B: вдоль +Y на pipe6/8")
