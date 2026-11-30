# -*- coding: utf-8 -*-
"""Веера жил -4 в R03/R08 от локальных органических пятен, не от объектов других этажей."""
import json, subprocess, math, random, glob, collections

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
MESH_DIR = "/Game/Growth/Meshes/"
MIX = [("Growth_vein_S", .25), ("Growth_vein_M", .25), ("Growth_vein_B", .12),
       ("Growth_vein_D", .10), ("Growth_vein_E", .05), ("Growth_vein_F", .10),
       ("Growth_vein_G", .07), ("Growth_vein_H", .06)]
random.seed(29110308)
ROOMS = {"03": (2850, 4030, -410, 1030), "08": (4045, 4850, 2495, 5995)}


def mcp(batch):
    with open("Scripts/_mcp_vein_r03_r08.json", "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_vein_r03_r08.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = []
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            rows.append(json.loads(line))
    if len(rows) != len(batch):
        raise RuntimeError("MCP batch returned %d/%d rows: %s" % (len(rows), len(batch), p.stderr[:200]))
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


def scale_xy():
    return random.uniform(0.8, 1.3) if random.random() < 0.85 else random.uniform(1.4, 2.2)


source = json.load(open("Saved/growth_parents_r03_r08.json", encoding="utf-8"))
maxidx = collections.defaultdict(int)
for f in glob.glob("Saved/veins_dump_*.json"):
    for a in json.load(open(f, encoding="utf-8")):
        name = a.get("label", "")
        if "_Жила_" in name:
            try:
                maxidx[name[1:3]] = max(maxidx[name[1:3]], int(name.rsplit("_", 1)[1]))
            except ValueError:
                pass

for room in ("03", "08"):
    parents = []
    for a in source[room]:
        label = a.get("label") or ""
        loc = a["transform"]["location"]
        if label.startswith("К%s_Пятно" % room) and -120 <= loc["z"] <= 160:
            parents.append((loc["x"], loc["y"], loc["z"]))
    plan = []
    for px, py, pz in parents:
        count = random.randint(4, 6)
        base = random.uniform(0, math.tau)
        for i in range(count):
            angle = base + i * math.tau / count + random.uniform(-0.5, 0.5)
            plan.append({"x": px + 25 * math.cos(angle), "y": py + 25 * math.sin(angle),
                         "yaw": math.degrees(angle), "pz": pz})
    used = set()
    for i, (px, py, pz) in enumerate(parents):
        best, best_j, distance = None, -1, 1e9
        for j, (qx, qy, qz) in enumerate(parents):
            if i == j or (j, i) in used:
                continue
            d = math.dist((px, py), (qx, qy))
            if d < distance:
                best, best_j, distance = (qx, qy), j, d
        used.add((i, best_j))
        if best and 150 < distance < 1500:
            steps = max(2, int(distance / 120))
            for step in range(1, steps):
                t = step / steps
                angle = math.degrees(math.atan2(best[1] - py, best[0] - px)) + random.uniform(-30, 30)
                plan.append({"x": px + (best[0] - px) * t + random.uniform(-25, 25),
                             "y": py + (best[1] - py) * t + random.uniform(-25, 25),
                             "yaw": angle, "pz": pz})
    traces = mcp([{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 300},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in plan])
    counter = maxidx[room]
    placed = 0
    x0, x1, y0, y1 = ROOMS[room]
    for p, tr in zip(plan, traces):
        if tr.get("returnValue") is None:
            continue
        if not (x0 + 10 <= p["x"] <= x1 - 10 and y0 + 10 <= p["y"] <= y1 - 10):
            continue
        z = 300 - tr["returnValue"]
        if not (-120 <= z <= 160) or abs(z - p["pz"]) > 120:
            continue
        counter += 1
        scale = scale_xy()
        mcp([{"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": "К%s_Жила_в2_%03d" % (room, counter),
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - 2},
                      "rotation": {"pitch": 0, "yaw": p["yaw"], "roll": 0},
                      "scale": {"x": scale, "y": scale, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}}])
        placed += 1
    refs = call(S, "find_actors", {"name": "К%s_Жила_в2_" % room, "tag": "", "collision_channels": []}).get("returnValue", [])
    for i in range(0, len(refs), 25):
        mcp([{"toolset": S, "tool": "set_actor_folder",
              "args": {"actor": a, "folder_path": "Growth/Room_%s/02_Patina" % room}} for a in refs[i:i + 25]])
    print("R%s parents=%d planned=%d placed=%d" % (room, len(parents), len(plan), placed), flush=True)

mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("saved", flush=True)
