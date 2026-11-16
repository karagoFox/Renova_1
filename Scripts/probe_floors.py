# -*- coding: utf-8 -*-
"""Проба пола с низкой стартовой точкой: z0 = ожидаемый пол + 40,
чтобы пролететь над мелкими объектами и увидеть сам пол."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

def trace(x, y, z0, depth=500):
    tr = call("trace_world", {"start": {"x": x, "y": y, "z": z0},
                              "end": {"x": x, "y": y, "z": z0 - depth}})
    dist = tr["returnValue"]
    return round(z0 - dist) if dist is not None and dist > 1 else None

# (имя, y линии off, x0, x1) — пробуем несколько z0
LINES = [
    ("01_0", 2380, 400, 634, [60, 150]),
    ("01_1", 2025, -575, 125, [60, 150]),
    ("02_0", 145, 1480, 2131, [100, 150]),
    ("02_1", -365, 655, 1605, [100, 150]),
    ("03_1", 720, 2335, 3205, [80, 150]),
    ("05_0", 1385, 3310, 3950, [100, 150]),
    ("11_0", 5095, 875, 1775, [-40, 150]),
    ("11_1", 5960, -60, 1775, [-40, 150]),
    ("12_0", 3870, -575, 430, [60, 150]),
    ("12_1", 3480, 450, 919, [60, 150]),
]
for tag, y, x0, x1, z0s in LINES:
    for z0 in z0s:
        vals = [trace(x0 + (x1 - x0) * i / 4, y, z0) for i in range(5)]
        print(f"{tag} z0={z0}: {vals}")
