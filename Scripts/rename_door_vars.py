import unreal

bp = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Doors/BP_Door")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary

unreal.log(f"rename_subobject_member_variable doc: {sub.rename_subobject_member_variable.__doc__}")

handles = sub.k2_gather_subobject_data_for_blueprint(context=bp)
done = set()
for h in handles:
    d = lib.get_data(h)
    if not lib.is_component(d) or lib.is_default_scene_root(d):
        continue
    obj = lib.get_object_for_blueprint(d, bp)
    cls = obj.get_class().get_name()
    target = {"SceneComponent": "Hinge", "StaticMeshComponent": "DoorPanel", "BoxComponent": "Box"}.get(cls)
    if not target or target in done:
        continue
    try:
        current = lib.get_variable_name(d)
        result = sub.rename_subobject_member_variable(bp, h, target)
        unreal.log(f"member rename {current} -> {target}: {result}")
        done.add(target)
    except Exception as e:
        unreal.log_error(f"member rename {cls}: {e}")

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset("/Game/MY_Content/Doors/BP_Door")

# проверка: какие переменные-компоненты реально видны
for h in sub.k2_gather_subobject_data_for_blueprint(context=bp):
    d = lib.get_data(h)
    if lib.is_component(d):
        unreal.log(f"after: '{lib.get_variable_name(d)}'")
