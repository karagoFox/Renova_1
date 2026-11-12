# Снимок уровня после ручных правок владельца 11.11.2026 (этаж -2, эталон).
# Только чтение: load_level + dump, БЕЗ сохранения уровня.
import json
import os

import unreal

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "level_dump_m2_objects_2026-11-11.json")
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

unreal.EditorLevelLibrary.load_level(LEVEL)
actors = unreal.EditorLevelLibrary.get_all_level_actors()
data = []
for actor in actors:
    try:
        loc = actor.get_actor_location()
        rot = actor.get_actor_rotation()
        scale = actor.get_actor_scale3d()
        item = {
            "label": actor.get_actor_label(),
            "class": actor.get_class().get_name(),
            "class_path": actor.get_class().get_path_name(),
            "folder": str(actor.get_folder_path()),
            "loc": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
            "rot": [round(rot.pitch, 3), round(rot.yaw, 3), round(rot.roll, 3)],
            "scale": [round(scale.x, 4), round(scale.y, 4), round(scale.z, 4)],
            "tags": [str(tag) for tag in actor.tags],
        }
        if isinstance(actor, unreal.StaticMeshActor):
            component = actor.static_mesh_component
            mesh = component.static_mesh
            item["mesh"] = mesh.get_path_name() if mesh else None
            item["materials"] = [
                component.get_material(i).get_path_name() if component.get_material(i) else None
                for i in range(component.get_num_materials())
            ]
        data.append(item)
    except Exception as exc:
        unreal.log_warning(f"Dump skipped {actor.get_name()}: {exc}")

with open(OUT, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=1)

unreal.log(f"FULL DUMPED {len(data)} actors to {OUT}")
