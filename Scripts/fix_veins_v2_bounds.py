# -*- coding: utf-8 -*-
"""Удаляет только ошибочные в2 за границами своих комнат и дополняет сухие веера R06."""
import json, subprocess, math, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
MESH_DIR = "/Game/Growth/Meshes/"
MIX = [("Growth_vein_S", .25), ("Growth_vein_M", .25), ("Growth_vein_B", .12),
       ("Growth_vein_D", .10), ("Growth_vein_E", .05), ("Growth_vein_F", .10),
       ("Growth_vein_G", .07), ("Growth_vein_H", .06)]
ROOMS = {"05": (3200, 4070, 1100, 2470), "06": (1150, 3000, 1000, 2480),
         "14": (-1220, -320, 880, 2090)}
random.seed(29110606)


def mcp(batch):
    with open("Scripts/_mcp_vein_bounds.json", "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_vein_bounds.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = []
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            rows.append(json.loads(line))
    if len(rows) != len(batch):
        raise RuntimeError("MCP batch returned %d/%d rows" % (len(rows), len(batch)))
    return rows


def call(toolset, tool, args):
    p = subprocess.run(["python", MCP, "call", toolset, tool, json.dumps(args, ensure_ascii=False)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            return json.loads(line)
    raise RuntimeError("No MCP result: " + p.stderr[:300])


def pick():
    r, acc = random.random(), 0.0
    for mesh, weight in MIX:
        acc += weight
        if r <= acc:
            return mesh
    return MIX[0][0]


def inside(room, x, y):
    x0, x1, y0, y1 = ROOMS[room]
    return x0 + 10 <= x <= x1 - 10 and y0 + 10 <= y <= y1 - 10


data = json.load(open("Saved/veins_v2_live.json", encoding="utf-8"))["v2"]
outliers = []
for a in data:
    room = a["label"][1:3]
    if room not in ROOMS:
        continue
    loc = a["transform"]["location"]
    if not inside(room, loc["x"], loc["y"]):
        outliers.append(a)
for i in range(0, len(outliers), 25):
    mcp([{"toolset": S, "tool": "remove_from_scene", "args": {"actor": {"refPath": a["ref"]}}}
         for a in outliers[i:i + 25]])
print("removed outside", len(outliers), flush=True)

kept = [a for a in data if a not in outliers]
pts = json.load(open("Scripts/_growth_pts2.json", encoding="utf-8"))
parents = [p for p in pts["06"] if -120 <= p[2] <= 150 and inside("06", p[0], p[1])]
plan = []
for px, py, pz in parents:
    fan = [a for a in kept if a["label"].startswith("К06_") and
           math.dist((px, py), (a["transform"]["location"]["x"], a["transform"]["location"]["y"])) <= 80]
    need = max(0, 4 - len(fan))
    base = random.uniform(0, math.tau)
    for i in range(need):
        angle = base + i * math.tau / max(1, need) + random.uniform(-0.35, 0.35)
        plan.append({"x": px + 25 * math.cos(angle), "y": py + 25 * math.sin(angle),
                     "yaw": math.degrees(angle), "pz": pz})
    print("R06 parent", px, py, "existing fan", len(fan), "add", need, flush=True)

if plan:
    traces = mcp([{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in plan])
    counter = max(int(a["label"].rsplit("_", 1)[1]) for a in data if a["label"].startswith("К06_"))
    placed = 0
    for p, tr in zip(plan, traces):
        if tr.get("returnValue") is None or not inside("06", p["x"], p["y"]):
            continue
        z = 480 - tr["returnValue"]
        if not (-120 <= z <= 160) or abs(z - p["pz"]) > 120:
            continue
        counter += 1
        scale = random.uniform(0.8, 1.3) if random.random() < 0.85 else random.uniform(1.4, 2.2)
        mcp([{"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": "К06_Жила_в2_%03d" % counter,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - 2},
                      "rotation": {"pitch": 0, "yaw": p["yaw"], "roll": 0},
                      "scale": {"x": scale, "y": scale, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}}])
        placed += 1
    refs = call(S, "find_actors", {"name": "К06_Жила_в2_", "tag": "", "collision_channels": []}).get("returnValue", [])
    for i in range(0, len(refs), 25):
        mcp([{"toolset": S, "tool": "set_actor_folder",
              "args": {"actor": a, "folder_path": "Growth/Room_06/02_Patina"}} for a in refs[i:i + 25]])
    print("R06 added", placed, flush=True)

mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("saved", flush=True)
