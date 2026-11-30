# -*- coding: utf-8 -*-
"""Тропа заражения: цепочка мелких кластеров от R6 к спавну (южная стена R14).
Префикс К06_ вне R6 — по правилам AGENTS.md."""
import json, math, random, sys
sys.path.insert(0, "Scripts")
from scatter_growth_generic import mcp, fix_folders, H, MESH_DIR, S, ASSETS, LVL

random.seed(606)
Z0, Z1 = -150, 505
# точки тропы: (x, y) — коридорная полоса y~1500..2000, прижим к стенам поочерёдно
TRAIL = [
    (3300, 1560), (2800, 1940), (2350, 1560), (1900, 1940),
    (1450, 1560), (1000, 1940), (550, 1560), (100, 1940),
    (-350, 1560), (-700, 1900),
]

# 1. удалить старую тропу
del_script = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    r = execute_tool(S + '.find_actors', json.dumps({'name': 'К06_Налёт_тропа', 'tag': '', 'collision_channels': []}))
    n = 0
    for a in r['returnValue']:
        execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
        n += 1
    return {'deleted': n}
'''
open("Scripts/_mcp_del.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": del_script}}]))
import subprocess
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_del.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("delete old trail:", out.strip()[-120:], flush=True)

# 2. план: в каждой точке 1 средний + 1-3 мелких у стены
plan = []
for i, (tx, ty) in enumerate(TRAIL):
    plan.append({"x": tx, "y": ty, "mesh": "M", "df": 0.25})
    for k in range(random.randint(1, 3)):
        ang = random.uniform(0, 6.28); r = random.uniform(150, 260)
        plan.append({"x": tx + r*math.cos(ang), "y": ty + r*math.sin(ang), "mesh": "S", "df": 0.18})

# 3. трассировка пола
batch = [{"toolset": S, "tool": "trace_world", "args": {
    "start": {"x": p["x"], "y": p["y"], "z": Z1-10},
    "end": {"x": p["x"], "y": p["y"], "z": Z0-100}}} for p in plan]
res = mcp(batch)
kept = []
for p, r in zip(plan, res):
    if r and r.get("returnValue") is not None:
        z = Z1-10 - r["returnValue"]
        if -100 <= z <= 160:  # только реальный пол коридора
            p["z"] = z
            kept.append(p)
print(f"trail: traced {len(kept)}/{len(plan)}", flush=True)

# 4. спавн
idx = 0
batch = []
for p in kept:
    asset, hgt = H[p["mesh"]]
    df = p["df"] * random.uniform(0.9, 1.1)
    d = hgt*df
    s_t = 1 + 0.9*df
    s_n = 1 - 0.35*df
    batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
        "asset_path": f"{MESH_DIR}{asset}", "name": f"К06_Налёт_тропа_{idx:03d}",
        "xform": {"location": {"x": p["x"], "y": p["y"], "z": p["z"]-d},
                  "rotation": {"pitch": random.uniform(-6, 6), "yaw": random.uniform(0, 360),
                               "roll": random.uniform(-6, 6)},
                  "scale": {"x": s_t, "y": s_t, "z": s_n}}, "snap_to_ground": False}})
    idx += 1
    if len(batch) >= 30:
        mcp(batch); batch = []
if batch:
    mcp(batch)
print(f"trail: spawned {idx}", flush=True)
print(fix_folders("К06_Налёт_тропа", "Growth/Room_06/02_Patina"), flush=True)
mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("trail: DONE", flush=True)
