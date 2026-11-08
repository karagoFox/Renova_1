import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"

unreal.EditorLevelLibrary.load_level(LEVEL)

door_class = unreal.load_class(None, "/Game/MY_Content/Doors/BP_Door.BP_Door_C")
unreal.log(f"door class: {door_class}")

with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus4_blockout_v2.json"), encoding="utf-8") as f:
    layout = json.load(f)
doors = [o for o in layout["objects"] if o.get("type") == "door"]

for a in list(unreal.EditorLevelLibrary.get_all_level_actors()):
    if a.get_actor_label().endswith("_полотно"):
        unreal.EditorLevelLibrary.destroy_actor(a)

for d in doors:
    yaw = d["yaw"]
    rad = math.radians(yaw)
    w = d["width"]
    hinge = (
        d["loc"][0] - math.cos(rad) * w / 2,
        d["loc"][1] - math.sin(rad) * w / 2,
        d["loc"][2],
    )
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        door_class, unreal.Vector(*hinge), unreal.Rotator(0, yaw, 0))
    if actor:
        actor.set_actor_scale3d(unreal.Vector(w / 300, 1, d["height"] / 300))
        actor.set_actor_label(d["name"] + "_BP")
        actor.set_folder_path("Blockout/Doors")
        unreal.log(f"Placed {d['name']}_BP")
    else:
        unreal.log_error(f"spawn failed: {d['name']}")

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Doors placed. Level saved.")
