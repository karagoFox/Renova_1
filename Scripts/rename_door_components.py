import unreal

bp = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Doors/BP_Door")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sub.k2_gather_subobject_data_for_blueprint(context=bp)

renamed = set()
for h in handles:
    d = lib.get_data(h)
    if not lib.is_component(d) or lib.is_default_scene_root(d):
        continue
    obj = lib.get_object_for_blueprint(d, bp)
    cls = obj.get_class().get_name()
    if cls == "SceneComponent":
        new_name = "Hinge"
    elif cls == "StaticMeshComponent":
        new_name = "DoorPanel"
    elif cls == "BoxComponent":
        new_name = "Box"
    else:
        continue
    if new_name in renamed:
        continue
    try:
        sub.rename_subobject(h, new_name)
        renamed.add(new_name)
        unreal.log(f"renamed {cls} -> {new_name}")
    except Exception as e:
        unreal.log_error(f"rename {cls}: {e}")

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset("/Game/MY_Content/Doors/BP_Door")
unreal.log("Rename done. BP saved.")
