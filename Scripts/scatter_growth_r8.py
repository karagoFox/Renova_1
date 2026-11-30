# -*- coding: utf-8 -*-
"""Редкая расстановка наростов в R8 с концентрацией в углах и на стыках.
Стык = близко к стене (для пола/потолка) или к полу/потолку (для стен).
Открытые плоскости — редкие точки (12%).
"""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap.L_Default_DevMap:PersistentLevel"

X0, X1 = 4045, 4850
Y0, Y1 = 2495, 5995
Z0, Z1 = 105, 505

STEP = 240          # крупный шаг сетки
JIT = 70
MIN_D = 180.0       # минимальная дистанция между наростами
SEAM = 110.0        # зона стыка
P_SEAM = 0.85       # вероятность оставить точку на стыке
P_OPEN = 0.12       # вероятность оставить точку на открытой плоскости
random.seed(20261123)

def mcp(batch):
    open("Scripts/_mcp_scatter8.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_scatter8.json"],
                         capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

def traces(rays):
    out = [None]*len(rays)
    B = 40
    for i in range(0, len(rays), B):
        chunk = rays[i:i+B]
        batch = [{"toolset": S, "tool": "trace_world",
                  "args": {"start": {"x": s[0], "y": s[1], "z": s[2]},
                           "end": {"x": e[0], "y": e[1], "z": e[2]}}} for s, e, n, k in chunk]
        r = mcp(batch)
        for j, d in enumerate(r):
            if d and d.get("returnValue") is not None:
                out[i+j] = d["returnValue"]
        print(f"  trace {i+len(chunk)}/{len(rays)}", flush=True)
    return out

rays = []
def add_ray(s, d, n, kind):
    rays.append((s, (s[0]+d[0], s[1]+d[1], s[2]+d[2]), n, kind))

x = X0+30
while x <= X1-30:
    y = Y0+30
    while y <= Y1-30:
        jx, jy = x+random.uniform(-JIT, JIT), y+random.uniform(-JIT, JIT)
        add_ray((jx, jy, Z1-10), (0, 0, -(Z1-Z0+50)), (0, 0, 1), "floor")
        add_ray((jx+53, jy+37, Z0+10), (0, 0, (Z1-Z0+50)), (0, 0, -1), "ceil")
        y += STEP
    x += STEP
y = Y0+30
while y <= Y1-30:
    z = Z0+40
    while z <= Z1-40:
        jy, jz = y+random.uniform(-JIT, JIT), z+random.uniform(-JIT*0.4, JIT*0.4)
        add_ray(((X0+X1)/2, jy, jz), (-(X1-X0), 0, 0), (1, 0, 0), "wallX0")
        add_ray(((X0+X1)/2, jy+53, jz+31), ((X1-X0), 0, 0), (-1, 0, 0), "wallX1")
        z += STEP
    y += STEP
x = X0+30
while x <= X1-30:
    z = Z0+40
    while z <= Z1-40:
        jx, jz = x+random.uniform(-JIT, JIT), z+random.uniform(-JIT*0.4, JIT*0.4)
        add_ray((jx, (Y0+Y1)/2, jz), (0, -(Y1-Y0), 0), (0, 1, 0), "wallY0")
        add_ray((jx+53, (Y0+Y1)/2, jz+31), (0, (Y1-Y0), 0), (0, -1, 0), "wallY1")
        z += STEP
    x += STEP

print("rays:", len(rays), flush=True)
dists = traces(rays)

hits = []
for (s, e, n, kind), d in zip(rays, dists):
    if d is None: continue
    L = math.dist(s, e)
    if d > L - 60: continue
    hx = s[0]+(e[0]-s[0])*d/L; hy = s[1]+(e[1]-s[1])*d/L; hz = s[2]+(e[2]-s[2])*d/L
    if not (X0-30 <= hx <= X1+30 and Y0-30 <= hy <= Y1+30 and Z0-60 <= hz <= Z1+30):
        continue
    # близость к стыку
    if kind in ("floor", "ceil"):
        seam = min(hx-X0, X1-hx, hy-Y0, Y1-hy) < SEAM
    else:
        seam = (hz-Z0) < SEAM or (Z1-hz) < SEAM
        # углы комнаты — повышенный приоритет
        corner = min(hy-Y0, Y1-hy) < SEAM
        if corner: seam = True
    keep = random.random() < (P_SEAM if seam else P_OPEN)
    if keep:
        hits.append({"p": [hx, hy, hz], "n": list(n), "kind": kind, "seam": seam})
print("hits kept:", len(hits), flush=True)

random.shuffle(hits)
kept = []
for h in hits:
    if all(math.dist(h["p"], k["p"]) >= MIN_D for k in kept):
        kept.append(h)
print("kept:", len(kept), flush=True)
json.dump(kept, open("Scripts/_r8_hits.json", "w"), ensure_ascii=False)

MESHES = {
    "S": ("Growth_blob_S", 70, "z"),
    "M": ("Growth_blob_M", 168, "z"),
    "L": ("Growth_blob_L", 206, "z"),
    "W": ("Growth_wall_M", 53, "y"),
    "G": ("Growth_cluster", 186, "z"),
}
def pick(kind, seam):
    r = random.random()
    if kind in ("wallX0", "wallX1", "wallY0", "wallY1"):
        return "W" if r < 0.6 else "S"
    if kind == "ceil":
        return "S" if r < 0.65 else "M"
    # floor: водная комната — крупные у кромок
    if seam:
        if r < 0.35: return "M"
        if r < 0.55: return "L"
        if r < 0.75: return "G"
        return "S"
    return "S" if r < 0.7 else "M"

spawned = []
B = 30
for i in range(0, len(kept), B):
    batch = []
    for j, h in enumerate(kept[i:i+B]):
        idx = i+j
        key = pick(h["kind"], h["seam"])
        asset, hgt, axis = MESHES[key]
        n = h["n"]
        df = random.uniform(0.15, 0.35)
        d = hgt*df
        s_t = 1 + 0.9*df
        s_n = 1 - 0.35*df
        px, py, pz = h["p"][0]-n[0]*d, h["p"][1]-n[1]*d, h["p"][2]-n[2]*d
        pitch = math.degrees(math.acos(max(-1, min(1, n[2]))))
        yaw = math.degrees(math.atan2(n[1], n[0])) + random.uniform(-15, 15)
        if axis == "y":
            roll = -90 + random.uniform(-20, 20)
            scale = {"x": s_t, "y": s_n, "z": s_t}
        else:
            roll = random.uniform(-8, 8)
            scale = {"x": s_t, "y": s_t, "z": s_n}
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"/Game/Growth/Meshes/{asset}", "name": f"К08_Налёт_авто_{idx:03d}",
            "xform": {"location": {"x": px, "y": py, "z": pz},
                      "rotation": {"pitch": pitch, "yaw": yaw, "roll": roll},
                      "scale": scale}, "snap_to_ground": False}})
    res = mcp(batch)
    for d in res:
        if d and d.get("returnValue"):
            spawned.append(d["returnValue"]["refPath"].split(":")[-1])
    print(f"  spawn {min(i+B,len(kept))}/{len(kept)}", flush=True)

print("spawned:", len(spawned), flush=True)
batch = [{"toolset": S, "tool": "set_actor_folder", "args": {
    "actor": {"refPath": f"{LVL}.{nm}"}, "folder_path": "Growth/Room_08/02_Patina"}} for nm in spawned]
mcp(batch)
mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("DONE", flush=True)
