# -*- coding: utf-8 -*-
"""Кластерная расстановка наростов R8: немногочисленные кучи у стыков,
внутри кучи размер убывает от центра к краям. Старые К08_Налёт_авто_* удаляются."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap.L_Default_DevMap:PersistentLevel"

X0, X1 = 4045, 4850
Y0, Y1 = 2495, 5995
Z0, Z1 = 105, 505
random.seed(44)

def mcp(batch):
    open("Scripts/_mcp_cl.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_cl.json"],
                         capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

# --- 1. удалить старые авто ---
res = mcp([{"toolset": S, "tool": "get_actors_in_folder", "args": {"folder_path": "Growth/Room_08/02_Patina"}}])
actors = res[0].get("returnValue", []) if res and res[0] else []
to_del = []
for a in actors:
    rp = a["refPath"]
    lbl = mcp([{"toolset": "editor_toolset.toolsets.actor.ActorTools", "tool": "get_label",
                "args": {"actor": {"refPath": rp}}}])
    if lbl and lbl[0] and "авто" in str(lbl[0].get("returnValue", "")):
        to_del.append(rp)
print("delete old:", len(to_del), flush=True)
for i in range(0, len(to_del), 40):
    mcp([{"toolset": S, "tool": "remove_from_scene", "args": {"actor": {"refPath": rp}}} for rp in to_del[i:i+40]])

# --- 2. план кластеров ---
# центры: углы + точки вдоль пристенных швов пола; пара кластеров на стенах
centers = []
# углы пола
for cx, cy in [(X0+70, Y0+70), (X1-70, Y0+70), (X0+70, Y1-70), (X1-70, Y1-70)]:
    centers.append((cx, cy, "floor"))
# швы по длинным стенам
ys = list(range(int(Y0+450), int(Y1-300), 750))
random.shuffle(ys)
for i, y in enumerate(ys[:4]):
    centers.append(((X0+60 if i % 2 == 0 else X1-60), y, "floor"))
# пара настенных кластеров
centers.append((X0+20, (Y0+Y1)/2 - 600, "wallX0"))
centers.append((X1-20, (Y0+Y1)/2 + 700, "wallX1"))

def cluster_members(cx, cy, kind):
    """Состав кучи: крупный центр + средние + мелкие по спирали."""
    members = []
    if kind == "floor":
        members.append((0, 0, "L", 0.32))
        for k in range(random.randint(2, 3)):
            ang = random.uniform(0, 6.28); r = random.uniform(130, 190)
            members.append((r*math.cos(ang), r*math.sin(ang), "M", 0.25))
        for k in range(random.randint(3, 5)):
            ang = random.uniform(0, 6.28); r = random.uniform(210, 300)
            members.append((r*math.cos(ang), r*math.sin(ang), "S", 0.18))
    else:
        members.append((0, 0, "W", 0.30))
        for k in range(random.randint(2, 3)):
            dy = random.uniform(-160, 160); dz = random.uniform(-40, 120)
            members.append((dy, dz, "S", 0.2))
    return members

# --- 3. трассировка пола для точных z ---
plan = []
for cx, cy, kind in centers:
    for dx, dy, mkey, df in cluster_members(cx, cy, kind):
        if kind == "floor":
            px, py = cx+dx, cy+dy
            if not (X0+25 <= px <= X1-25 and Y0+25 <= py <= Y1-25):
                continue
            plan.append({"kind": "floor", "x": px, "y": py, "mesh": mkey, "df": df})
        else:
            plan.append({"kind": kind, "dy": dx, "dz": dy, "cx": cx, "cy": cy, "mesh": mkey, "df": df})

floor_pts = [p for p in plan if p["kind"] == "floor"]
batch = [{"toolset": S, "tool": "trace_world", "args": {
    "start": {"x": p["x"], "y": p["y"], "z": Z1-10},
    "end": {"x": p["x"], "y": p["y"], "z": Z0-200}}} for p in floor_pts]
res = mcp(batch)
for p, r in zip(floor_pts, res):
    if r and r.get("returnValue") is not None:
        p["z"] = Z1-10 - r["returnValue"]
print("floor traced:", sum(1 for p in floor_pts if "z" in p), "/", len(floor_pts), flush=True)

# --- 4. спавн ---
H = {"S": ("Growth_blob_S", 70), "M": ("Growth_blob_M", 168), "L": ("Growth_blob_L", 206),
     "W": ("Growth_wall_M", 53), "G": ("Growth_cluster", 186)}
spawned = []
idx = 0
batch = []
for p in plan:
    if p["kind"] == "floor" and "z" not in p:
        continue
    asset, hgt = H[p["mesh"]]
    df = p["df"] * random.uniform(0.9, 1.1)
    d = hgt*df
    s_t = 1 + 0.9*df
    s_n = 1 - 0.35*df
    yaw = random.uniform(0, 360)
    if p["kind"] == "floor":
        loc = {"x": p["x"], "y": p["y"], "z": p["z"]-d}
        rot = {"pitch": random.uniform(-6, 6), "yaw": yaw, "roll": random.uniform(-6, 6)}
        scale = {"x": s_t, "y": s_t, "z": s_n}
    else:
        # стена: нормаль +X для X0, -X для X1 (внутрь комнаты)
        west = p["kind"] == "wallX0"
        n = (1, 0, 0) if west else (-1, 0, 0)
        wx = X0+2 if west else X1-2
        wy = p["cy"] + p["dy"]
        wz = Z0 + 60 + p["dz"]
        pitch = 90.0 + random.uniform(-6, 6)   # acos(nz)=90 для горизонтальной нормали
        yaw = math.degrees(math.atan2(n[1], n[0])) + random.uniform(-10, 10)
        if p["mesh"] == "W":
            # ось нормали меша — локальная -Y
            roll = -90 + random.uniform(-15, 15)
            scale = {"x": s_t, "y": s_n, "z": s_t}
        else:
            # ось нормали — локальная +Z
            roll = random.uniform(-8, 8)
            scale = {"x": s_t, "y": s_t, "z": s_n}
        rot = {"pitch": pitch, "yaw": yaw, "roll": roll}
        loc = {"x": wx - n[0]*d, "y": wy, "z": wz}
    name = f"К08_Налёт_авто_{idx:03d}"
    idx += 1
    batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
        "asset_path": f"/Game/Growth/Meshes/{asset}", "name": name,
        "xform": {"location": loc, "rotation": rot, "scale": scale}, "snap_to_ground": False}})
    spawned.append(name)
    if len(batch) >= 30:
        mcp(batch); batch = []
        print(f"  spawn {idx}/{len(plan)}", flush=True)
if batch:
    mcp(batch)
print("spawned:", len(spawned), flush=True)
batch = [{"toolset": S, "tool": "set_actor_folder", "args": {
    "actor": {"refPath": f"{LVL}.{nm}"}, "folder_path": "Growth/Room_08/02_Patina"}} for nm in spawned]
mcp(batch)
mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("DONE", flush=True)
