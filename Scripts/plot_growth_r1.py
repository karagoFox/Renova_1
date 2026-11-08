# Схема сверху: R1 + система заражения (по level_dump_growth_r1.json)
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

SCRIPT_DIR = r"E:\Games-with-AI\Renova\Scripts"
data = json.load(open(SCRIPT_DIR + r"\level_dump_growth_r1.json", encoding="utf-8"))

STAGE_STYLE = {
    "01_Slime": dict(color="#3a7d44", alpha=0.55, label="Слизь (M_PondScum)"),
    "02_Patina": dict(color="#8f1d22", alpha=0.75, label="Налёт (M_Growth_Red)"),
    "03_Clutch": dict(color="#c9a227", alpha=0.8, label="Кладка: масса/оболочки/икринки"),
}

fig, ax = plt.subplots(figsize=(11, 12))
ax.set_facecolor("#1c1c1c")

# Стены и пол R1
for a in data:
    if a["folder"] == "Structures" and -700 <= a["loc"][0] <= 750 and 1400 <= a["loc"][1] <= 2500:
        x, y, z = a["loc"]
        sx, sy, sz = (s * 50 for s in a["scale"])  # базовый куб 1м
        ax.add_patch(plt.Rectangle((x - sx / 2, y - sy / 2), sx, sy,
                                   color="#4a4a4a", ec="#666666", lw=0.5, zorder=1))

# Существующее оборудование R1
for a in data:
    if a["folder"] in ("Details/Room_01", "System/Room_01", "Blockout/Room_01"):
        x, y, z = a["loc"]
        ax.add_patch(plt.Rectangle((x - 40, y - 40), 80, 80,
                                   color="#7a7a7a", ec="#999999", lw=0.5, zorder=2))
        ax.text(x, y, a["label"], fontsize=6, color="#cccccc", ha="center", zorder=3)

# Дверь в R13
ax.add_patch(plt.Rectangle((302, 2340 - 20), 220, 40, color="#2266cc", ec="none", zorder=2))
ax.text(412, 2380, "Дверь в R13", fontsize=8, color="#66aaff", ha="center")
ax.add_patch(plt.Rectangle((260, 2230), 300, 110, fill=False, ec="#2266cc", ls="--", lw=1, zorder=2))
ax.text(410, 2245, "зона двери свободна", fontsize=7, color="#66aaff", ha="center")

# Заражение
legend_done = set()
for a in data:
    if not a["folder"].startswith("Growth"):
        continue
    stage = a["folder"].split("/")[-1]
    style = STAGE_STYLE[stage]
    x, y, z = a["loc"]
    sx, sy, sz = (s * 50 for s in a["scale"])
    r = max(sx, sy) / 2
    label = style["label"] if stage not in legend_done else None
    legend_done.add(stage)
    ax.add_patch(plt.Circle((x, y), r, color=style["color"], alpha=style["alpha"],
                            ec="none", zorder=4, label=label))

ax.set_xlim(-700, 750)
ax.set_ylim(1400, 2500)
ax.set_aspect("equal")
ax.set_xlabel("X, см")
ax.set_ylabel("Y, см")
ax.set_title("Этаж -4, R1: система заражения (вид сверху)")
ax.legend(loc="upper left", facecolor="#2a2a2a", labelcolor="white")
ax.grid(color="#333333", lw=0.4)

out = SCRIPT_DIR + r"\floor_minus4_growth_check.png"
fig.savefig(out, dpi=140, facecolor="#1c1c1c", bbox_inches="tight")
print("saved:", out)
