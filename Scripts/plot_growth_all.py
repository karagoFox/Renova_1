# Схемы сверху: весь этаж -4 с заражением + зум на эпицентр R6
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPT_DIR = r"E:\Games-with-AI\Renova\Scripts"
data = json.load(open(SCRIPT_DIR + r"\level_dump_growth_r1.json", encoding="utf-8"))

STAGE_STYLE = {
    "01_Slime": dict(color="#3a7d44", alpha=0.55, label="Слизь"),
    "02_Patina": dict(color="#8f1d22", alpha=0.8, label="Налёт / колонны"),
    "03_Clutch": dict(color="#c9a227", alpha=0.85, label="Кладка"),
}


def draw(ax, xlim, ylim, title, out):
    ax.set_facecolor("#1c1c1c")
    for a in data:
        if a["folder"] == "Structures":
            x, y, z = a["loc"]
            sx, sy = a["scale"][0] * 50, a["scale"][1] * 50
            ax.add_patch(plt.Rectangle((x - sx / 2, y - sy / 2), sx, sy,
                                       color="#3d3d3d", ec="#555555", lw=0.3, zorder=1))
    for a in data:
        if "oor" in a["label"] and a["label"].endswith(("_BP", "_BP2")):
            ax.add_patch(plt.Circle((a["loc"][0], a["loc"][1]), 60,
                                    color="#2266cc", zorder=3))
    legend_done = set()
    for a in data:
        if not a["folder"].startswith("Growth"):
            continue
        stage = a["folder"].split("/")[-1]
        style = STAGE_STYLE[stage]
        x, y = a["loc"][0], a["loc"][1]
        r = max(a["scale"][0], a["scale"][1]) * 25
        label = style["label"] if stage not in legend_done else None
        legend_done.add(stage)
        ax.add_patch(plt.Circle((x, y), r, color=style["color"], alpha=style["alpha"],
                                ec="none", zorder=4, label=label))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel("X, см")
    ax.set_ylabel("Y, см")
    ax.set_title(title)
    ax.legend(loc="upper left", facecolor="#2a2a2a", labelcolor="white")
    ax.grid(color="#333333", lw=0.3)
    ax.figure.savefig(out, dpi=130, facecolor="#1c1c1c", bbox_inches="tight")
    print("saved:", out)


fig, ax = plt.subplots(figsize=(14, 13))
draw(ax, (-800, 5700), (-800, 6400), "Этаж -4: заражение (все комнаты)",
     SCRIPT_DIR + r"\floor_minus4_growth_all.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 11))
draw(ax, (600, 3100), (500, 3000), "R6: камера отстоя - эпицентр заражения",
     SCRIPT_DIR + r"\floor_minus4_growth_r6.png")
plt.close(fig)
