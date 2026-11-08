import unreal

bp = unreal.EditorAssetLibrary.load_asset("/Game/MY_Content/Doors/BP_Door")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary

for h in sub.k2_gather_subobject_data_for_blueprint(context=bp):
    d = lib.get_data(h)
    if not lib.is_component(d) or lib.is_default_scene_root(d):
        continue
    obj = lib.get_object_for_blueprint(d, bp)
    if obj and obj.get_class().get_name() == "BoxComponent":
        try:
            obj.set_collision_profile_name("OverlapOnlyPawn")
            unreal.log("Box collision profile -> OverlapOnlyPawn")
        except Exception as e:
            unreal.log_error(f"profile failed: {e}; trying manual responses")
            obj.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            obj.set_collision_response_to_all_channels(unreal.CollisionResponse.IGNORE)
            obj.set_collision_response_to_channel(unreal.CollisionChannel.PAWN, unreal.CollisionResponse.OVERLAP)
            unreal.log("Box collision set manually: only Pawn overlaps")
        break

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset("/Game/MY_Content/Doors/BP_Door")
unreal.log("Collision fix saved.")
