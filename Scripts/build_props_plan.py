# -*- coding: utf-8 -*-
# План расстановки разнообразных пропсов UndergroundTunnel по комнатам -4.
# Каждая спека: (model_key, count, mode) mode: floor | hang | wire | lean
import json, math

B = json.load(open('Scripts/ut_bounds.json', encoding='utf-8'))
PATHS = {k: v['path'] for k, v in B.items() if 'path' in v}

# z-offset спавна (чтобы нижняя грань встала на пол), глубина от стены
PROPS = {
 'SM_Bucket01a':        dict(zoff=0,    depth=17),
 'SM_GasCan01a':        dict(zoff=0.1,  depth=14),
 'SM_Paintcan01a':      dict(zoff=0,    depth=12),
 'SM_OilBottle01a':     dict(zoff=0,    depth=8),
 'Sm_Toolbox01a':       dict(zoff=0,    depth=25),
 'SM_Oildrum01a':       dict(zoff=0.1,  depth=31),
 'SM_Oildrum01b':       dict(zoff=0.1,  depth=34),
 'SM_WoodCrate01a':     dict(zoff=0,    depth=53),
 'SM_WoodCrate02a':     dict(zoff=0,    depth=53),
 'SM_WoodPallet01a':    dict(zoff=8.3,  depth=79),
 'SM_WoodPallet01c':    dict(zoff=8.3,  depth=79),
 'SM_MetalShelf01b':    dict(zoff=0,    depth=34),
 'SM_MetalShelf02a':    dict(zoff=0,    depth=34),
 'SM_MetalShelf02b':    dict(zoff=0,    depth=34),
 'SM_DebrisPile01a':    dict(zoff=0,    depth=100),
 'SM_DebrisPile02a':    dict(zoff=0,    depth=100),
 'SM_DebrisPile03a':    dict(zoff=1.6,  depth=100),
 'SM_Tire01a':          dict(zoff=10.1, depth=31),
 'Sm_PropaneTank01a':   dict(zoff=0,    depth=20),
 'Sm_Cinderblock01a':   dict(zoff=10.1, depth=21),
 'SM_WoodBoard01a':     dict(zoff=0.5,  depth=65),
 'SM_Dolly01a':         dict(zoff=0,    depth=24),
 'SM_Ladder01a':        dict(zoff=262.5,depth=10),   # висит вниз от pivot
 'SM_Ladder01b':        dict(zoff=119.2,depth=10),
 'SM_ElectricalBox04a': dict(zoff=120, depth=18),    # шкаф на стену
 'SM_ElectricalBox05a': dict(zoff=140, depth=10),
 'SM_ElectricalBox05c': dict(zoff=160, depth=10),
 'SM_ElectricalBox05e': dict(zoff=180, depth=11),
 'SM_Sign01a':          dict(zoff=170, depth=2),
 'SM_Sign05a':          dict(zoff=180, depth=2),
 'SM_Sign10a':          dict(zoff=165, depth=2),
 'SM_Sign15a':          dict(zoff=180, depth=2),
}
WIRES = ['SM_ElectricalWire01a_Straight_50', 'SM_ElectricalWire01a_Straight_100', 'SM_ElectricalWire01a_Straight_200']

# комнаты: bbox оборудования расширяем для поиска стен
ROOMS = {
 '10': (2000, 3000, 3300, 3700, [
    ('SM_Bucket01a', 2, 'floor'), ('SM_GasCan01a', 1, 'floor'),
    ('SM_OilBottle01a', 2, 'floor'), ('SM_Paintcan01a', 1, 'floor'),
    ('Sm_Toolbox01a', 1, 'floor'), ('SM_Sign05a', 1, 'hang')]),
 '13': (-300, 2350, 350, 2900, [
    ('SM_ElectricalBox05a', 2, 'hang'), ('SM_ElectricalBox05c', 1, 'hang'),
    ('SM_ElectricalBox05e', 1, 'hang'), ('WIRE', 3, 'wire'),
    ('SM_MetalShelf02b', 1, 'floor'), ('SM_WoodPallet01a', 1, 'floor'),
    ('SM_WoodCrate01a', 2, 'floor')]),
 '14': (-1000, 1500, 300, 2150, [
    ('SM_MetalShelf01b', 1, 'floor'), ('SM_MetalShelf02a', 1, 'floor'),
    ('SM_WoodPallet01a', 1, 'floor'), ('SM_WoodPallet01c', 1, 'floor'),
    ('SM_WoodCrate01a', 1, 'floor'), ('SM_WoodCrate02a', 1, 'floor'),
    ('SM_Oildrum01a', 2, 'floor'), ('SM_Oildrum01b', 1, 'floor'),
    ('SM_Dolly01a', 1, 'floor'), ('SM_Tire01a', 2, 'floor'),
    ('Sm_PropaneTank01a', 1, 'floor'), ('Sm_Cinderblock01a', 3, 'floor'),
    ('SM_WoodBoard01a', 2, 'floor')]),
 '04': (3300, 500, 5050, 2100, [
    ('SM_Bucket01a', 1, 'floor'), ('SM_Paintcan01a', 1, 'floor'),
    ('SM_OilBottle01a', 1, 'floor'), ('SM_Sign10a', 1, 'hang'),
    ('SM_WoodPallet01c', 1, 'floor')]),
 '09': (2200, 4400, 4000, 5900, [
    ('SM_DebrisPile01a', 1, 'floor'), ('SM_DebrisPile02a', 1, 'floor'),
    ('SM_DebrisPile03a', 1, 'floor'), ('Sm_Cinderblock01a', 2, 'floor'),
    ('SM_WoodBoard01a', 2, 'floor'), ('SM_Tire01a', 1, 'floor')]),
 '08': (1950, 4100, 4900, 5900, [
    ('SM_Ladder01a', 1, 'hang'), ('SM_Bucket01a', 1, 'floor'),
    ('SM_GasCan01a', 1, 'floor'), ('SM_Sign15a', 1, 'hang')]),
 '07': (3900, 3000, 4500, 4000, [
    ('SM_Ladder01b', 1, 'hang'), ('SM_Bucket01a', 1, 'floor'), ('SM_Sign01a', 1, 'hang')]),
 '03': (2300, -350, 4000, 750, [
    ('SM_ElectricalBox04a', 1, 'hang'), ('SM_Ladder01b', 1, 'hang'),
    ('SM_Sign01a', 1, 'hang'), ('SM_Paintcan01a', 1, 'floor'),
    ('WIRE', 2, 'wire')]),
 '02': (1000, -350, 2050, 550, [
    ('SM_WoodPallet01a', 1, 'floor'), ('SM_WoodCrate02a', 1, 'floor'),
    ('SM_Bucket01a', 1, 'floor')]),
 '06': (1150, 100, 3650, 3550, [
    ('SM_Bucket01a', 1, 'floor'), ('SM_Sign05a', 1, 'hang')]),
 '01': (-400, 250, 250, 750, [
    ('SM_Sign01a', 1, 'hang')]),
}
json.dump({'paths': PATHS, 'props': PROPS, 'wires': WIRES, 'rooms': ROOMS},
          open('Scripts/props_plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('plan ok', sum(s[1] for r in ROOMS.values() for s in r[4]))
