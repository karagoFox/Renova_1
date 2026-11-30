# -*- coding: utf-8 -*-
"""Дополнительная плотность: R11, R12 (−4), коридор к R7 (−4), R16 (−3)."""
import sys
sys.path.insert(0, "Scripts")
from scatter_growth_generic import scatter_room

# R12 — бассейн техводы, заметно плотнее
scatter_room('R12', -700, 1190, 2990, 4990, -45, 505,
             density=1.7, seed=1212, clutch=True, clutch_count=8,
             zwin=(-30, 100), clutch_xy=(300, 3100))

# R11 — плотнее, но всё ещё только сухие берега
scatter_room('R11', -280, 1880, 4470, 5670, -145, 505,
             density=1.1, seed=1111, clutch=True, clutch_count=7,
             zwin=(-60, 80), clutch_xy=(800, 4700))

# Коридор к R7 (−4): узкий, кластеры вдоль обеих длинных стен
scatter_room('C07', 4600, 5120, 2450, 3050, 105, 505,
             density=1.4, seed=707, clutch=False,
             zwin=(80, 150),
             folder_name='Growth/Corridor_to_07/02_Patina',
             name_prefix='КК07_Налёт_авто_')

# R16 на этаже −3: большая комната, пол z~607
scatter_room('R16', 4500, 6700, 4400, 6050, 607, 1000,
             density=1.4, seed=1616, clutch=False,
             zwin=(550, 700),
             folder_name='Growth_M3/Room_16/02_Patina',
             name_prefix='К16_Налёт_авто_')

print('ALL DONE', flush=True)
