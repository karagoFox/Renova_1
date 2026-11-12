import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
BP_PATH = "/Game/MY_Content/Doors"
BP_NAME = "BP_Door"

# ---------- 1. Создание Blueprint ----------
if unreal.EditorAssetLibrary.does_asset_exist(f"{BP_PATH}/{BP_NAME}"):
    unreal.EditorAssetLibrary.delete_asset(f"{BP_PATH}/{BP_NAME}")

factory = unreal.BlueprintFactory()
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(BP_NAME, BP_PATH, unreal.Blueprint, factory)
assert bp, "BP not created"

sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sub.k2_gather_subobject_data_for_blueprint(context=bp)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
root = handles[0]
for h in handles:
    if lib.is_default_scene_root(lib.get_data(h)):
        root = h
        break


def add_component(cls, parent):
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", parent)
    params.set_editor_property("new_class", cls)
    params.set_editor_property("blueprint_context", bp)
    handle, fail = sub.add_new_subobject(params)
    if not handle:
        raise RuntimeError(f"add_subobject failed: {fail}")
    return handle


def get_template(handle):
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    data = lib.get_data(handle)
    return lib.get_object_for_blueprint(data, bp)


hinge_h = add_component(unreal.SceneComponent, root)
panel_h = add_component(unreal.StaticMeshComponent, hinge_h)
box_h = add_component(unreal.BoxComponent, root)

panel = get_template(panel_h)
cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
panel.set_editor_property("static_mesh", cube)
panel.set_editor_property("relative_location", unreal.Vector(150, 0, 150))
panel.set_editor_property("relative_scale3d", unreal.Vector(2.9, 0.1, 2.9))

box = get_template(box_h)
box.set_editor_property("box_extent", unreal.Vector(200, 60, 200))
box.set_editor_property("relative_location", unreal.Vector(150, 0, 150))

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset(f"{BP_PATH}/{BP_NAME}")
unreal.log("BP_Door created with Hinge/DoorPanel/Box")

# ---------- 2. Замена статичных полотен на BP ----------
with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus4_blockout_v2.json"), encoding="utf-8") as f:
    layout = json.load(f)
doors = [o for o in layout["objects"] if o.get("type") == "door"]

unreal.EditorLevelLibrary.load_level(LEVEL)

for a in list(unreal.EditorLevelLibrary.get_all_level_actors()):
    if a.get_actor_label().endswith("_полотно"):
        unreal.EditorLevelLibrary.destroy_actor(a)

door_class = unreal.BlueprintEditorLibrary.generated_class(bp)
for d in doors:
    yaw = d["yaw"]
    rad = math.radians(yaw)
    w = d["width"]
    hinge = (
        d["loc"][0] - math.cos(rad) * w / 2,
        d["loc"][1] - math.sin(rad) * w / 2,
        d["loc"][2],
    )
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        bp, unreal.Vector(*hinge),
        unreal.Rotator(pitch=0.0, yaw=float(yaw), roll=0.0))  # позиционный порядок - (roll,pitch,yaw)! только ключи
    if actor:
        actor.set_actor_scale3d(unreal.Vector(w / 300, 1, d["height"] / 300))
        actor.set_actor_label(d["name"] + "_BP")
        actor.set_folder_path("Blockout/Doors")
        unreal.log(f"Placed {d['name']}_BP")

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Doors done. Level saved.")
