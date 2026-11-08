# Диагностика правок заражения: карта сдвигов и текущее состояние
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPT_DIR = r"E:\Games-with-AI\Renova\Scripts"
cur = json.load(open(SCRIPT_DIR + r"\level_dump_growth_r1.json", encoding="utf-8"))
diff = json.load(open(SCRIPT_DIR + r"\growth_edits_diff.json", encoding="utf-8"))

STAGE_STYLE = {
    "01_Slime": dict(color="#3a7d44", alpha=0.6, label="Слизь"),
    "02_Patina": dict(color="#8f1d22", alpha=0.85, label="Налёт / колонны"),
    "03_Clutch": dict(color="#c9a227", alpha=0.9, label="Кладка"),
}

# --- Карта 1: текущее состояние, весь этаж ---
fig, ax = plt.subplots(figsize=(14, 13))
ax.set_facecolor("#1c1c1c")
for a in cur:
    if a["folder"] == "Structures":
        x, y = a["loc"][0], a["loc"][1]
        sx, sy = a["scale"][0] * 50, a["scale"][1] * 50
        ax.add_patch(plt.Rectangle((x - sx / 2, y - sy / 2), sx, sy,
                                   color="#3d3d3d", ec="#555555", lw=0.3, zorder=1))
legend_done = set()
for a in cur:
    if not a["folder"].startswith("Growth"):
        continue
    stage = a["folder"].split("/")[-1]
    style = STAGE_STYLE[stage]
    r = max(a["scale"][0], a["scale"][1]) * 25
    label = style["label"] if stage not in legend_done else None
    legend_done.add(stage)
    ax.add_patch(plt.Circle((a["loc"][0], a["loc"][1]), r, color=style["color"],
                            alpha=style["alpha"], ec="none", zorder=4, label=label))
ps = next(a for a in cur if a["label"] == "PlayerStart")
ax.add_patch(plt.Circle((ps["loc"][0], ps["loc"][1]), 70, fill=False, ec="#ffffff", lw=2, zorder=5))
ax.text(ps["loc"][0], ps["loc"][1] + 100, "PlayerStart", color="white", fontsize=9, ha="center")
ax.set_xlim(-900, 5700)
ax.set_ylim(-900, 6400)
ax.set_aspect("equal")
ax.set_title("Текущее состояние заражения после ручных правок")
ax.legend(loc="upper left", facecolor="#2a2a2a", labelcolor="white")
ax.grid(color="#333333", lw=0.3)
fig.savefig(SCRIPT_DIR + r"\growth_current_state.png", dpi=130, facecolor="#1c1c1c", bbox_inches="tight")
plt.close(fig)
print("saved growth_current_state.png")

# --- Карта 2: что куда двинуто (R6 и окрестности) ---
fig, ax = plt.subplots(figsize=(12, 11))
ax.set_facecolor("#1c1c1c")
for a in cur:
    if a["folder"] == "Structures":
        x, y = a["loc"][0], a["loc"][1]
        sx, sy = a["scale"][0] * 50, a["scale"][1] * 50
        ax.add_patch(plt.Rectangle((x - sx / 2, y - sy / 2), sx, sy,
                                   color="#3d3d3d", ec="#555555", lw=0.3, zorder=1))
for m in diff["moved"]:
    fx, fy = m["from"][0], m["from"][1]
    tx, ty = m["to"][0], m["to"][1]
    ax.annotate("", xy=(tx, ty), xytext=(fx, fy),
                arrowprops=dict(arrowstyle="->", color="#c9a227", lw=0.8, alpha=0.6))
    ax.plot(fx, fy, "x", color="#888888", ms=3)
for a in diff["removed"]:
    ax.plot(a["loc"][0], a["loc"][1], "x", color="#ff4444", ms=5, mew=1.5)
for a in diff["added"]:
    ax.plot(a["loc"][0], a["loc"][1], "+", color="#44ff88", ms=8, mew=2)
ax.add_patch(plt.Circle((1860, 1625), 1100, fill=False, ec="#2266cc", ls="--", lw=1.2, zorder=3))
ax.text(1860, 1625, "отстойник", color="#66aaff", fontsize=10, ha="center")
ax.set_xlim(-1100, 3200)
ax.set_ylim(-700, 3100)
ax.set_aspect("equal")
ax.set_title("Правки R6: × удалено, + добавлено, стрелки — перемещения")
ax.grid(color="#333333", lw=0.3)
fig.savefig(SCRIPT_DIR + r"\growth_r6_edits_map.png", dpi=130, facecolor="#1c1c1c", bbox_inches="tight")
plt.close(fig)
print("saved growth_r6_edits_map.png")
