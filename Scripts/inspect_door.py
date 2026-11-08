import unreal

bp = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Doors/BP_Door")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sub.k2_gather_subobject_data_for_blueprint(context=bp)
for h in handles:
    d = lib.get_data(h)
    name = lib.get_display_name(d)
    is_root = lib.is_default_scene_root(d)
    is_comp = lib.is_component(d)
    try:
        obj = lib.get_object_for_blueprint(d, bp)
        cls = obj.get_class().get_name() if obj else "None"
    except Exception as e:
        cls = f"err {e}"
    unreal.log(f"component: '{name}' class={cls} root={is_root} component={is_comp}")
