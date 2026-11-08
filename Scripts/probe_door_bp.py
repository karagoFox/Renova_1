import unreal

bp = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Doors/BP_Door")
cls = unreal.load_class(None, "/Game/MY_Content/Doors/BP_Door.BP_Door_C")
cdo = cls.get_default_object()
unreal.log(f"CDO: {cdo}")
try:
    root = cdo.get_editor_property("root_component")
    unreal.log(f"root: {root}")
except Exception as e:
    unreal.log_error(f"root: {e}")

comps = cdo.get_components_by_class(unreal.SceneComponent)
for c in comps:
    try:
        sc = c.get_editor_property("relative_scale3d")
        loc = c.get_editor_property("relative_location")
        unreal.log(f"comp {c.get_name()} class={c.get_class().get_name()} scale=({sc.x},{sc.y},{sc.z}) loc=({loc.x},{loc.y},{loc.z})")
    except Exception as e:
        unreal.log(f"comp {c.get_name()}: {e}")

sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sub.k2_gather_subobject_data_for_blueprint(context=bp)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in handles:
    d = lib.get_data(h)
    unreal.log(f"handle: {lib.get_display_name(d)} root={lib.is_default_scene_root(d)} component={lib.is_component(d)}")
