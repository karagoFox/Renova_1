# -*- coding: utf-8 -*-
"""Аддитивные шовные кластеры вдоль стыков стен и пола (ничего не удаляет).
Кластеры: 1 средний + 1-2 мелких, шаг ~450 см вдоль каждой стены."""
import json, math, random, subprocess, sys
sys.path.insert(0, "Scripts")
from scatter_growth_generic import mcp, fix_folders, H, MESH_DIR, S, ASSETS

def seams(room_label, prefix, folder, X0, X1, Y0, Y1, Z1, zwin, seed, spacing=450, offset=55):
    random.seed(seed)
    # удалить прежние с этим префиксом (только свои авто)
    del_script = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    r = execute_tool(S + '.find_actors', json.dumps({'name': %r, 'tag': '', 'collision_channels': []}))
    n = 0
    for a in r['returnValue']:
        execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
        n += 1
    return {'deleted': n}
''' % prefix.rstrip('_')
    open("Scripts/_mcp_del.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": del_script}}]))
    out = subprocess.run(["python", "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py",
                          "batch", "@Scripts/_mcp_del.json"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    print(f"{room_label}: delete old -> {out.strip()[-80:]}", flush=True)
    pts = []
    y = Y0 + offset
    x = X0 + 250
    while x <= X1 - 250:
        pts.append((x, y)); x += spacing
    y = Y1 - offset
    x = X0 + 250
    while x <= X1 - 250:
        pts.append((x, y)); x += spacing
    x = X0 + offset
    y = Y0 + 250
    while y <= Y1 - 250:
        pts.append((x, y)); y += spacing
    x = X1 - offset
    y = Y0 + 250
    while y <= Y1 - 250:
        pts.append((x, y)); y += spacing

    # план кластеров
    plan = []
    for (px, py) in pts:
        plan.append({"x": px, "y": py, "mesh": "M", "df": 0.25})
        for k in range(random.randint(1, 2)):
            ang = random.uniform(0, 6.28); r = random.uniform(140, 240)
            plan.append({"x": px + r*math.cos(ang), "y": py + r*math.sin(ang), "mesh": "S", "df": 0.18})

    # трассировка
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": Z1-10},
        "end": {"x": p["x"], "y": p["y"], "z": Z1-700}}} for p in plan]
    res = mcp(batch)
    kept = []
    for p, r in zip(plan, res):
        if r and r.get("returnValue") is not None:
            z = Z1-10 - r["returnValue"]
            if zwin[0] <= z <= zwin[1]:
                p["z"] = z
                kept.append(p)
    print(f"{room_label}: seam traced {len(kept)}/{len(plan)}", flush=True)

    idx = 0
    batch = []
    for p in kept:
        asset, hgt = H[p["mesh"]]
        df = p["df"] * random.uniform(0.9, 1.1)
        d = hgt*df
        s_t = 1 + 0.9*df
        s_n = 1 - 0.35*df
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"{MESH_DIR}{asset}", "name": f"{prefix}{idx:03d}",
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": p["z"]-d},
                      "rotation": {"pitch": random.uniform(-6, 6), "yaw": random.uniform(0, 360),
                                   "roll": random.uniform(-6, 6)},
                      "scale": {"x": s_t, "y": s_t, "z": s_n}}, "snap_to_ground": False}})
        idx += 1
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    print(f"{room_label}: spawned {idx}", flush=True)
    print(fix_folders(prefix.rstrip('_'), folder), flush=True)
    mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
    print(f"{room_label}: DONE", flush=True)

# R6 (эпицентр, −4): швы сухого кольца вокруг отстойника (берега z~100, вода −70 исключена)
seams('R6', 'К06_Налёт_шов_', 'Growth/Room_06/02_Patina',
      1150, 3000, 1000, 2480, 505, (-20, 200), seed=6066)
# R9 (−4): швы по периметру
seams('R9', 'К09_Налёт_шов_', 'Growth/Room_09/02_Patina',
      2400, 4600, 4150, 5100, 505, (-60, 80), seed=6099)
print('ALL DONE', flush=True)
