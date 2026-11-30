# -*- coding: utf-8 -*-
"""Какие материалы сейчас на полах и потолках -4 (и где их текстуры)."""
import unreal

lvl = unreal.EditorLevelLibrary.get_editor_world()
acts = unreal.EditorLevelLibrary.get_all_level_actors()
seen = {}
for a in acts:
    lab = a.get_actor_label()
    if not (lab.startswith(('Пол', 'Потолок', 'К04_Пол', 'К04_Потолок')) or
            'Пол' in lab or 'Потолок' in lab):
        continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            key = m.get_path_name() if m else 'NONE'
            seen.setdefault(key, set()).add(lab)

for k in sorted(seen):
    labs = sorted(seen[k])
    print(len(labs), k)
    print('   ', labs[:5])

# Текстуры базового материала: смотрим параметры первого попавшегося MI
print('--- texture params of floor/ceiling materials ---')
for path in sorted(seen):
    m = unreal.EditorAssetLibrary.load_asset(path.split('.')[0])
    if isinstance(m, unreal.MaterialInstanceConstant):
        parent = unreal.MaterialInstanceConstant.cast(m).get_editor_property('parent')
        texs = unreal.MaterialInstanceConstant.cast(m).get_editor_property('texture_parameter_values')
        print(path)
        print('   parent:', parent.get_path_name() if parent else None)
        for t in texs:
            tv = t.get_editor_property('parameter_value')
            print('   tex:', t.get_editor_property('parameter_info').name,
                  tv.get_path_name() if tv else None)
