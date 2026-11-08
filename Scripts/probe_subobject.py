import unreal

for cname in ("SubobjectDataSubsystem", "SubobjectDataBlueprintFunctionLibrary",
              "SubobjectDataHandleFunctionLibrary", "SubobjectDataHandle"):
    try:
        c = getattr(unreal, cname)
        unreal.log(f"{cname}: {[x for x in dir(c) if not x.startswith('_')]}")
    except AttributeError:
        unreal.log(f"{cname}: MISSING")
