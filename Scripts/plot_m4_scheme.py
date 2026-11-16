# -*- coding: utf-8 -*-
"""Схема сверху -4 из дампа (с явными lims)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\level_dump_2026-11-13.json", encoding="utf-8"))

fig, ax = plt.subplots(figsize=(13, 13))
groups = [
    ("LevelBorder", "#555555"),
    ("Потолок", "#bbbbbb"),
    ("П_Стена", "#1f77b4"),
    ("П_Вода", "#17becf"),
    ("П_Бассейн", "#17becf"),
    ("П_Дверь", "#9467bd"),
    ("П_Шахта", "#d62728"),
]
xmin = ymin = 1e9
xmax = ymax = -1e9
for pref, col in groups:
    for a in d:
        if not a["label"].startswith(pref):
            continue
        x, y, z = a["loc"]
        sx, sy, sz = a["scale"]
        w, h = sx * 100, sy * 100
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, color=col, alpha=0.7, lw=0))
        xmin, xmax = min(xmin, x - w / 2), max(xmax, x + w / 2)
        ymin, ymax = min(ymin, y - h / 2), max(ymax, y + h / 2)

ax.set_xlim(xmin - 200, xmax + 200)
ax.set_ylim(ymin - 200, ymax + 200)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title("Этаж -4 (дамп 13.11): LevelBorder (т.серый), Потолок (св.серый), П_Стена (син.), вода (бирюз.), двери (фиол.), шахта (красн.)")
ax.set_xlabel("x, см")
ax.set_ylabel("y, см")
fig.savefig(r"E:\Games-with-AI\Renova 5.8\Scripts\scheme_m4_2026-11-13.png", dpi=110, bbox_inches="tight")
print("saved", xmin, xmax, ymin, ymax)
