import json

SCN = "editor_toolset.toolsets.scene.SceneTools."
ACT = "editor_toolset.toolsets.actor.ActorTools."
OBJ = "editor_toolset.toolsets.object.ObjectTools."
AST = "editor_toolset.toolsets.asset.AssetTools."

def folders():
    return execute_tool(SCN + "get_folders", "{}")["returnValue"]

def actors_in(folder):
    return execute_tool(SCN + "get_actors_in_folder",
                        json.dumps({"folder_path": folder, "recursive": False}))["returnValue"]

def transform(ref):
    return execute_tool(ACT + "get_actor_transform",
                        json.dumps({"actor": {"refPath": ref}}))["returnValue"]

def label(ref):
    return execute_tool(ACT + "get_label",
                        json.dumps({"actor": {"refPath": ref}}))["returnValue"]

def components(ref):
    return execute_tool(ACT + "get_components",
                        json.dumps({"actor": {"refPath": ref}}))["returnValue"]

def mesh_of(comp_ref):
    raw = execute_tool(OBJ + "get_properties",
                       json.dumps({"instance": {"refPath": comp_ref},
                                   "properties": ["StaticMesh"]}))["returnValue"]
    d = json.loads(raw)
    sm = d["StaticMesh"]
    return sm["refPath"] if sm else None

def run():
    seen = {}
    for f in folders():
        for a in actors_in(f):
            seen[a["refPath"]] = f
    out = []
    for ref, folder in seen.items():
        t = transform(ref)
        loc = t["location"]
        z = loc["z"]
        if z < 380.0 or z > 1080.0:
            continue
        comps = components(ref)
        mesh = None
        for c in comps:
            cp = c["refPath"]
            if "StaticMeshComponent" in cp:
                mesh = mesh_of(cp)
                break
        out.append({"ref": ref, "folder": folder, "label": label(ref),
                    "loc": [loc["x"], loc["y"], z],
                    "rot": [t["rotation"]["pitch"], t["rotation"]["yaw"], t["rotation"]["roll"]],
                    "scale": [t["scale"]["x"], t["scale"]["y"], t["scale"]["z"]],
                    "mesh": mesh})
    execute_tool(AST + "write_file", json.dumps({
        "file_path": "E:/Games-with-AI/Renova 5.8/Saved/m3_dump.json",
        "content": json.dumps(out)}))
    return {"actors_total": len(seen), "m3_band": len(out)}
