# -*- coding: utf-8 -*-
"""Скриншоты узлов новой сети через CaptureViewport."""
import json, subprocess, sys

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
OUT = r"E:\Games-with-AI\Renova 5.8\Scripts\shots"

SHOTS = [
    # (имя, камера xyz, pitch, yaw) — смотрим на узел
    ("net2_m1_junction", (1600, 2500, 430), -15, 35),     # стык с её Труба_04 (1726,2602)
    ("net2_m1_corner700", (850, 2450, 430), -15, -40),    # угол (700,2602)
    ("net2_drop_r14", (850, 1300, 380), -20, -30),        # спуск R14 (700,1100)
    ("net2_m2_her6", (4050, 3900, 420), -15, 160),        # стык с её Излом_6
    ("net2_m2_cornerS", (4560, 4100, 420), -15, -140),    # угол (4460,3957)
    ("net2_drop_r8", (4300, 4750, 400), -20, 140),        # спуск R8 (4200,4900)
]

for name, (x, y, z), pitch, yaw in SHOTS:
    args = {"captureTransform": {"location": {"x": x, "y": y, "z": z},
                                 "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0},
                                 "scale": {"x": 1, "y": 1, "z": 1}},
            "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0, "maxLabelDistance": 0}}
    p = subprocess.run(["python", UE, "--out", OUT, "call",
                        "EditorToolset.EditorAppToolset",
                        "CaptureViewport", "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    print(name, p.returncode, p.stdout[-300:], p.stderr[-200:])
