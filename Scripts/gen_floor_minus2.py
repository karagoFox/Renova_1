# Раскладка этажа -2 (техническое подполье) по референсу floor_minus2_reference.png.
# Координаты в пикселях оригинала (1213x1296), масштаб по линейке: 20 м = 226 px -> 0.088 м/px.
# Якорь: спавн ГГ (переход с -3, лестница Н_Лестница этажа -3, мир 3444, 5334..5929) = px (652, 995).
# Заражение НЕ ставим (указание владельца, 08.11.2026).
import json
import os
from collections import deque

SCALE = 0.088  # м/px по линейке референса
SPAWN_PX = (652.0, 995.0)
SPAWN_WORLD = (3444.0, 5900.0)

# Пол -2 на Z0 = 1020: над потолком -3 (плита 1000..1010), без перекрытия объёма -3.
# Лестница -3 приходит на z=900; в полу R15 прорезана шахта (floor_holes),
# внутри неё достройка ступеней 900 -> 1020 (place-скрипт).
# R15 затоплена без углубления пола (углубление упрётся в потолок -3): вода 25 см на полу.

# name: (x0, y0, x1, y1) в px. Комнаты делят общие кромки ровно (разбиение без зазоров/пересечений).
ROOMS = {
    "Room_01":  (345,  95, 615, 253),   # 1 лестничная шахта (к -1)
    "Lift_02":  (615,  85, 697, 253),   # лифт на -1 (верх-центр)
    "Room_02":  (697,  95, 868, 253),   # 2 вентиляционная камера (4 решётки)
    "Room_03":  (340, 253, 1065, 341),  # 3 кабельная галерея
    "Room_04":  (868,  95, 1012, 253),  # 4 распределительная подстанция
    "Room_05":  (305, 341, 548, 463),   # 5 ремонтная мастерская
    "Room_06":  (312, 463, 548, 650),   # 6 склад запчастей
    "Room_07":  (618, 341, 883, 584),   # 7 компрессорная станция
    "Room_08":  (548, 341, 618, 584),   # 8 коридор технических труб (северный)
    "Corr_08E": (883, 341, 950, 584),   # 8 коридор технических труб (восточный)
    "Room_08B": (548, 584, 950, 656),   # 8 коридор технических труб (южный)
    "Room_09":  (950, 341, 1065, 565),  # 9 вентиляционный узел
    "Room_13":  (950, 565, 1025, 656),  # 13 лифт/грузовая шахта (на -1)
    "Room_14":  (1025, 600, 1160, 692), # 14 тоннель к соседнему корпусу
    "Room_10":  (295, 650, 548, 830),   # 10 склад химреагентов (верх)
    "Room_10B": (295, 830, 470, 965),   # 10 склад химреагентов (низ, цистерна)
    "Room_11":  (548, 656, 812, 830),   # 11 насосная дренажной системы
    "Room_12":  (812, 656, 1025, 840),  # 12 технический коридор
    "Room_15":  (470, 830, 812, 1090),  # 15 очистной приёмок (затоплен), спавн ГГ
    "Room_16":  (812, 840, 1040, 1055), # 16 аварийный выход к промзоне
}

# (a, b, axis, fixed, pos, open): axis v - стена x=fixed, проём в точке y=pos; h - наоборот
DOORS = [
    ("Room_01", "Room_03", "h", 253, 448, False),
    ("Room_01", "Room_03", "h", 253, 520, False),
    ("Lift_02", "Room_03", "h", 253, 655, False),
    ("Lift_02", "Room_02", "v", 697, 180, False),
    ("Room_02", "Room_03", "h", 253, 760, False),
    ("Room_04", "Room_03", "h", 253, 890, False),
    ("Room_03", "Room_05", "h", 341, 460, True),
    ("Room_03", "Room_08", "h", 341, 580, True),
    ("Room_03", "Room_07", "h", 341, 760, False),
    ("Room_03", "Corr_08E", "h", 341, 915, True),
    ("Room_03", "Room_09", "h", 341, 1005, True),
    ("Room_05", "Room_06", "h", 463, 470, False),
    ("Room_05", "Room_08", "v", 548, 430, True),
    ("Room_07", "Room_08", "v", 618, 460, True),
    ("Room_08", "Room_08B", "h", 584, 583, True),
    ("Room_07", "Room_08B", "h", 584, 750, True),
    ("Corr_08E", "Room_08B", "h", 584, 910, True),
    ("Corr_08E", "Room_09", "v", 950, 450, True),
    ("Room_09", "Room_13", "h", 565, 985, False),
    ("Room_08B", "Room_11", "h", 656, 675, True),
    ("Room_08B", "Room_12", "h", 656, 880, True),
    ("Room_08B", "Room_13", "v", 950, 615, True),
    ("Room_13", "Room_12", "h", 656, 985, False),
    ("Room_13", "Room_14", "v", 1025, 630, False),
    ("Room_11", "Room_12", "v", 812, 740, True),
    ("Room_06", "Room_10", "h", 650, 358, False),
    ("Room_10", "Room_10B", "h", 830, 358, False),
    ("Room_10B", "Room_15", "v", 470, 880, False),
    ("Room_10", "Room_15", "h", 830, 510, False),
    ("Room_11", "Room_15", "h", 830, 700, False),
    ("Room_12", "Room_16", "h", 840, 950, True),
    ("Room_15", "Room_16", "v", 812, 950, False),
]

# перепад пола в см относительно базового уровня (0: все комнаты заподлицо,
# углубления нет - упрётся в потолок -3)
DZ = {}

WATER = [
    # очистной приёмок: вода стоит на полу (глубина 25 см), крупная, у западной кромки;
    # сухая полоса на востоке: входы из R11/R12 и лестничная шахта со спавном
    {"room": "Room_15", "x0": 476, "y0": 850, "x1": 616, "y1": 1088, "depth": 0.25},
]

# прорези в плитах пола (лестничная шахта из -3); потолок над шахтой сплошной
FLOOR_HOLES = [
    {"room": "Room_15", "x0": 618, "y0": 925, "x1": 692, "y1": 1045},
]


def overlaps():
    bad = []
    names = list(ROOMS)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = ROOMS[names[i]], ROOMS[names[j]]
            ox = min(a[2], b[2]) - max(a[0], b[0])
            oy = min(a[3], b[3]) - max(a[1], b[1])
            if ox > 0.5 and oy > 0.5:
                bad.append((names[i], names[j], round(ox, 1), round(oy, 1)))
    return bad


def door_on_wall(d):
    a, b, axis, fixed, pos = d[0], d[1], d[2], d[3], d[4]
    ra, rb = ROOMS[a], ROOMS[b]
    tol = 0.6
    if axis == "v":
        shared = abs(ra[2] - fixed) < tol and abs(rb[0] - fixed) < tol or \
                 abs(rb[2] - fixed) < tol and abs(ra[0] - fixed) < tol
        lo = max(ra[1], rb[1]) + 16
        hi = min(ra[3], rb[3]) - 16
        return shared and lo <= pos <= hi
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
    seen = {"Room_15"}
    q = deque(["Room_15"])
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
        "spawn": {"plan_px": list(SPAWN_PX), "world": list(SPAWN_WORLD)},
        "level": "/Game/TFPMovement/Demo/Levels/L_Default_DevMap",
        "z0": 1020, "wall_h": 500, "wall_t": 0.35,
        "rooms": [{"name": n, "x0": r[0], "y0": r[1], "x1": r[2], "y1": r[3],
                   "dz": DZ.get(n, 0)} for n, r in ROOMS.items()],
        "doors": [{"a": a, "b": b, "axis": ax, "fixed": fx, "pos": p, "open": o}
                  for a, b, ax, fx, p, o in DOORS],
        "water": WATER,
        "floor_holes": FLOOR_HOLES,
        "spawn_px": list(SPAWN_PX),
    }
    bad = overlaps()
    print("Пересечения комнат:", bad if bad else "нет")
    bad_doors = [d for d in DOORS if not door_on_wall(d)]
    print("Двери не на общей стене:", bad_doors if bad_doors else "нет")
    un = reachable()
    print("Недостижимые помещения:", un if un else "нет (все связаны со спавном R15)")
    assert not bad and not bad_doors and not un, "Раскладка не прошла проверку"
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "layouts", "floor_minus2.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("Сохранено:", path)
    for n, r in ROOMS.items():
        print(f"  {n}: {(r[2]-r[0])*SCALE:.1f} x {(r[3]-r[1])*SCALE:.1f} м")


if __name__ == "__main__":
    main()
