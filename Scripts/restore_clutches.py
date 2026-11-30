# -*- coding: utf-8 -*-
"""Восстановление пропавших икринок в кладках R11 и R12 (без троганья наростов)."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

def mcp(batch):
    open("Scripts/_mcp_clutch.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_clutch.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

FIX_TEMPLATE = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    r = execute_tool(S + '.find_actors', json.dumps({'name': %r, 'tag': '', 'collision_channels': []}))
    cnt = 0
    for a in r['returnValue']:
        execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': %r}))
        cnt += 1
    return {'moved': cnt}
'''

def fix_folders(prefix, folder):
    script = FIX_TEMPLATE % (prefix, folder)
    open("Scripts/_mcp_clutch_fix.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": script}}]))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_clutch_fix.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return out.strip().splitlines()[-1] if out.strip() else ""

JOBS = [
    # (prefix, center, count_new, start_idx, zwin, folder)
    ("К11_Икринка_авто_", (800, 4700), 6, 10, (-60, 80), "Growth/Room_11/03_Clutch"),
    ("К12_Икринка_авто_", (300, 3100), 6, 10, (-30, 100), "Growth/Room_12/03_Clutch"),
]

random.seed(20261124)
for prefix, (bx, by), count, idx0, zwin, folder in JOBS:
    pts = []
    for i in range(count):
        ang = random.uniform(0, 6.28); r = random.uniform(20, 90)
        pts.append({"x": bx + r*math.cos(ang), "y": by + r*math.sin(ang),
                    "egg": random.choice(["1_1", "1_2", "1_3"])})
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 495},
        "end": {"x": p["x"], "y": p["y"], "z": -250}}} for p in pts]
    res = mcp(batch)
    ok = 0
    for i, (p, r) in enumerate(zip(pts, res)):
        if not r or r.get("returnValue") is None:
            continue
        z = 495 - r["returnValue"]
        if not (zwin[0] <= z <= zwin[1]):
            continue
        nm = f"{prefix}{idx0+i:02d}"
        rsp = mcp([{"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"/Game/Growth/Meshes/{p['egg']}", "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z},
                      "rotation": {"pitch": 0, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": 0.375, "y": 0.375, "z": 0.375}}, "snap_to_ground": False}}])
        if not rsp or not rsp[0] or "returnValue" not in rsp[0]:
            print(f"  SPAWN FAIL {nm}: {rsp}", flush=True)
            continue
        ok += 1
    print(f"{prefix}: spawned {ok}", flush=True)
    print(fix_folders(prefix.rstrip('_') , folder), flush=True)

mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": [LVL]}}])
print("saved", flush=True)
