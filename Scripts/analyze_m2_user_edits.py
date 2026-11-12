# Сверка свежего дампа (после правок владельца 11.11.2026) с прежним дампом M2
# и генерация схемы сверху. Только чтение JSON/PNG, редактор не нужен.
import json
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NEW = os.path.join(SCRIPT_DIR, "level_dump_m2_user_2026-11-11.json")
OLD = os.path.join(SCRIPT_DIR, "level_dump_m2.json")
OUT_PNG = os.path.join(SCRIPT_DIR, "m2_topdown_user_2026-11-11.png")
OUT_MD = os.path.join(SCRIPT_DIR, "m2_user_edits_analysis.md")

new = json.load(open(NEW, encoding="utf-8"))
old = json.load(open(OLD, encoding="utf-8"))


def key(a):
    return a["label"]


old_m = {key(a): a for a in old}
new_m = {key(a): a for a in new}

# --- сверка по M2 (этаж -2) ---
old_m2 = {k: a for k, a in old_m.items() if "_M2" in a.get("folder", "")}
new_m2 = {k: a for k, a in new_m.items() if "_M2" in a.get("folder", "")}

added = sorted(set(new_m2) - set(old_m2))
removed = sorted(set(old_m2) - set(new_m2))
moved, rescaled, rotated = [], [], []
for k in sorted(set(old_m2) & set(new_m2)):
    o, n = old_m2[k], new_m2[k]
    do = max(abs(o["loc"][i] - n["loc"][i]) for i in range(3))
    ds = max(abs(o["scale"][i] - n["scale"][i]) for i in range(3))
    dr = max(abs(o["rot"][i] - n["rot"][i]) for i in range(3))
    if do > 1.0:
        moved.append((k, o["loc"], n["loc"]))
    if ds > 0.01:
        rescaled.append((k, o["scale"], n["scale"]))
    if dr > 1.0:
        rotated.append((k, o["rot"], n["rot"]))

# --- проверка перекрытия (плита между -3 и -2) ---
# ищем горизонтальные плиты (кубы, scale.z <= 1) в диапазоне Z 850..1100
slabs = []
for a in new:
    if a["class"] != "StaticMeshActor":
        continue
    sx, sy, sz = a["scale"]
    z = a["loc"][2]
    if sz <= 1.0 and sz * 100 <= 100 and 850 <= z <= 1100 and min(sx, sy) > 5:
        slabs.append((a["label"], a["folder"], a["loc"], a["scale"]))
slabs.sort(key=lambda s: -s[2][2])

# --- проверка ориентации труб M2 ---
pipes = [a for a in new_m2.values() if "Труба" in a["label"] or "Магистраль" in a["label"]]
bad_rot = [a["label"] for a in pipes
           if abs(a["rot"][0]) < 45 and abs(a["rot"][2]) < 45]  # pitch и roll малы = вертикаль

# --- стены M2: нижняя грань и верхняя грань ---
walls = [a for a in new_m2.values() if "Стена" in a["label"]]
wall_z = sorted(set(round(a["loc"][2] - a["scale"][2] * 100 / 2, 1) for a in walls)) if walls else []

# --- схема сверху M2 ---
fig, ax = plt.subplots(figsize=(11, 12))
colors = {"Structures": "#888888", "System": "#cc6600", "Details": "#3366aa",
          "Lighting": "#dddd33", "Growth": "#aa3333"}
for a in new_m2.values():
    x, y, z = a["loc"]
    sx, sy, sz = a["scale"]
    # кубы: scale в м (переведены при спавне), позиция в см
    w, h = sx * 100, sy * 100
    cat = a["folder"].split("_")[0]
    c = colors.get(cat, "#999999")
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h,
                           color=c, alpha=0.55, lw=0.5))
    if "Труба" in a["label"] or "Магистраль" in a["label"]:
        ax.plot(x, y, "o", ms=2, color="#ff3300")
ax.set_aspect("equal")
ax.set_title("Floor -2 (user edits 11.11.2026) — topdown")
plt.tight_layout()
plt.savefig(OUT_PNG, dpi=110)
plt.close()

# --- отчёт ---
L = []
L.append("# Анализ правок владельца 11.11.2026 (этаж −2)\n")
L.append(f"Свежий дамп: {len(new)} акторов всего; M2: было {len(old_m2)} → стало {len(new_m2)}.\n")
L.append(f"## Состав M2\n- Добавлено: {len(added)}\n- Удалено: {len(removed)}\n- Сдвинуто (>1 см): {len(moved)}\n- Перемасштабировано: {len(rescaled)}\n- Повёрнуто: {len(rotated)}\n")
if removed:
    L.append("### Удалено владельцем\n" + "\n".join(f"- {k}" for k in removed[:60]) + "\n")
if added:
    L.append("### Добавлено владельцем\n" + "\n".join(f"- {k}" for k in added[:60]) + "\n")
if rescaled:
    L.append("### Перемасштабировано\n" + "\n".join(
        f"- {k}: {o} → {n}" for k, o, n in rescaled[:40]) + "\n")
if rotated:
    L.append("### Повёрнуто\n" + "\n".join(
        f"- {k}: {o} → {n}" for k, o, n in rotated[:40]) + "\n")
L.append("## Перекрытие между −3 и −2 (плиты 850–1100 см)\n")
for lab, fol, loc, sc in slabs[:20]:
    L.append(f"- {lab} [{fol}] z={loc[2]} толщина={sc[2]} м размер={sc[0]:.1f}×{sc[1]:.1f} м")
L.append(f"\n## Ориентация труб M2\n- Всего труб: {len(pipes)}; вертикальных (без pitch/roll 90): {len(bad_rot)}")
for b in bad_rot[:20]:
    L.append(f"  - подозрительная: {b}")
L.append(f"\n## Стены M2: нижние грани по Z (см): {wall_z[:12]}")
open(OUT_MD, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L[:60]))
print("PNG:", OUT_PNG)
