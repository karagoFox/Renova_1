import unreal
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "level_dump.json")
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

unreal.EditorLevelLibrary.load_level(LEVEL)

actors = unreal.EditorLevelLibrary.get_all_level_actors()
data = []
for a in actors:
    try:
        loc = a.get_actor_location()
        data.append({
            "label": a.get_actor_label(),
            "class": a.get_class().get_name(),
            "folder": str(a.get_folder_path()),
            "loc": [round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)],
        })
    except Exception:
        pass

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)

unreal.log(f"DUMPED {len(data)} actors to {OUT}")
