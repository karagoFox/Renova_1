import unreal

MAT_DIR = "/Game/MY_Content/Materials"
MATERIALS = {
    "M_Growth_Red": ((0.16, 0.012, 0.018, 1.0), 0.62),
    "M_Growth_Yellow": ((0.48, 0.34, 0.025, 1.0), 0.48),
    "M_Growth_Pale": ((0.30, 0.24, 0.09, 1.0), 0.55),
}

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
for name, (color, roughness) in MATERIALS.items():
    path = f"{MAT_DIR}/{name}"
    material = unreal.EditorAssetLibrary.load_asset(path)
    if material is None:
        material = asset_tools.create_asset(name, MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
        unreal.log(f"Created material: {path}")

    color_expression = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant3Vector, -400, 0)
    color_expression.set_editor_property("constant", unreal.LinearColor(*color))
    unreal.MaterialEditingLibrary.connect_material_property(
        color_expression, "", unreal.MaterialProperty.MP_BASE_COLOR)

    roughness_expression = unreal.MaterialEditingLibrary.create_material_expression(
        material, unreal.MaterialExpressionConstant, -400, 120)
    roughness_expression.set_editor_property("r", roughness)
    unreal.MaterialEditingLibrary.connect_material_property(
        roughness_expression, "", unreal.MaterialProperty.MP_ROUGHNESS)

    unreal.MaterialEditingLibrary.recompile_material(material)
    unreal.EditorAssetLibrary.save_loaded_asset(material)
    unreal.log(f"Growth material ready: {path} color={color} roughness={roughness}")
