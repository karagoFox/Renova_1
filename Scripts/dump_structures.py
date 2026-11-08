import unreal
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "structures_dump.json")
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

unreal.EditorLevelLibrary.load_level(LEVEL)

actors = unreal.EditorLevelLibrary.get_all_level_actors()
data = []
for a in actors:
    try:
        folder = str(a.get_folder_path())
        if not (folder.startswith("Structures") or folder == "None"):
            continue
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scale = a.get_actor_scale3d()
        mesh = None
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps:
            sm = comps[0].static_mesh
            if sm:
                mesh = sm.get_path_name()
        data.append({
            "label": a.get_actor_label(),
            "folder": folder,
            "mesh": mesh,
            "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
            "rot": [round(rot.roll, 1), round(rot.pitch, 1), round(rot.yaw, 1)],
            "scale": [round(scale.x, 3), round(scale.y, 3), round(scale.z, 3)],
        })
    except Exception:
        pass

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

unreal.log(f"DUMPED {len(data)} structures")
