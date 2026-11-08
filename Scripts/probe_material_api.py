import unreal

candidates = [
    "MaterialEditingLibrary",
    "MaterialEditorLibrary",
    "EditorMaterialLibrary",
    "MaterialFactoryNew",
    "MaterialExpressionConstant3Vector",
    "MaterialExpressionConstant",
]
for name in candidates:
    obj = getattr(unreal, name, None)
    unreal.log(f"{name}: {obj}")
    if obj is not None:
        methods = [x for x in dir(obj) if any(k in x.lower() for k in ("create", "connect", "expression", "constant", "recompile", "base_color"))]
        unreal.log(f"{name} methods: {methods}")
