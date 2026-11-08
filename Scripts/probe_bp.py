import unreal

path = "/Game/MY_Content/Probe_BP"
if unreal.EditorAssetLibrary.does_asset_exist(path):
    unreal.EditorAssetLibrary.delete_asset(path)

factory = unreal.BlueprintFactory()
bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("Probe_BP", "/Game/MY_Content", unreal.Blueprint, factory)

g = unreal.BlueprintEditorLibrary.find_event_graph(bp)
unreal.log(f"event graph: {g}")
if g:
    unreal.log("Graph methods: " + str([x for x in dir(g) if not x.startswith("_")]))

# создание нод через классы
for cname in ("K2Node_Event", "K2Node_Timeline", "K2Node_CallFunction", "K2Node_InputKey", "K2Node_CustomEvent"):
    try:
        c = unreal.load_class(None, f"/Script/BlueprintGraph.{cname}")
        unreal.log(f"{cname}: {c}")
    except Exception as e:
        unreal.log(f"{cname}: {e}")

unreal.EditorAssetLibrary.delete_asset(path)
