# -*- coding: utf-8 -*-
"""Трассировка бассейна R08 (x 1850..2950, y 3000..6200)."""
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

pts = []
y = 3000
while y <= 6250:
    x = 1850
    while x <= 2950:
        pts.append([x, y, trace(x, y)])
        x += 157
    y += 232
json.dump(pts, open('Scripts/floor_heights_r8pool.json', 'w'))
xs = sorted(set(p[0] for p in pts))
for y in reversed(sorted(set(p[1] for p in pts))):
    row = ""
    for x in xs:
        v = next(p[2] for p in pts if p[0] == x and p[1] == y)
        row += "  ???" if v is None else (f"{v:5.0f}" if v <= 200 else "  ###")
    print(f"y={y:5.0f} {row}")
print("x от", xs[0], "до", xs[-1], "шаг", xs[1]-xs[0])
