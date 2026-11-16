# -*- coding: utf-8 -*-
"""Генерирует args-файлы для съёмки дампа уровня по чанкам (выполняется локально)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
ARGS = BASE / "args"
ARGS.mkdir(exist_ok=True)

TEMPLATE = '''import json

GROUPS = json.loads(r"""__GROUPS__""")

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

def run():
    folders = call("editor_toolset.toolsets.scene.SceneTools.get_folders", {})["returnValue"]
    out = []
    seen = set()
    for spec in GROUPS:
        g = spec["group"]
        children = spec.get("children")
        for fp in folders:
            if fp != g and not fp.startswith(g + "/"):
                continue
            if children is not None and fp != g:
                child = fp[len(g) + 1:].split("/")[0]
                if child not in children:
                    continue
            refs = call("editor_toolset.toolsets.scene.SceneTools.get_actors_in_folder", {"folder_path": fp, "recursive": False})["returnValue"]
            for a in refs:
                key = a["refPath"]
                if key in seen:
                    continue
                seen.add(key)
                xf = call("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", {"actor": a})["returnValue"]
                cls = call("editor_toolset.toolsets.object.ObjectTools.get_class", {"instance": a})["returnValue"]["refPath"]
                loc = xf["location"]; rot = xf["rotation"]; sc = xf["scale"]
                out.append({
                    "name": key.split(".")[-1],
                    "label": call("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"],
                    "class": cls.split(".")[-1] if cls else None,
                    "class_path": cls,
                    "folder": fp,
                    "loc": [loc["x"], loc["y"], loc["z"]],
                    "rot": [rot["pitch"], rot["yaw"], rot["roll"]],
                    "scale": [sc["x"], sc["y"], sc["z"]],
                })
    return {"chunk": "__CHUNK__", "count": len(out), "actors": out}
'''

ROOT_TEMPLATE = '''import json

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

def run():
    folders = call("editor_toolset.toolsets.scene.SceneTools.get_folders", {})["returnValue"]
    foldered = set()
    for fp in folders:
        refs = call("editor_toolset.toolsets.scene.SceneTools.get_actors_in_folder", {"folder_path": fp, "recursive": False})["returnValue"]
        for a in refs:
            foldered.add(a["refPath"])
    allrefs = call("editor_toolset.toolsets.scene.SceneTools.find_actors", {"name": "", "tag": "", "collision_channels": []})["returnValue"]
    out = []
    for a in allrefs:
        if a["refPath"] in foldered:
            continue
        xf = call("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", {"actor": a})["returnValue"]
        cls = call("editor_toolset.toolsets.object.ObjectTools.get_class", {"instance": a})["returnValue"]["refPath"]
        loc = xf["location"]; rot = xf["rotation"]; sc = xf["scale"]
        out.append({
            "name": a["refPath"].split(".")[-1],
            "label": call("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"],
            "class": cls.split(".")[-1] if cls else None,
            "class_path": cls,
            "folder": "(root)",
            "loc": [loc["x"], loc["y"], loc["z"]],
            "rot": [rot["pitch"], rot["yaw"], rot["roll"]],
            "scale": [sc["x"], sc["y"], sc["z"]],
        })
    return {"chunk": "__CHUNK__", "count": len(out), "actors": out}
'''

# (имя, [(группа, дети или None), ...]) — дети = первый уровень подпапок
CHUNKS = [
    ("C01", [("Lighting", None), ("Quest", None)]),
    ("C02", [("Art", None)]),
    ("C03", [("Details", None), ("Structures_M3", None)]),
    ("C04", [("Blockout_M2", None)]),
    ("C05", [("Structures_M2", None)]),
    ("C06", [("Blockout", ["CeilingLines", "Doors", "Room_02"])]),
    ("C07", [("Blockout", ["Room_06", "Room_08"])]),
    ("C08", [("Blockout_M3", None)]),
    ("C09", [("Lighting_M3", None)]),
    ("C10", [("Structures", None)]),
    ("C11", [("Lighting_M2", None)]),
    ("C12", [("ArtPipes", ["Room_02", "Room_03", "Room_04", "Room_05", "Room_07"])]),
    ("C13", [("ArtPipes", ["Room_08", "Room_09", "Room_10", "Room_11", "Room_12", "Room_13", "Room_14"])]),
    ("C14", [("System", ["Room_01", "Room_03", "Room_04", "Room_05", "Room_06"])]),
    ("C15", [("System", ["Room_07", "Room_08", "Room_09", "Room_10", "Room_12", "Room_13"])]),
    ("C16", [("Details_M2", ["Lift_02", "Room_01", "Room_02", "Room_03"])]),
    ("C17", [("Details_M2", ["Room_04", "Room_05", "Room_06", "Room_09"])]),
    ("C18", [("Details_M2", ["Room_10", "Room_10B", "Room_12", "Room_14", "Room_15", "Room_16"])]),
    ("C19", [("System_M2", ["Corr_08E", "Lift_02", "Room_01", "Room_02", "Room_03", "Room_04"])]),
    ("C20", [("System_M2", ["Room_05", "Room_06", "Room_07", "Room_08", "Room_08B"])]),
    ("C21", [("System_M2", ["Room_09", "Room_10", "Room_10B", "Room_11", "Room_12", "Room_13", "Room_14", "Room_15", "Room_16"])]),
    ("C22", [("Growth", ["Corridor_to_07", "Room_01", "Room_02", "Room_03"])]),
    ("C23", [("Growth", ["Room_04", "Room_05", "Room_06", "Room_07", "Room_08"])]),
    ("C24", [("Growth", ["Room_09", "Room_10", "Room_11", "Room_12", "Room_13", "Room_14"])]),
    ("C25", [("System_M3", ["Corr_09", "Corr_1015", "Corr_12"])]),
    ("C26", [("System_M3", ["Room_02", "Room_02T", "Room_03", "Room_04"])]),
    ("C27", [("System_M3", ["Room_05", "Room_06", "Room_07", "Room_08", "Room_09", "Room_10"])]),
    ("C28", [("System_M3", ["Room_11", "Room_12", "Room_13", "Room_15", "Room_16"])]),
    ("C29", [("Growth_M2", ["Corr_08E", "Lift_02", "Room_01", "Room_02", "Room_03", "Room_04"])]),
    ("C30", [("Growth_M2", ["Room_05", "Room_06", "Room_07", "Room_08", "Room_08B", "Room_09"])]),
    ("C31", [("Growth_M2", ["Room_10", "Room_10B", "Room_11", "Room_12", "Room_13", "Room_14", "Room_15", "Room_16"])]),
    ("C32", [("Growth_M3", ["Corr_09", "Corr_1015", "Corr_12"])]),
    ("C33", [("Growth_M3", ["Corr_15", "Corr_16"])]),
    ("C34", [("Growth_M3", ["Room_01", "Room_02", "Room_02T", "Room_03"])]),
    ("C35", [("Growth_M3", ["Room_04", "Room_05", "Room_06", "Room_07", "Room_08"])]),
    ("C36", [("Growth_M3", ["Room_09", "Room_10", "Room_11", "Room_12"])]),
    ("C37", [("Growth_M3", ["Room_13", "Room_14", "Room_15", "Room_16"])]),
    ("C38", "ROOT"),
    ("C39", [("Details_M3", None)]),
]

manifest = []
for name, spec in CHUNKS:
    if spec == "ROOT":
        script = ROOT_TEMPLATE.replace("__CHUNK__", name)
    else:
        groups = [{"group": g, "children": ch} for g, ch in spec]
        script = TEMPLATE.replace("__GROUPS__", json.dumps(groups, ensure_ascii=False)).replace("__CHUNK__", name)
    args_path = ARGS / f"{name}.args.json"
    args_path.write_text(json.dumps({"script": script}, ensure_ascii=False), encoding="utf-8")
    manifest.append({"name": name, "args": str(args_path)})
    print(f"{name}: {'ROOT' if spec == 'ROOT' else sum(1 for _ in [0]) and spec}")

(BASE / "chunks_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"manifest: {len(manifest)} chunks")
