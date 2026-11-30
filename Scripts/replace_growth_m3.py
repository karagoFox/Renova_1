# -*- coding: utf-8 -*-
"""Replace sphere placeholders in Growth_M3 with real growth models.
Patina -> Growth_blob_S/M/L; Clutch -> Growth_cluster; Eggs -> Egg_Shell(+Egg_Core).
Pivot correction: sphere pivot is centered, models have bottom pivot.
"""
import json, os, re, subprocess

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
TMP = os.path.join(WS, "Scripts/tmp_m3")

d = json.load(open(os.path.join(WS, "Saved/m3_dump.json")))
g = [a for a in d if a["folder"].startswith("Growth_M3") and a["mesh"] and "Sphere" in a["mesh"]
     and not a["folder"].endswith("01_Slime")]

BLOBS = {  # name: (size_x, size_y, size_z)
    "S": (114.0, 98.0, 70.0),
    "M": (224.0, 182.0, 168.0),
    "L": (350.0, 303.0, 210.0),
}
CLUSTER = (208.0, 173.0, 186.0)

calls = []       # interleaved remove + adds
add_meta = []    # (folder,) per add in order

def scn(tool, args):
    return {"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": tool, "args": args}

def add(asset, name, loc, scale):
    calls.append(scn("add_to_scene_from_asset", {
        "asset_path": asset, "name": name,
        "xform": {"location": {"x": loc[0], "y": loc[1], "z": loc[2]},
                  "rotation": {"pitch": 0.0, "yaw": 0.0, "roll": 0.0},
                  "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}},
        "snap_to_ground": False}))

for a in g:
    folder = a["folder"]
    label = a["label"]
    loc = a["loc"]
    s = a["scale"]
    zbase = loc[2] - 50.0 * s[2]
    calls.append(scn("remove_from_scene", {"actor": {"refPath": a["ref"]}}))
    if folder.endswith("02_Patina"):
        size = "S" if s[0] < 1.5 else ("M" if s[0] < 2.0 else "L")
        dim = BLOBS[size]
        asset = "/Game/Growth/Meshes/UV/Growth_blob_" + size
        sc = (100.0 * s[0] / dim[0], 100.0 * s[1] / dim[1], 100.0 * s[2] / dim[2])
        add(asset, label, (loc[0], loc[1], zbase), sc)
        add_meta.append(folder)
    else:
        kind = label.split("_")[1]
        if kind == "Кладка":
            sc = (100.0 * s[0] / CLUSTER[0], 100.0 * s[1] / CLUSTER[1], 100.0 * s[2] / CLUSTER[2])
            add("/Game/Growth/Meshes/UV/Growth_cluster", label, (loc[0], loc[1], zbase), sc)
            add_meta.append(folder)
        else:
            esc = (s[0], s[1], s[2])  # egg shell is ~1m, sphere scale ~0.38 matches
            add("/Game/Growth/Meshes/Egg_Shell", label, (loc[0], loc[1], zbase), esc)
            add_meta.append(folder)
            if kind == "Икринка":
                add("/Game/Growth/Meshes/Egg_Core", label + "_Core", (loc[0], loc[1], zbase), esc)
                add_meta.append(folder)

print("total calls:", len(calls), "adds:", len(add_meta))
refs = []
CH = 40
for i in range(0, len(calls), CH):
    fn = os.path.join(TMP, "gr_%d.json" % i)
    with open(fn, "w") as f:
        json.dump(calls[i:i + CH], f)
    out = subprocess.run(["python", MCP, "batch", "@" + fn], capture_output=True, text=True)
    if "ERROR" in out.stdout:
        print("ERR chunk", i, out.stdout[:400])
    refs += re.findall(r'"refPath":"([^"]+)"', out.stdout)
    print("chunk", i, "ok", out.stdout.count(" ok"), "refs", len(refs))

json.dump(refs, open(os.path.join(TMP, "growth_refs.json"), "w"))
json.dump(add_meta, open(os.path.join(TMP, "growth_meta.json"), "w"))

# folders
fcalls = [scn("set_actor_folder", {"actor": {"refPath": r}, "folder_path": f})
          for r, f in zip(refs, add_meta)]
for i in range(0, len(fcalls), CH):
    fn = os.path.join(TMP, "grf_%d.json" % i)
    with open(fn, "w") as f:
        json.dump(fcalls[i:i + CH], f)
    out = subprocess.run(["python", MCP, "batch", "@" + fn], capture_output=True, text=True)
print("folders done for", len(refs), "refs")
