# Раскладка этажа -3 по референсу floor_minus3_reference_v2.png.
# Координаты в пикселях оригинала (1402x1122), масштаб 0.065 м/px (~61x68 м, как -4).
# Якорь: центр R1 (лифт) = К02_Шахта этажа -4 (1835, 155).
import json
import os
from collections import deque

SCALE = 0.065  # м/px
LIFT_PX = (471.0, 80.5)
LIFT_WORLD = (1835.0, 155.0)

# name: (x0, y0, x1, y1) в px
ROOMS = {
    "Room_01": (407, 21, 505, 140),      # лифтовая шахта
    "Room_02T": (505, 21, 835, 126),     # верхний технический коридор
    "Room_02": (645, 126, 729, 393),     # распределительный коридор
    "Room_03": (329, 140, 645, 393),     # насосный зал А
    "Room_04": (729, 126, 967, 364),     # насосный зал В
    "Room_05": (967, 84, 1122, 407),     # резервуар чистой техводы
    "Room_06": (364, 393, 610, 547),     # резервуар реагентов
    "Room_07": (610, 393, 799, 547),     # центральный узел коридора
    "Room_08": (799, 407, 967, 547),     # фильтрационная 1
    "Room_09": (967, 407, 1226, 547),    # фильтрационная 2
    "Room_10": (610, 547, 792, 722),     # центральный распределительный узел
    "Room_11": (336, 547, 610, 715),     # узел запорных клапанов
    "Room_12": (869, 575, 1220, 799),    # теплообменный узел
    "Room_13": (350, 715, 603, 869),     # компрессорная
    "Room_14": (294, 869, 617, 1016),    # склад запчастей
    "Room_15": (673, 841, 764, 1058),    # тех. переход к -2 (лестница)
    "Room_16": (869, 799, 1199, 1065),   # аварийный сливной тоннель
    "Corr_09": (869, 547, 1220, 575),    # коридор R8/R9 -> R12
    "Corr_12": (792, 575, 869, 680),     # коридор R10 -> R12
    "Corr_15": (617, 869, 673, 940),     # коридор R14 -> R15 (спавн ГГ)
    "Corr_1015": (673, 722, 764, 841),   # коридор R10 -> R15
    "Corr_16": (764, 940, 869, 1016),    # коридор R15 -> R16
}

# (a, b, axis, fixed, pos): axis v - стена x=fixed, проём в точке y=pos; h - наоборот
DOORS = [
    ("Room_01", "Room_02T", "v", 505, 70),
    ("Room_02T", "Room_02", "h", 126, 687),
    ("Room_02T", "Room_04", "h", 126, 780),
    ("Room_03", "Room_02", "v", 645, 260),
    ("Room_02", "Room_04", "v", 729, 240),
    ("Room_04", "Room_05", "v", 967, 240),
    ("Room_03", "Room_06", "h", 393, 480),
    ("Room_02", "Room_07", "h", 393, 687),
    ("Room_06", "Room_07", "v", 610, 470),
    ("Room_07", "Room_08", "v", 799, 470),
    ("Room_08", "Room_09", "v", 967, 470),
    ("Room_05", "Room_09", "h", 407, 1040),
    ("Room_07", "Room_10", "h", 547, 700),
    ("Room_06", "Room_11", "h", 547, 480),
    ("Room_11", "Room_10", "v", 610, 630),
    ("Room_10", "Corr_12", "v", 792, 627),
    ("Corr_12", "Room_12", "v", 869, 627),
    ("Room_08", "Corr_09", "h", 547, 918),
    ("Room_09", "Corr_09", "h", 547, 1090),
    ("Corr_09", "Room_12", "h", 575, 1000),
    ("Room_11", "Room_13", "h", 715, 470),
    ("Room_13", "Room_14", "h", 869, 470),
    ("Room_14", "Corr_15", "v", 617, 905),
    ("Corr_15", "Room_15", "v", 673, 905),
    ("Room_10", "Corr_1015", "h", 722, 718),
    ("Corr_1015", "Room_15", "h", 841, 718),
    ("Room_15", "Corr_16", "v", 764, 978),
    ("Corr_16", "Room_16", "v", 869, 978),
    ("Room_12", "Room_16", "h", 799, 1030),
]

WATER = [
    {"room": "Room_05", "x0": 992, "y0": 110, "x1": 1097, "y1": 380, "depth": 1.2},
    {"room": "Room_16", "x0": 894, "y0": 824, "x1": 1174, "y1": 1040, "depth": 0.3},
]

SPAWN_PX = (640, 905)  # Corr_15, точка появления ГГ по референсу


def overlaps():
    bad = []
    names = list(ROOMS)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = ROOMS[names[i]], ROOMS[names[j]]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 0.5 and oy > 0.5:
                bad.append((names[i], names[j], ox, oy))
    return bad


def door_on_wall(d):
    a, b, axis, fixed, pos = d
    ra, rb = ROOMS[a], ROOMS[b]
    tol = 0.6
    if axis == "v":
        # общая вертикальная стена: x1 одной = x0 другой
        shared = abs(ra[2] - fixed) < tol and abs(rb[0] - fixed) < tol or \
                 abs(rb[2] - fixed) < tol and abs(ra[0] - fixed) < tol
        lo = max(ra[1], rb[1]) + 16
        hi = min(ra[3], rb[3]) - 16
        return shared and lo <= pos <= hi
    else:
        shared = abs(ra[3] - fixed) < tol and abs(rb[1] - fixed) < tol or \
                 abs(rb[3] - fixed) < tol and abs(ra[1] - fixed) < tol
        lo = max(ra[0], rb[0]) + 16
        hi = min(ra[2], rb[2]) - 16
        return shared and lo <= pos <= hi


def reachable():
    graph = {}
    for a, b, *_ in DOORS:
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    seen = {"Room_01"}
    q = deque(["Room_01"])
    while q:
        n = q.popleft()
        for m in graph.get(n, ()):
            if m not in seen:
                seen.add(m)
                q.append(m)
    return set(ROOMS) - seen


def main():
    out = {
        "scale_m_per_px": SCALE,
        "lift": {"plan_px": list(LIFT_PX), "world": list(LIFT_WORLD)},
        "level": "/Game/TFPMovement/Demo/Levels/L_Default_DevMap",
        "z0": 600, "wall_h": 400, "wall_t": 0.35,
        "rooms": [{"name": n, "x0": r[0], "y0": r[1], "x1": r[2], "y1": r[3]}
                  for n, r in ROOMS.items()],
        "doors": [{"a": a, "b": b, "axis": ax, "fixed": fx, "pos": p}
                  for a, b, ax, fx, p in DOORS],
        "water": WATER,
        "spawn_px": list(SPAWN_PX),
        "stairs": {"room": "Room_15", "steps": 12, "rise_cm": 25, "width_m": 4.0},
    }
    bad = overlaps()
    print("Пересечения комнат:", bad if bad else "нет")
    bad_doors = [d for d in DOORS if not door_on_wall(d)]
    print("Двери не на общей стене:", bad_doors if bad_doors else "нет")
    un = reachable()
    print("Недостижимые помещения:", un if un else "нет (все связаны с лифтом)")
    assert not bad and not bad_doors and not un, "Раскладка не прошла проверку"
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "layouts", "floor_minus3_v2.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Сохранено:", path)
    for n, r in ROOMS.items():
        print(f"  {n}: {(r[2]-r[0])*SCALE:.1f} x {(r[3]-r[1])*SCALE:.1f} м")


if __name__ == "__main__":
    main()
