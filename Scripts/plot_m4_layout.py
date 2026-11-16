# -*- coding: utf-8 -*-
"""Рабочая схема планировки -4: стены LevelBorder + зоны комнат по К-группам
(дамп 13.11, z-фильтр) + вода/шахта/двери. Подписи R1..R14."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\level_dump_2026-11-13.json", encoding="utf-8"))

fig, ax = plt.subplots(figsize=(14, 14))

def draw(pred, color, zo=3, alpha=0.8):
    n = 0
    for a in d:
        if not pred(a):
            continue
        x, y, z = a["loc"]
        sx, sy, sz = a["scale"]
        w, h = sx * 100, sy * 100
        yaw = a["rot"][1]
        if abs(abs(yaw) - 90) < 1 or abs(abs(yaw) - 270) < 1:
            w, h = h, w
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, color=color, alpha=alpha, lw=0, zorder=zo))
        n += 1
    return n

n_w = draw(lambda a: a["label"].startswith("LevelBorder"), "#333333", zo=4)
n_c = draw(lambda a: a["label"].startswith("Потолок") and 400 <= a["loc"][2] <= 500, "#eeeeee", zo=1, alpha=0.9)
n_d = draw(lambda a: a["label"].startswith("Дверь") and -150 <= a["loc"][2] <= 550, "#9467bd", zo=6)
n_s = draw(lambda a: a["label"].startswith("К02_Шахта"), "#d62728", zo=7)

# центры К-групп (комнаты)
ROOMS = {}
for a in d:
    lab = a["label"]
    for room in ("К01", "К03", "К04", "К05", "К06", "К07", "К08", "К10", "К11", "К12", "К13", "К14"):
        if lab.startswith(room + "_") and -150 <= a["loc"][2] <= 550:
            ROOMS.setdefault(room, []).append((a["loc"][0], a["loc"][1]))

NUM = {"К01": "R1?", "К03": "R3", "К04": "R4", "К05": "R5", "К06": "R6", "К07": "R7",
       "К08": "R8", "К10": "R10", "К11": "R11", "К12": "R12", "К13": "R13", "К14": "R14"}
for room, pts in ROOMS.items():
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.text(sum(xs)/len(xs), sum(ys)/len(ys), NUM.get(room, room), fontsize=13,
            ha="center", va="center", color="#0055aa", weight="bold", zorder=10,
            bbox=dict(fc="white", ec="#0055aa", alpha=0.85, boxstyle="circle,pad=0.25"))
# отстойник-квадрат
ax.add_patch(Rectangle((960, 725), 1800, 1800, fill=False, ec="#d95f02", lw=2, zorder=8))
ax.text(1860, 1625, "R6-бассейн", fontsize=10, ha="center", color="#d95f02", zorder=10)
# шахта
ax.text(1835, 155, "R2/шахта", fontsize=10, ha="center", color="#d62728", zorder=10)

ax.set_xlim(-1600, 5600)
ax.set_ylim(-800, 6600)
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_title(f"Этаж -4, планировка (дамп 13.11): стены {n_w}, потолок {n_c}, двери {n_d}")
ax.set_xlabel("x, см")
ax.set_ylabel("y, см")
fig.savefig(r"E:\Games-with-AI\Renova 5.8\Scripts\scheme_m4_layout.png", dpi=110, bbox_inches="tight")
print("saved", n_w, n_c, n_d, n_s, {k: len(v) for k, v in ROOMS.items()})
