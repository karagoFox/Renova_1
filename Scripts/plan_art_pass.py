# -*- coding: utf-8 -*-
"""План замены примитивов -4 этажа на CC0-модели (Poly Haven).
Генерирует placement JSON: какую модель поставить вместо какого примитива,
с каким масштабом (по bounding box модели), поворотом и именем.
"""
import json, re, collections

t = json.load(open('Scripts/art_pass_targets.json', encoding='utf-8'))

# Желаемые габариты (метры) по типу примитива: (X ширина, Y глубина, Z высота)
# Примитивы — кубы/цилиндры масштабом в метрах.
DESIRED = {
    'Насос':    {'box': None},  # насосы: подгонка по макс XY и высоте Z
    'Бочки':    {'cyl_d': 0.7, 'h': 1.0},
    'Ящики':    {'box': (0.9, 0.7, 0.7)},
    'Штабель':  {'box': (0.9, 0.7, 0.7)},
}

# Распределение моделей по типам (циклически)
MODEL_CYCLE = {
    'Бочки':   ['SM_Barrel_01', 'SM_barrel_03', 'SM_Barrel_02', 'SM_can_rusted'],
    'Ящики':   ['SM_wooden_crate_01', 'SM_wooden_crate_02', 'SM_wooden_military_crate', 'SM_old_military_crate'],
    'Штабель': ['SM_wooden_military_crate', 'SM_old_military_crate', 'SM_wooden_crate_02'],
    'Насос':   ['SM_old_military_compressor', 'SM_portable_generator', 'SM_drill_press_01'],
    # R13 — щитовая: полки и ящик
    'R13_special': ['SM_steel_frame_shelves_01', 'SM_worn_metal_rack', 'SM_ammo_box'],
}

def base_label(lab):
    return re.sub(r'_\d+$', '', lab)

plan = []
counters = collections.Counter()

# R13 special: 6 ящиков К13 → полки/стеллажи
r13_boxes = [o for o in t if o['label'].startswith('К13_Ящики')]

for o in t:
    lab = o['label']
    base = base_label(lab)
    kind = None
    for k in ('Насос', 'Бочки', 'Ящики', 'Штабель'):
        if k in base:
            kind = k
            break
    if not kind:
        continue
    if kind == 'Насос' and 'фланец' in base:
        continue  # фланцы остаются примитивами

    room = re.match(r'System/Room_(\d+)', o['folder']).group(1)

    if kind == 'Ящики' and room == '13':
        model = MODEL_CYCLE['R13_special'][counters['R13'] % 3]
        counters['R13'] += 1
        desired = (1.6, 0.6, 1.8) if 'shelves' in model or 'rack' in model else (0.5, 0.35, 0.35)
    else:
        model = MODEL_CYCLE[kind][counters[kind] % len(MODEL_CYCLE[kind])]
        counters[kind] += 1
        if kind == 'Бочки':
            desired = (0.7, 0.7, 1.0)
        elif kind in ('Ящики', 'Штабель'):
            desired = (0.9, 0.7, 0.7)
        else:  # Насос
            desired = tuple(o['scale'])  # под цилиндр примитива

    plan.append({
        'room': room,
        'old_label': lab,
        'old_folder': o['folder'],
        'model': model,
        'loc': o['loc'],
        'rot': o['rot'],          # [pitch, yaw, roll] примитива
        'desired': desired,       # целевые метры (x,y,z)
        'prim_scale': o['scale'],
    })

json.dump(plan, open('Scripts/art_pass_plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
cc = collections.Counter(p['model'] for p in plan)
print('PLACEMENTS:', len(plan))
for m, n in sorted(cc.items()):
    print(f'{n:3d}  {m}')
