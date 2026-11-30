# -*- coding: utf-8 -*-
import json, subprocess, time

UE = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
OUT = "E:/Games-with-AI/Renova 5.8/Scripts/shots/veins_v2"
SHOTS = [
    ("R06_epicenter_clear", (1400, 1300, 450), -70, -90),
    ("R03_fans_clear", (3380, 650, 300), -45, -90),
    ("R14_fans", (-800, 1600, 320), -35, 39),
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
