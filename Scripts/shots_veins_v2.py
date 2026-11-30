# -*- coding: utf-8 -*-
import json, subprocess, time

UE = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
OUT = "E:/Games-with-AI/Renova 5.8/Scripts/shots/veins_v2"
SHOTS = [
    ("R06_epicenter", (1750, 1500, 330), -30, -131),
    ("R08_fans", (4300, 4100, 330), -28, -53),
    ("R03_fans", (3650, 850, 330), -30, -122),
]
for name, (x, y, z), pitch, yaw in SHOTS:
    args = {"captureTransform": {"location": {"x": x, "y": y, "z": z},
                                 "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0},
                                 "scale": {"x": 1, "y": 1, "z": 1}},
            "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0, "maxLabelDistance": 0},
            "bShowUI": False}
    p = subprocess.run(["python", UE, "--out", OUT, "call", "EditorToolset.EditorAppToolset",
                        "CaptureViewport", "-"], input=json.dumps(args), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    print(name, p.returncode, p.stdout[-500:], p.stderr[-200:], flush=True)
    time.sleep(2)
