# -*- coding: utf-8 -*-
"""Генератор чанков дампа staticMesh для этажа -4 (поиск заглушек)."""
import json
from pathlib import Path

BASE = Path(__file__).parent
SCRIPT = '''import json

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
                rec = {"name": key.split(".")[-1], "folder": fp}
                try:
                    rec["label"] = call("editor_toolset.toolsets.actor.ActorTools.get_label", {"actor": a})["returnValue"]
                    root = call("editor_toolset.toolsets.actor.ActorTools.get_root_component", {"actor": a})["returnValue"]
                    pr = call("editor_toolset.toolsets.object.ObjectTools.get_properties", {"instance": root, "properties": ["staticMesh"]})["returnValue"]
                    rec["mesh"] = pr.get("staticMesh", {}).get("refPath") if isinstance(pr, dict) else str(pr)[:200]
                except Exception as e:
                    rec["error"] = str(e)[:150]
                out.append(rec)
    return {"chunk": "__NAME__", "count": len(out), "actors": out}
'''

SPECS = [
    ("M01", [{"group": "System", "children": None}]),
    ("M02", [{"group": "ArtPipes", "children": None}]),
    ("M03", [{"group": "Details", "children": None}, {"group": "Art", "children": None}]),
    ("M04", [{"group": "Blockout", "children": None}]),
]

for name, groups in SPECS:
    s = SCRIPT.replace("__GROUPS__", json.dumps(groups, ensure_ascii=False)).replace("__NAME__", name)
    (BASE / "args" / f"{name}.args.json").write_text(
        json.dumps({"script": s}, ensure_ascii=False), encoding="utf-8")
    print(name, "written")
