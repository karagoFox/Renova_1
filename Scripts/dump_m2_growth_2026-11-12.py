import unreal, json, os
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SCRIPT_DIR, "level_dump_m2_growth_2026-11-12.json")
unreal.EditorLevelLibrary.load_level("/Game/TFPMovement/Demo/Levels/L_Default_DevMap")
data = []
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    try:
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        sc = a.get_actor_scale3d()
        data.append({
            "label": a.get_actor_label(),
            "class": a.get_class().get_name(),
            "folder": str(a.get_folder_path()),
            "loc": [round(loc.x,1), round(loc.y,1), round(loc.z,1)],
            "rot": [round(rot.pitch,1), round(rot.yaw,1), round(rot.roll,1)],
            "scale": [round(sc.x,2), round(sc.y,2), round(sc.z,2)],
        })
    except Exception:
        pass
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
unreal.log(f"DUMPED {len(data)} actors")
