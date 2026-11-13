# -*- coding: utf-8 -*-
"""Трассировка высот пола в R12 и R08 -> Scripts/floor_heights.json"""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def trace(x, y):
    args = {"start": {"x": x, "y": y, "z": 600}, "end": {"x": x, "y": y, "z": -400}}
    p = subprocess.run(["python", UE, "call", SCENE, "trace_world", "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        return None
    try:
        d = json.loads(p.stdout)["returnValue"]
        return 600 - d if d is not None else None
    except Exception:
        return None

grids = {
    "R12": {"x0": -700, "x1": 900, "dx": 160, "y0": 3080, "y1": 4820, "dy": 174},
    "R08": {"x0": 4150, "x1": 4800, "dx": 130, "y0": 4400, "y1": 5550, "dy": 164},
}
out = {}
for name, g in grids.items():
    pts = []
    y = g["y0"]
    while y <= g["y1"]:
        x = g["x0"]
        while x <= g["x1"]:
            h = trace(x, y)
            pts.append([x, y, h])
            x += g["dx"]
        y += g["dy"]
    out[name] = pts
    good = [p for p in pts if p[2] is not None]
    zs = sorted(p[2] for p in good)
    print(f"{name}: {len(pts)} точек, попаданий {len(good)}, z min={zs[0] if zs else '-'}, медиана={zs[len(zs)//2] if zs else '-'}, max={zs[-1] if zs else '-'}")
json.dump(out, open('Scripts/floor_heights.json', 'w'))
print("saved")
