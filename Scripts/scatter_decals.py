# -*- coding: utf-8 -*-
"""Декали -4: мусор (мешевые декали) на полу, потёки/потёртости на стенах и потолке.
Идемпотентно: сначала удаляет свои префиксы (КXX_Мусор_, КXX_Стена_, КXX_Потолок_, КXX_Пятно_)
и тестовые К02_Декаль_тест*."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

def mcp(batch):
    open("Scripts/_mcp_dec.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec.json"],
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
    total = 0
    for pref in %r:
        try:
            r = execute_tool(S + '.find_actors', json.dumps({'name': pref, 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': %r}))
                total += 1
        except Exception:
            pass
    return {'moved': total}
'''

def fix_folders(prefixes, folder):
    script = FIX_TEMPLATE % (prefixes, folder)
    open("Scripts/_mcp_dec_fix.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": script}}]))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec_fix.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return out.strip().splitlines()[-1][:150] if out.strip() else ""

DEL_TEMPLATE = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for pref in %r:
        try:
            r = execute_tool(S + '.find_actors', json.dumps({'name': pref, 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
                total += 1
        except Exception:
            pass
    return {'deleted': total}
'''

def delete_by_prefixes(prefixes):
    script = DEL_TEMPLATE % (prefixes,)
    open("Scripts/_mcp_dec_del.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": script}}]))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec_del.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    print("delete:", out.strip().splitlines()[-1][:120], flush=True)

DECALMAT_TEMPLATE = '''
def run():
    import json
    AC = 'editor_toolset.toolsets.actor.ActorTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    pairs = %r
    done = 0
    for ref, mat in pairs:
        try:
            c = execute_tool(AC + '.get_components', json.dumps({'actor': {'refPath': ref}}))
            for comp in c['returnValue']:
                cp = comp['refPath']
                if 'DecalComponent' in cp:
                    execute_tool(O + '.set_properties', json.dumps({'instance': {'refPath': cp},
                        'values': json.dumps({'decalMaterial': mat + '.' + mat.split('/')[-1]})}))
                    done += 1
        except Exception:
            pass
    return {'mat_done': done}
'''

def set_decal_mats(pairs):
    """pairs: [(actor_ref, material_path)] — порциями по 20."""
    for i in range(0, len(pairs), 20):
        chunk = pairs[i:i+20]
        script = DECALMAT_TEMPLATE % (chunk,)
        open("Scripts/_mcp_dec_mat.json", "w").write(json.dumps(
            [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
              "tool": "execute_tool_script", "args": {"script": script}}]))
        subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec_mat.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")

# ---------- данные ----------
UT = "/Game/UndergroundTunnel/Meshes/Decals/"
JUNK = [f"SM_Decal_Junk0{i}a" for i in range(1, 8)]
CONC = [f"SM_Decal_ConcreteDebris01{c}" for c in "abcdefgh"]
METAL = [f"SM_Decal_MetalDebris01{c}" for c in "abcdefghijklmnoprst"] + ["SM_Decal_MetalDebris02a"]
FLOOR_MESH = JUNK + CONC + METAL  # 36 вариантов

M_RUST = "/Game/UndergroundTunnel/Materials/MI_Decal_RustStain01a"
M_DEBR = "/Game/UndergroundTunnel/Materials/MI_Decal_Debris01a"
M_EDGE_A = "/Game/UndergroundTunnel/Materials/MI_Env_Decal_ConcreteEdge01a"
M_EDGE_B = "/Game/UndergroundTunnel/Materials/MI_Env_Decal_ConcreteEdge01b"
WALL_MATS = [M_RUST, M_RUST, M_EDGE_A, M_EDGE_B]   # ржавчины больше
CEIL_MATS = [M_DEBR, M_RUST]
FLOOR_MATS = [M_DEBR]

# комната: (X0, X1, Y0, Y1, Z0min, zwin)
ROOMS = {
    "R01": (-1300, 780, 1420, 2670, (-20, 130)),
    "R02": (-650, 2240, -390, 710, (20, 150)),
    "R03": (2850, 4030, -410, 1030, (80, 150)),
    "R04": (3860, 4990, 510, 2190, (60, 160)),
    "R05": (3200, 4070, 1100, 2470, (60, 160)),
    "R06": (1150, 3000, 1000, 2480, (-90, 120)),
    "R07": (3400, 4920, 3000, 4190, (-60, 200)),
    "R08": (4045, 4850, 2495, 5995, (-100, 150)),
    "R09": (2400, 4600, 4150, 5100, (-100, 150)),
    "R10": (1540, 3130, 2870, 4370, (-20, 80)),
    "R11": (-280, 1880, 4470, 5670, (-145, 80)),
    "R12": (-700, 1190, 2990, 4990, (-60, 120)),
    "R13": (-980, 990, 2190, 2960, (-20, 150)),
    "R14": (-1220, -320, 880, 2090, (40, 150)),
}
ZCEIL = 505
DECAL_CLS = "/Script/Engine.DecalActor"

random.seed(7712)

# ---------- чистка старого ----------
prefixes = ["К06_Диаг_декаль"]
for k in list(ROOMS):
    if k not in ("R04", "R05", "R06", "R12"):
        continue
    n = k[1:]
    prefixes += [f"К{n}_Мусор_", f"К{n}_Стена_", f"К{n}_Потолок_", f"К{n}_Пятно_"]
delete_by_prefixes(prefixes)

decal_mat_jobs = []   # (actor_ref, material)

for room, (X0, X1, Y0, Y1, zwin) in ROOMS.items():
    if room not in ("R04", "R05", "R06", "R12"):
        continue
    n = room[1:]
    w, h = X1 - X0, Y1 - Y0
    area = w * h / 10000.0  # м²
    n_junk = max(3, round(area / 40))
    n_wall = 0
    n_ceil = max(1, round(area / 240))
    n_stain = max(2, round(area / 80))
    print(f"{room}: {area:.0f}m2 junk={n_junk} wall={n_wall} ceil={n_ceil} stain={n_stain}", flush=True)

    # --- точки пола для мусора и пятен ---
    floor_pts = []
    for i in range(n_junk + n_stain):
        floor_pts.append({"x": random.uniform(X0 + 80, X1 - 80),
                          "y": random.uniform(Y0 + 80, Y1 - 80)})
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in floor_pts]
    res = mcp(batch) if floor_pts else []
    valid = []
    for p, r in zip(floor_pts, res):
        if r and r.get("returnValue") is not None:
            z = 480 - r["returnValue"]
            if zwin[0] <= z <= zwin[1]:
                p["z"] = z
                valid.append(p)
    # --- спавн мусора ---
    idx = 0
    batch = []
    for p in valid[:n_junk]:
        mesh = random.choice(FLOOR_MESH)
        nm = f"К{n}_Мусор_{idx:02d}"; idx += 1
        sc = random.uniform(0.85, 1.2)
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": UT + mesh, "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": p["z"] + 1},
                      "rotation": {"pitch": 0, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": sc, "y": sc, "z": sc}}, "snap_to_ground": False}})
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    # --- пятна на полу (декали) ---
    for i, p in enumerate(valid[n_junk:]):
        nm = f"К{n}_Пятно_{i:02d}"
        s = random.uniform(1.0, 2.0)
        r = mcp([{"toolset": S, "tool": "add_to_scene_from_class", "args": {
            "actor_type": {"refPath": DECAL_CLS}, "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": p["z"] + 2},
                      "rotation": {"pitch": -90, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": 1.0, "y": s, "z": s}}}}])
        if r and r[0] and r[0].get("returnValue"):
            decal_mat_jobs.append((r[0]["returnValue"]["refPath"], random.choice(FLOOR_MATS)))
    # --- стены ---
    wall_spots = []
    step = 700
    x = X0 + 300
    while x < X1 - 300:
        wall_spots.append((x, Y0 + 5, 90))    # южная стена, декаль смотрит +Y
        wall_spots.append((x, Y1 - 5, -90))   # северная
        x += step + random.uniform(-150, 150)
    y = Y0 + 300
    while y < Y1 - 300:
        wall_spots.append((X0 + 5, y, 0))     # западная, смотрит +X
        wall_spots.append((X1 - 5, y, 180))   # восточная
        y += step + random.uniform(-150, 150)
    random.shuffle(wall_spots)
    for i, (wx, wy, yaw) in enumerate(wall_spots[:n_wall]):
        nm = f"К{n}_Стена_{i:02d}"
        s = random.uniform(1.5, 3.0)
        r = mcp([{"toolset": S, "tool": "add_to_scene_from_class", "args": {
            "actor_type": {"refPath": DECAL_CLS}, "name": nm,
            "xform": {"location": {"x": wx, "y": wy, "z": random.uniform(100, 320)},
                      "rotation": {"pitch": 0, "yaw": yaw, "roll": random.uniform(-8, 8)},
                      "scale": {"x": 1.0, "y": s, "z": s}}}}])
        if r and r[0] and r[0].get("returnValue"):
            decal_mat_jobs.append((r[0]["returnValue"]["refPath"], random.choice(WALL_MATS)))
    # --- потолок ---
    for i in range(n_ceil):
        nm = f"К{n}_Потолок_{i:02d}"
        s = random.uniform(1.5, 2.2)
        r = mcp([{"toolset": S, "tool": "add_to_scene_from_class", "args": {
            "actor_type": {"refPath": DECAL_CLS}, "name": nm,
            "xform": {"location": {"x": random.uniform(X0 + 100, X1 - 100),
                                   "y": random.uniform(Y0 + 100, Y1 - 100),
                                   "z": ZCEIL - 5},
                      "rotation": {"pitch": 90, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": 1.0, "y": s, "z": s}}}}])
        if r and r[0] and r[0].get("returnValue"):
            decal_mat_jobs.append((r[0]["returnValue"]["refPath"], random.choice(CEIL_MATS)))
    print(f"{room}: спавн ок, папки...", flush=True)
    print(fix_folders([f"К{n}_Мусор_", f"К{n}_Стена_", f"К{n}_Потолок_", f"К{n}_Пятно_"],
                      f"Decals/Room_{n}"), flush=True)

# --- материалы декалям ---
print(f"decal mats: {len(decal_mat_jobs)}", flush=True)
set_decal_mats(decal_mat_jobs)

mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": [LVL]}}])
print("saved", flush=True)
