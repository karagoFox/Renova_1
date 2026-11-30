# -*- coding: utf-8 -*-
"""Трассировочная расстановка наростов в R6 (этаж -4).
Фазы: TRACE (лучи от граней комнаты внутрь) -> PLACE (фильтр, прунинг, спавн).
"""
import json, subprocess, math, random, sys, os

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
A = "editor_toolset.toolsets.actor.ActorTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap.L_Default_DevMap:PersistentLevel"

# интерьер R6 по зондировке
X0, X1 = 3055, 4055
Y0, Y1 = 1355, 2445
Z0, Z1 = 105, 505

STEP = 120
JIT = 45
random.seed(20261123)

def mcp(batch):
    open("Scripts/_mcp_scatter.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_scatter.json"],
                         capture_output=True, text=True).stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

def traces(rays):
    """rays: list of (start, end). Возвращает dist|None."""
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

# ---------- собрать лучи ----------
rays = []   # (start, end, normal, kind)
def add_ray(s, d, n, kind):
    e = (s[0]+d[0], s[1]+d[1], s[2]+d[2])
    rays.append((s, e, n, kind))

# пол: сверху вниз
x = X0+40
while x <= X1-40:
    y = Y0+40
    while y <= Y1-40:
        jx, jy = x+random.uniform(-JIT, JIT), y+random.uniform(-JIT, JIT)
        add_ray((jx, jy, Z1-10), (0, 0, -(Z1-Z0+50)), (0, 0, 1), "floor")
        add_ray((jx+37, jy+29, Z0+10), (0, 0, (Z1-Z0+50)), (0, 0, -1), "ceil")
        y += STEP
    x += STEP
# стены X0 (лучи +X в стену x=X0): старт внутри
y = Y0+40
while y <= Y1-40:
    z = Z0+40
    while z <= Z1-30:
        jy, jz = y+random.uniform(-JIT, JIT), z+random.uniform(-JIT*0.5, JIT*0.5)
        add_ray(((X0+X1)/2, jy, jz), (-(X1-X0), 0, 0), (1, 0, 0), "wall")
        add_ray(((X0+X1)/2, jy+41, jz+23), ((X1-X0), 0, 0), (-1, 0, 0), "wall")
        z += STEP
    y += STEP
# стены Y
x = X0+40
while x <= X1-40:
    z = Z0+40
    while z <= Z1-30:
        jx, jz = x+random.uniform(-JIT, JIT), z+random.uniform(-JIT*0.5, JIT*0.5)
        add_ray((jx, (Y0+Y1)/2, jz), (0, -(Y1-Y0), 0), (0, 1, 0), "wall")
        add_ray((jx+41, (Y0+Y1)/2, jz+23), (0, (Y1-Y0), 0), (0, -1, 0), "wall")
        z += STEP
    x += STEP

print("rays:", len(rays), flush=True)
dists = traces(rays)

hits = []
for (s, e, n, kind), d in zip(rays, dists):
    if d is None: continue
    L = math.dist(s, e)
    if d > L - 60:  # промах сквозь проём
        continue
    hx = s[0] + (e[0]-s[0])*d/L; hy = s[1] + (e[1]-s[1])*d/L; hz = s[2] + (e[2]-s[2])*d/L
    if not (X0-30 <= hx <= X1+30 and Y0-30 <= hy <= Y1+30 and Z0-30 <= hz <= Z1+30):
        continue
    hits.append({"p": [hx, hy, hz], "n": list(n), "kind": kind})
print("hits:", len(hits), flush=True)

# ---------- прунинг ----------
hits.sort(key=lambda h: random.random())
kept = []
MIN_D = 110.0
for h in hits:
    ok = True
    for k in kept:
        if math.dist(h["p"], k["p"]) < MIN_D:
            ok = False; break
    if ok: kept.append(h)
print("kept:", len(kept), flush=True)
json.dump(kept, open("Scripts/_r6_hits.json", "w"), ensure_ascii=False)

# ---------- спавн ----------
MESHES = {  # имя: (asset, высота, ось_нормали)
    "S": ("Growth_blob_S", 70, "z"),
    "M": ("Growth_blob_M", 168, "z"),
    "L": ("Growth_blob_L", 206, "z"),
    "W": ("Growth_wall_M", 53, "y"),
    "C": ("Growth_column", 422, "z"),
    "G": ("Growth_cluster", 186, "z"),
}
def pick(kind):
    r = random.random()
    if kind == "wall":
        return "W" if r < 0.55 else ("S" if r < 0.8 else "M")
    if kind == "ceil":
        return "S" if r < 0.5 else ("M" if r < 0.85 else "G")
    # floor
    if r < 0.30: return "S"
    if r < 0.55: return "M"
    if r < 0.70: return "L"
    if r < 0.80: return "G"
    if r < 0.86: return "C"
    return "S"

spawned = []
B = 30
for i in range(0, len(kept), B):
    batch = []
    for j, h in enumerate(kept[i:i+B]):
        idx = i + j
        key = pick(h["kind"])
        asset, hgt, axis = MESHES[key]
        n = h["n"]
        df = random.uniform(0.15, 0.35)         # доля вдавливания
        d = hgt * df
        s_t = 1 + 1.3 * df                       # растекание по поверхности
        s_n = 1 - 0.45 * df                      # сплющивание по нормали
        px, py, pz = h["p"][0]-n[0]*d, h["p"][1]-n[1]*d, h["p"][2]-n[2]*d
        nz = n[2]
        pitch = math.degrees(math.acos(max(-1, min(1, nz))))
        yaw = math.degrees(math.atan2(n[1], n[0])) + random.uniform(-15, 15)
        if axis == "y":
            roll = -90 + random.uniform(-20, 20)
            scale = {"x": s_t, "y": s_n, "z": s_t}
        else:
            roll = random.uniform(-8, 8)
            scale = {"x": s_t, "y": s_t, "z": s_n}
        if key == "C":
            scale["z"] = min(scale["z"], 400.0/422.0)
        name = f"К06_Налёт_авто_{idx:03d}"
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"/Game/Growth/Meshes/{asset}", "name": name,
            "xform": {"location": {"x": px, "y": py, "z": pz},
                      "rotation": {"pitch": pitch, "yaw": yaw, "roll": roll},
                      "scale": scale}, "snap_to_ground": False}})
    res = mcp(batch)
    for j, d in enumerate(res):
        if d and d.get("returnValue"):
            rp = d["returnValue"].get("refPath", "")
            spawned.append(rp.split(":")[-1])
    print(f"  spawn {min(i+B,len(kept))}/{len(kept)}", flush=True)

print("spawned:", len(spawned), flush=True)
# папка + сохранение
batch = [{"toolset": S, "tool": "set_actor_folder", "args": {
    "actor": {"refPath": f"{LVL}.{nm}"}, "folder_path": "Growth/Room_06/02_Patina"}} for nm in spawned]
mcp(batch)
mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("DONE", flush=True)
