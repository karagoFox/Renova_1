# -*- coding: utf-8 -*-
"""CaptureViewport с заданной камерой: потолочный узел R8."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
APP = "EditorToolset.EditorAppToolset"

p = subprocess.run(["python", UE, "call", APP, "CaptureViewport", "-"],
                   input=json.dumps({
                       "captureTransform": {
                           "location": {"x": 3660.0, "y": 4870.0, "z": 120.0},
                           "rotation": {"pitch": 42.0, "yaw": 90.0, "roll": 0.0},
                           "scale": {"x": 1.0, "y": 1.0, "z": 1.0},
                       },
                       "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0,
                                       "maxLabelDistance": 1500},
                   }), capture_output=True, text=True, encoding='utf-8', errors='replace')
print(p.stdout[:600])
print(p.stderr[:300])
