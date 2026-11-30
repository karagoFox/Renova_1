# -*- coding: utf-8 -*-
"""Новые варианты жил для разнообразия (в дополнение к vein_S/M/B):
vein_D - длинная извилистая 3.4 м; vein_E - короткая толстая 0.9 м с узлами;
vein_F - 2.8 м с тремя ветвями; vein_G - 1.6 м S-образная; vein_H - 4 м тонкая длинная.
Использует генератор из gen_vein_mesh.py. См, OBJ, пивот в основании."""
import os, importlib.util, sys

# грузим функции vein/write_obj из исходного генератора без выполнения specs
src = open("Scripts/gen_vein_mesh.py", encoding="utf-8").read()
src = src.split("os.makedirs")[0]
ns = {}
exec(compile(src, "gen_vein_mesh_lib", "exec"), ns)
vein, write_obj = ns["vein"], ns["write_obj"]

os.makedirs("Downloads_Fab/growth_meshes", exist_ok=True)
specs = [
    ("vein_D", dict(length=340, r0=12, r_end=2.0, curve=46, zlift=4, seed=51)),
    ("vein_E", dict(length=90, r0=18, r_end=4.0, curve=8, zlift=6, seed=63)),
    ("vein_F", dict(length=280, r0=13, r_end=2.2, curve=26, zlift=4, seed=74,
                    branch_at=[0.3, 0.55, 0.8], branch_len=[90, 75, 60])),
    ("vein_G", dict(length=160, r0=10, r_end=2.0, curve=40, zlift=3, seed=86)),
    ("vein_H", dict(length=400, r0=8, r_end=1.2, curve=30, zlift=3, seed=97,
                    branch_at=[0.6], branch_len=[110])),
]
for name, kw in specs:
    groups = vein(**kw)
    path = f"Downloads_Fab/growth_meshes/{name}.obj"
    write_obj(path, groups)
    print(name, "verts", sum(len(g[1]) for g in groups), "->", path)
