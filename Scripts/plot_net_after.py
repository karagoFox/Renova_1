# -*- coding: utf-8 -*-
"""Схема сверху потолочной сети АМ_Сеть после перекладки (16.11 вечер)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\m4_net_after.json", encoding="utf-8"))
walls = json.load(open(r"E:\Games-with-AI\Renova 5.8\Scripts\dump_2026-11-16.json", encoding="utf-8"))
walls = walls if isinstance(walls, list) else list(walls.values())

fig, ax = plt.subplots(figsize=(11, 11), dpi=130)

# стены −4
for a in walls:
    lb = a.get("label", "")
    try:
        l = a["xf"]["location"]; s = a["xf"]["scale"]
    except Exception:
        continue
    if "LevelBorder" not in lb or l["z"] > 400:
        continue
    sx, sy = s.get("x", 0) * 100, s.get("y", 0) * 100
    if sx < 30 or sy < 30:
        continue
    ax.add_patch(Rectangle((l["x"] - sx / 2, l["y"] - sy / 2), sx, sy,
                           facecolor="0.75", edgecolor="0.4", lw=0.4, zorder=1))

def color_for(lb):
    if "M1_Запад" in lb or "Спуск_R6" in lb: return "#d62728"
    if "M2_R8" in lb or "Спуск_R8" in lb: return "#1f77b4"
    if lb.startswith("АМ_Сеть_M4") : return "#9467bd"
    if "П_" in lb: return "#ff9896"
    return "#2ca02c"

for a in d:
    lb, l = a["label"], a["loc"]
    c = color_for(lb)
    ax.plot(l["x"], l["y"], "s", ms=5, color=c, zorder=3)
    ax.annotate(lb.replace("АМ_Сеть_", ""), (l["x"], l["y"]),
                fontsize=5.5, rotation=90, color=c, zorder=4,
                xytext=(3, 3), textcoords="offset points")

ax.set_xlabel("x, см"); ax.set_ylabel("y, см")
ax.set_title("Сеть АМ_Сеть после перекладки 16.11: красн=M1_Запад+спуск R6, син=M2_R8+спуск R8, зел=ядро (её/нетронутое), роз=Ø25 П_, фиол=M4")
ax.grid(alpha=0.3)
ax.set_aspect("equal")
ax.set_xlim(-800, 5200); ax.set_ylim(-600, 6200)
fig.savefig(r"E:\Games-with-AI\Renova 5.8\Scripts\scheme_net_after_2026-11-16.png", bbox_inches="tight")
print("saved")
