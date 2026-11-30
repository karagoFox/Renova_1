# -*- coding: utf-8 -*-
"""Бионаросты-спутники вокруг существующих наростов -4.
Вокруг каждого напольного нароста (z <= 150) 1-2 мелких спутника Growth_blob_S/M
в радиусе 0.6-1.8 м. Идемпотентно: К*_Налёт_сат_ пересоздаются."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
MESH_DIR = "/Game/Growth/Meshes/UV/"
MESHES = [("Growth_blob_S", 70, 0.8), ("Growth_blob_M", 168, 0.2)]

def mcp(batch):
    open("Scripts/_mcp_sat.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_sat.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

DEL = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for n in ['01','02','03','04','05','06','07','08','09','11','12','13','14']:
        try:
            r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+'_Налёт_сат_', 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
                total += 1
        except Exception:
            pass
    return {'deleted': total}
'''
open("Scripts/_mcp_satdel.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": DEL}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_satdel.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("delete:", out.strip().splitlines()[-1][:120], flush=True)

pts = json.load(open("Scripts/_growth_pts2.json"))
random.seed(424242)

def pick_mesh():
    r = random.random()
    acc = 0
    for m, h, w in MESHES:
        acc += w
        if r <= acc:
            return m, h
    return MESHES[0][:2]

for n, room_pts in pts.items():
    floor_pts = [p for p in room_pts if p[2] <= 150]
    if not floor_pts:
        continue
    # план спутников
    plan = []
    for (px, py, pz) in floor_pts:
        for _ in range(2 if random.random() < 0.45 else 1):
            ang = random.uniform(0, 6.283)
            r = random.uniform(60, 180)
            plan.append({"x": px + r * math.cos(ang), "y": py + r * math.sin(ang), "pz": pz})
    # трейс высоты
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in plan]
    res = mcp(batch)
    idx = 0
    batch = []
    for p, r0 in zip(plan, res):
        if not r0 or r0.get("returnValue") is None:
            continue
        z = 480 - r0["returnValue"]
        if not (-90 <= z <= 160) or abs(z - p["pz"]) > 90:
            continue
        mesh, hgt = pick_mesh()
        df = random.uniform(0.25, 0.5)
        d = hgt * df
        s_t = 1 + 0.9 * df
        s_n = 1 - 0.35 * df
        nm = f"К{n}_Налёт_сат_{idx:03d}"
        idx += 1
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + mesh, "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - d},
                      "rotation": {"pitch": random.uniform(-6, 6), "yaw": random.uniform(0, 360),
                                   "roll": random.uniform(-6, 6)},
                      "scale": {"x": s_t, "y": s_t, "z": s_n}}, "snap_to_ground": False}})
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    print(f"R{n}: parents={len(floor_pts)} sats={idx}", flush=True)

# папки
FIX = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for n in ['01','02','03','04','05','06','07','08','09','11','12','13','14']:
        try:
            r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+'_Налёт_сат_', 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': 'Growth/Room_'+n+'/02_Patina'}))
                total += 1
        except Exception:
            pass
    return {'moved': total}
'''
open("Scripts/_mcp_satfix.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": FIX}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_satfix.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("folders:", out.strip().splitlines()[-1][:120], flush=True)
mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("saved", flush=True)
