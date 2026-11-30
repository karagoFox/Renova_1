import unreal

def dump_mi(path):
    mi = unreal.EditorAssetLibrary.load_asset(path)
    if mi is None:
        unreal.log_warning(f"NOT FOUND: {path}")
        return
    parent = mi.get_editor_property("parent")
    unreal.log(f"=== {path}")
    unreal.log(f"  parent: {parent.get_path_name() if parent else None}")
    for p in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mi) if hasattr(unreal.MaterialEditingLibrary, 'get_scalar_parameter_names') else []:
        unreal.log(f"  scalar {p}")
    # instance overrides
    for info in mi.get_editor_property("scalar_parameter_values"):
        unreal.log(f"  scalar override {info.parameter_info.name} = {info.parameter_value}")
    for info in mi.get_editor_property("vector_parameter_values") if hasattr(mi, 'get_editor_property') else []:
        pass
    try:
        for info in mi.get_editor_property("texture_parameter_values"):
            tex = info.parameter_value
            unreal.log(f"  texture override {info.parameter_info.name} = {tex.get_path_name() if tex else None}")
    except Exception as e:
        unreal.log(f"  tex err {e}")

dump_mi("/Game/Growth/Materials/MI_Egg_ZombieSkin_Pulse")
dump_mi("/Game/Growth/Materials/MI_Growth_Biomass_Pulse")
