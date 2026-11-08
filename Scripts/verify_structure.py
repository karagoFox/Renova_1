import json
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
actors = json.loads((ROOT / "level_dump.json").read_text(encoding="utf-8"))
roots = Counter(a["folder"].split("/")[0] for a in actors)
system = Counter(a["folder"] for a in actors if a["folder"].startswith("System/"))
labels = [a["label"] for a in actors]

assert roots.get("Density", 0) == 0, "Случайная засыпка не удалена полностью"
assert sum(label.startswith("Дверь_") and label.endswith("_BP") for label in labels) == 5, "Изменился состав дверей"
assert all(f"К10_Насос_{i}" in labels for i in range(3)), "В насосной должно быть 3 насоса"
assert all(f"К12_Насос_{i}" in labels for i in range(4)), "В R12 должно быть 4 насоса"
assert all(f"К04_Фильтр_{i}" in labels for i in range(3)), "В фильтрационной должно быть 3 фильтра"

print("Folder roots:", dict(sorted(roots.items())))
print("System rooms:", dict(sorted(system.items())))
print("Doors, pumps and filters: OK")

fig, ax = plt.subplots(figsize=(12, 14))
styles = {
    "Structures": ("#c8c8c8", 8, "Стены и полы"),
    "Blockout": ("#b8c4ce", 10, "Базовый блокаут"),
    "Details": ("#d6cba8", 12, "Детали"),
    "Lighting": ("#ffd54f", 16, "Свет"),
}
for folder, (color, size, title) in styles.items():
    pts = [a["loc"] for a in actors if a["folder"].split("/")[0] == folder]
    if pts:
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=size, c=color, label=title, zorder=1)

system_styles = [
    ("Перила", ("Перила",), "#2e8b57", 16),
    ("Трубы и трассы", ("Труба", "Трасса", "Коллектор", "Подача", "Обвязка", "Стояк", "Радиус", "Кабель"), "#2878b5", 22),
    ("Насосы", ("Насос",), "#c43c39", 65),
    ("Фильтры", ("Фильтр",), "#8e44ad", 65),
    ("Ящики", ("Ящики", "Штабель"), "#d68910", 24),
]
for title, tokens, color, size in system_styles:
    pts = [a["loc"] for a in actors if a["folder"].startswith("System/") and any(token in a["label"] for token in tokens)]
    if pts:
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=size, c=color, label=title, zorder=3)

room_centers = {
    "R1": (100, 2100), "R2": (1835, 155), "R3": (3065, 185),
    "R4": (4540, 1495), "R5": (3565, 1885), "R6": (1860, 1625),
    "R7": (4175, 3390), "R8": (4465, 4950), "R9": (2940, 5145),
    "R10": (2500, 3400), "R11": (855, 5330), "R12": (195, 3790),
    "R13": (-35, 2580), "R14": (-95, 1630),
}
for name, (x, y) in room_centers.items():
    ax.text(x, y, name, fontsize=12, weight="bold", ha="center", va="center", color="#222222")

ax.set_title("Этаж −4: проверка системной расстановки")
ax.set_aspect("equal", adjustable="box")
ax.grid(True, alpha=0.2)
ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0))
ax.set_xlabel("X, см")
ax.set_ylabel("Y, см")
fig.tight_layout()
out = ROOT / "floor_minus4_system_check.png"
fig.savefig(out, dpi=160)
print("Saved:", out)
