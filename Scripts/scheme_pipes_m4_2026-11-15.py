# -*- coding: utf-8 -*-
"""Схема сверху: трубы −4 (АМ_*) против стен/дверей по свежему дампу."""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).parent
D = json.loads((ROOT / "level_dump_full_2026-11-15.json").read_text(encoding="utf-8"))
A = D["actors"]

pipes = [a for a in A if a["folder"].startswith("ArtPipes") and "_Труба_" in a["label"]]
cables = [a for a in A if a["folder"].startswith("ArtPipes") and "_Кабель_" in a["label"]]
fittings = [a for a in A if a["folder"].startswith("ArtPipes") and ("Фитинг" in a["label"] or "Узел" in a["label"] or "Отвод" in a["label"])]
walls = [a for a in A if a["label"].startswith("LevelBorder")]
doors = [a for a in A if a["label"].startswith("Дверь") and a["class"].endswith("_C")]
shaft = [a for a in A if a["label"] == "К02_Шахта"]

fig, ax = plt.subplots(figsize=(16, 14))

for w in walls:
    x, y, z = w["loc"]
    sx, sy = w["scale"][0] * 100, w["scale"][1] * 100
    ax.add_patch(Rectangle((x - sx / 2, y - sy / 2), sx, sy, color="0.75", zorder=1))
for d in doors:
    x, y, z = d["loc"]
    sx, sy = max(d["scale"][0] * 100, 60), max(d["scale"][1] * 100, 60)
    ax.add_patch(Rectangle((x - sx / 2, y - sy / 2), sx, sy, color="red", alpha=0.5, zorder=2))
    ax.text(x, y, d["label"].replace("Дверь_", ""), fontsize=6, color="red", ha="center")
for s in shaft:
    x, y = s["loc"][0], s["loc"][1]
    ax.add_patch(Rectangle((x - 150, y - 150), 300, 300, fill=False, edgecolor="magenta", lw=1.5, zorder=3))
    ax.text(x, y, "ШАХТА", fontsize=7, color="magenta", ha="center")

# трубы: центр = pivot - R·(703.65*s_len,0,0); пока приблизим: отрезок от pivot по
# направлению оси длины (для X-труб (0,0,0) центр смещён по -X)
import math
for a in pipes:
    x, y, z = a["loc"]
    sl = a["scale"][0]
    yaw = math.radians(a["rot"][1])
    pitch = math.radians(a["rot"][0])
    dx, dy = -math.cos(yaw) * math.cos(pitch), -math.sin(yaw) * math.cos(pitch)
    cx, cy = x + 703.65 * sl * dx, y + 703.65 * sl * dy
    L = sl * 1407.3
    d = a["scale"][1] * 49.6
    ux, uy = -dx, -dy  # ось от pivot к центру
    ax.plot([cx - ux * L / 2, cx + ux * L / 2], [cy - uy * L / 2, cy + uy * L / 2],
            color="tab:blue", lw=max(d / 12, 1.5), zorder=4)
for a in cables:
    x, y, z = a["loc"]
    sl = a["scale"][0]
    yaw = math.radians(a["rot"][1])
    dx, dy = -math.cos(yaw), -math.sin(yaw)
    cx, cy = x + 698.3 * sl * dx, y + 698.3 * sl * dy
    L = sl * 1396.7
    ax.plot([cx - dx * L / 2, cx + dx * L / 2], [cy - dy * L / 2, cy + dy * L / 2],
            color="orange", lw=1, zorder=4)
for f in fittings:
    x, y = f["loc"][0], f["loc"][1]
    ax.plot(x, y, "s", color="tab:green", ms=4, zorder=5)

ax.set_aspect("equal")
ax.set_xlim(-900, 6600)
ax.set_ylim(-1000, 6400)
ax.grid(alpha=0.3)
ax.set_title("Трубы −4 (АМ_*) vs стены/двери/шахта — дамп 15.11")
out = ROOT / "scheme_pipes_m4_2026-11-15.png"
fig.savefig(out, dpi=110, bbox_inches="tight")
print(out)
