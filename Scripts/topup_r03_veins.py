# -*- coding: utf-8 -*-
import json, subprocess, math

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"


def mcp(batch):
    with open("Scripts/_mcp_r03_topup.json", "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_r03_topup.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = [json.loads(line) for line in p.stdout.splitlines() if line.strip().startswith("{")]
    if len(rows) != len(batch):
        raise RuntimeError("MCP batch returned %d/%d" % (len(rows), len(batch)))
    return rows


def call(toolset, tool, args):
    p = subprocess.run(["python", MCP, "call", toolset, tool, json.dumps(args, ensure_ascii=False)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            return json.loads(line)
    raise RuntimeError("No MCP result")


data = json.load(open("Saved/veins_v2_verified.json", encoding="utf-8"))
actors = [a for a in data if a["label"].startswith("К03_")]
src = json.load(open("Saved/growth_parents_r03_r08.json", encoding="utf-8"))["03"]
parents = []
for a in src:
    if "_Пятно" not in (a["label"] or ""):
        continue
    p = a["transform"]["location"]
    if -120 <= p["z"] <= 160:
        parents.append((p["x"], p["y"], p["z"]))
parent = None
for p in parents:
    count = sum(math.dist((p[0], p[1]), (a["transform"]["location"]["x"],
                a["transform"]["location"]["y"])) <= 80 for a in actors)
    if count < 4:
        parent = p
        need = 4 - count
        break
if parent is None:
    print("no deficient parent")
    raise SystemExit(0)

px, py, pz = parent
candidates = []
for i in range(12):
    angle = i * math.tau / 12 + 0.17
    candidates.append({"x": px + 25 * math.cos(angle), "y": py + 25 * math.sin(angle),
                       "yaw": math.degrees(angle), "pz": pz})
traces = mcp([{"toolset": S, "tool": "trace_world", "args": {
    "start": {"x": p["x"], "y": p["y"], "z": 300},
    "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in candidates])
counter = max(int(a["label"].rsplit("_", 1)[1]) for a in actors)
placed = 0
for p, tr in zip(candidates, traces):
    if placed >= need:
        break
    if tr.get("returnValue") is None or not (2860 <= p["x"] <= 4020 and -400 <= p["y"] <= 1020):
        continue
    z = 300 - tr["returnValue"]
    if not (-120 <= z <= 160) or abs(z - pz) > 120:
        continue
    counter += 1
    scale = 0.95 if placed == 0 else 1.15
    mesh = "Growth_vein_H" if placed == 0 else "Growth_vein_G"
    mcp([{"toolset": S, "tool": "add_to_scene_from_asset", "args": {
        "asset_path": "/Game/Growth/Meshes/" + mesh,
        "name": "К03_Жила_в2_%03d" % counter,
        "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - 2},
                  "rotation": {"pitch": 0, "yaw": p["yaw"], "roll": 0},
                  "scale": {"x": scale, "y": scale, "z": 0.85}},
        "snap_to_ground": False}}])
    placed += 1
refs = call(S, "find_actors", {"name": "К03_Жила_в2_", "tag": "", "collision_channels": []}).get("returnValue", [])
for i in range(0, len(refs), 25):
    mcp([{"toolset": S, "tool": "set_actor_folder",
          "args": {"actor": a, "folder_path": "Growth/Room_03/02_Patina"}} for a in refs[i:i + 25]])
mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("parent", parent, "added", placed, "saved")
