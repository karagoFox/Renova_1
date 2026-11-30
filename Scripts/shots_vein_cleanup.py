# -*- coding: utf-8 -*-
import json, subprocess, time

UE = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
OUT = "E:/Games-with-AI/Renova 5.8/Scripts/shots/vein_cleanup"
SHOTS = [
    ("R11_corridor_after", (-150, 5070, 190), -8, 0),
    ("R12_pool_after", (500, 3100, 220), -12, 90),
    ("R08_channel_after", (4250, 2650, 220), -10, 90),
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
