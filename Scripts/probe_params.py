import unreal

try:
    p = unreal.AddNewSubobjectParams()
    unreal.log("AddNewSubobjectParams fields: " + str([x for x in dir(p) if not x.startswith("_")]))
except Exception as e:
    unreal.log_error(f"params: {e}")

s = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for m in ("add_new_subobject", "create_new_bp_component", "k2_gather_subobject_data_for_blueprint"):
    try:
        unreal.log(f"{m} doc: {getattr(s, m).__doc__}")
    except Exception as e:
        unreal.log(f"{m}: {e}")
