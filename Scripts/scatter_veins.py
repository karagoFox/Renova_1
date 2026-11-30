# -*- coding: utf-8 -*-
"""Жилы от наростов -4: 2-4 vein-меша ползут от каждого напольного нароста.
Идемпотентно: К*_Налёт_сат_ (старые спутники) и К*_Жила_ пересоздаются."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
MESH_DIR = "/Game/Growth/Meshes/"
VEINS = [("Growth_vein_S", 0.45), ("Growth_vein_M", 0.35), ("Growth_vein_B", 0.2)]

def mcp(batch):
    open("Scripts/_mcp_vein.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_vein.json"],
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
        for suf in ['_Налёт_сат_', '_Жила_', '_Жила_стена_', '_Жила_пот_']:
            try:
                r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+suf, 'tag': '', 'collision_channels': []}))
                for a in r['returnValue']:
                    execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
                    total += 1
            except Exception:
                pass
    return {'deleted': total}
'''
open("Scripts/_mcp_veindel.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": DEL}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_veindel.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("delete:", out.strip().splitlines()[-1][:120], flush=True)

pts = json.load(open("Scripts/_growth_pts2.json"))
random.seed(777001)

def pick():
    r = random.random(); acc = 0
    for m, w in VEINS:
        acc += w
        if r <= acc:
            return m
    return VEINS[0][0]

for n, room_pts in pts.items():
    floor_pts = [p for p in room_pts if p[2] <= 150]
    if not floor_pts:
        continue
    plan = []
    for (px, py, pz) in floor_pts:
        k = random.randint(4, 6)
        base_ang = random.uniform(0, 6.283)
        for i in range(k):
            ang = base_ang + i * (6.283 / k) + random.uniform(-0.5, 0.5)
            # старт жилы: чуть в стороне от центра нароста
            sx = px + 25 * math.cos(ang)
            sy = py + 25 * math.sin(ang)
            plan.append({"x": sx, "y": sy, "yaw": math.degrees(ang), "pz": pz})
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
        sc = random.uniform(0.8, 1.3)
        nm = f"К{n}_Жила_{idx:03d}"
        idx += 1
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - 2},
                      "rotation": {"pitch": 0, "yaw": p["yaw"], "roll": 0},
                      "scale": {"x": sc, "y": sc, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}})
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    print(f"R{n}: parents={len(floor_pts)} veins={idx}", flush=True)

# --- жилы на стенах и потолке ---
ROOMS = {
    "01": (-1300, 780, 1420, 2670),  "02": (-650, 2240, -390, 710),
    "03": (2850, 4030, -410, 1030),  "04": (3860, 4990, 510, 2190),
    "05": (3200, 4070, 1100, 2470),  "06": (1150, 3000, 1000, 2480),
    "07": (3400, 4920, 3000, 4190),  "08": (4045, 4850, 2495, 5995),
    "09": (2400, 4600, 4150, 5100),  "11": (-280, 1880, 4470, 5670),
    "12": (-700, 1190, 2990, 4990),  "13": (-980, 990, 2190, 2960),
    "14": (-1220, -320, 880, 2090),
}
ZCEIL = 500
for n, (X0, X1, Y0, Y1) in ROOMS.items():
    w, h = X1 - X0, Y1 - Y0
    perim_m = 2 * (w + h) / 100.0
    area_m2 = w * h / 10000.0
    n_wall = max(6, int(perim_m / 2.2))
    n_ceil = max(3, int(area_m2 / 30))
    idx = 0
    batch = []
    # стены: (позиция, yaw вдоль стены, pitch 0=горизонт / -90=вверх / +90=вниз)
    walls = []
    for _ in range(n_wall):
        side = random.choice([0, 1, 2, 3])
        if side == 0:   wx, wy, yaw = X0 + 4, random.uniform(Y0 + 60, Y1 - 60), 90
        elif side == 1: wx, wy, yaw = X1 - 4, random.uniform(Y0 + 60, Y1 - 60), -90
        elif side == 2: wx, wy, yaw = random.uniform(X0 + 60, X1 - 60), Y0 + 4, 0
        else:           wx, wy, yaw = random.uniform(X0 + 60, X1 - 60), Y1 - 4, 180
        pitch = random.choices([0, -90, 90], weights=[0.5, 0.35, 0.15])[0]
        wz = random.uniform(40, 320) if pitch == 0 else random.uniform(60, 200)
        walls.append((wx, wy, wz, pitch, yaw))
        sc = random.uniform(0.8, 1.3)
        nm = f"К{n}_Жила_стена_{idx:03d}"; idx += 1
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": nm,
            "xform": {"location": {"x": wx, "y": wy, "z": wz},
                      "rotation": {"pitch": pitch, "yaw": yaw + random.uniform(-20, 20) if pitch == 0 else yaw,
                                   "roll": random.uniform(-15, 15)},
                      "scale": {"x": sc, "y": sc, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}})
        if len(batch) >= 30:
            mcp(batch); batch = []
    # потолок
    for _ in range(n_ceil):
        sc = random.uniform(0.9, 1.4)
        nm = f"К{n}_Жила_пот_{idx:03d}"; idx += 1
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": nm,
            "xform": {"location": {"x": random.uniform(X0 + 80, X1 - 80),
                                   "y": random.uniform(Y0 + 80, Y1 - 80),
                                   "z": ZCEIL - 2},
                      "rotation": {"pitch": 0, "yaw": random.uniform(0, 360), "roll": 180},
                      "scale": {"x": sc, "y": sc, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}})
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    print(f"R{n}: walls={n_wall} ceil={n_ceil}", flush=True)

FIX = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for n in ['01','02','03','04','05','06','07','08','09','11','12','13','14']:
        try:
            for suf in ['_Жила_', '_Жила_стена_', '_Жила_пот_']:
            try:
                r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+suf, 'tag': '', 'collision_channels': []}))
                for a in r['returnValue']:
                    execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': 'Growth/Room_'+n+'/02_Patina'}))
                    total += 1
            except Exception:
                pass
        continue
    try:
        r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+'_Жила_', 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': 'Growth/Room_'+n+'/02_Patina'}))
                total += 1
        except Exception:
            pass
    return {'moved': total}
'''
open("Scripts/_mcp_veinfix.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": FIX}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_veinfix.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("folders:", out.strip().splitlines()[-1][:120], flush=True)
mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("saved", flush=True)
