# -*- coding: utf-8 -*-
"""Схема сверху -4 из m4_struct_2026-11-14.json (bounds-формат)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\m4_struct_2026-11-14.json", encoding="utf-8"))

def zc(a):
    return (a["min"]["z"] + a["max"]["z"]) / 2

LAYERS = [
    # (предикат, цвет, zorder, alpha, label)
    (lambda a: a["label"].startswith("Потолок") and zc(a) < 550, "#e8e8e8", 1, 0.9, "потолок -4"),
    (lambda a: a["label"].startswith("LevelBorder"), "#333333", 4, 0.9, "стены LevelBorder"),
    (lambda a: a["label"].startswith("К06_"), "#d95f02", 5, 0.9, "отстойник К06"),
    (lambda a: a["label"].startswith(("П_Вода", "П_Бассейн", "П_Канал")) and zc(a) < 550, "#17becf", 3, 0.75, "вода"),
    (lambda a: a["label"].startswith("Дверь") and zc(a) < 550, "#9467bd", 6, 0.9, "двери"),
    (lambda a: a["label"].startswith("К02_Шахта"), "#d62728", 7, 0.95, "шахта"),
    (lambda a: a["label"].startswith("К02_") and not a["label"].startswith("К02_Шахта"), "#8c564b", 6, 0.9, "К02 прочее"),
]

fig, ax = plt.subplots(figsize=(14, 14))
counts = {}
xmin = ymin = 1e9
xmax = ymax = -1e9
for pred, col, zo, al, lab in LAYERS:
    n = 0
    for a in d:
        if not pred(a):
            continue
        x0, y0, x1, y1 = a["min"]["x"], a["min"]["y"], a["max"]["x"], a["max"]["y"]
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color=col, alpha=al, lw=0, zorder=zo))
        xmin, xmax = min(xmin, x0), max(xmax, x1)
        ymin, ymax = min(ymin, y0), max(ymax, y1)
        n += 1
    counts[lab] = n

ax.set_xlim(xmin - 300, xmax + 300)
ax.set_ylim(ymin - 300, ymax + 300)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title("Этаж -4 (живой дамп 14.11): " + ", ".join(f"{k} {v}" for k, v in counts.items()))
ax.set_xlabel("x, см")
ax.set_ylabel("y, см")
fig.savefig(r"E:\Games-with-AI\Renova 5.8\Scripts\scheme_m4_struct.png", dpi=110, bbox_inches="tight")
print("saved", counts)
