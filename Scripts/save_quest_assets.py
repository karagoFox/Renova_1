import unreal
sub = unreal.EditorAssetSubsystem()
for path in ["/Game/MY_Content/Quest/BP_QuestPart", "/Game/MY_Content/Quest/BP_Lift"]:
    ok = sub.save_asset(path, only_if_is_dirty=False)
    print("SAVED" if ok else "FAILED", path)
