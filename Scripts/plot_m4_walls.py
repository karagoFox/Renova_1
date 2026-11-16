# -*- coding: utf-8 -*-
"""Схема сверху -4 (дамп 13.11, z-фильтр): LevelBorder, Потолок, двери, вода."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\level_dump_2026-11-13.json", encoding="utf-8"))

fig, ax = plt.subplots(figsize=(13, 13))

def rects(pred, color, zorder=3, alpha=0.85):
    n = 0
    for a in d:
        if not pred(a):
            continue
        x, y, z = a["loc"]
        sx, sy, sz = a["scale"]
        rot = a["rot"][1]  # yaw
        # для кубов yaw кратен 90: меняем местами w/h
        w, h = sx * 100, sy * 100
        if abs(abs(rot) - 90) < 1 or abs(abs(rot) - 270) < 1:
            w, h = h, w
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, color=color,
                               alpha=alpha, lw=0, zorder=zorder))
        n += 1
    return n

# порядок: потолок под всем, потом стены, вода, двери
n0 = rects(lambda a: a["label"].startswith("Потолок") and 400 <= a["loc"][2] <= 500,
           "#e8e8e8", zorder=1, alpha=0.9)
n1 = rects(lambda a: a["label"].startswith("LevelBorder"), "#333333", zorder=4)
n2 = rects(lambda a: a["label"].startswith("Дверь") and -150 <= a["loc"][2] <= 550,
           "#9467bd", zorder=6)
n3 = rects(lambda a: a["label"].startswith(("К02_Шахта",)) and -150 <= a["loc"][2] <= 550,
           "#d62728", zorder=7)
xs = [a["loc"][0] for a in d if a["label"].startswith("LevelBorder")]
ys = [a["loc"][1] for a in d if a["label"].startswith("LevelBorder")]
ax.set_xlim(min(xs) - 500, max(xs) + 500)
ax.set_ylim(min(ys) - 500, max(ys) + 500)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title(f"Этаж -4: потолок {n0}, стены LevelBorder {n1}, двери {n2}, шахта {n3}")
ax.set_xlabel("x, см")
ax.set_ylabel("y, см")
fig.savefig(r"E:\Games-with-AI\Renova 5.8\Scripts\scheme_m4_walls.png", dpi=110, bbox_inches="tight")
print("saved", n0, n1, n2, n3)
