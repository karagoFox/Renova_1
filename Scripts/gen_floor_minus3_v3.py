# Раскладка v3: v2 + разные высоты пола + водные каналы по цветному референсу.
# Мокрые помещения/каналы ниже сухих. Перепады в дверях закрываются ступенями.
import json
import os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layouts", "floor_minus3_v2.json")
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "layouts", "floor_minus3_v3.json")

with open(SRC, encoding="utf-8") as f:
    L = json.load(f)

# перепад пола в см относительно базового уровня (0 = сухие комнаты)
DZ = {
    "Room_02T": -60, "Room_02": -60, "Room_07": -60, "Room_10": -60,
    "Corr_1015": -60, "Room_05": -100, "Room_09": -80, "Room_16": -80,
}
for r in L["rooms"]:
    r["dz"] = DZ.get(r["name"], 0)

L["water"] = [
    {"room": "Room_02T", "kind": "box", "x0": 520, "y0": 60, "x1": 820, "y1": 100, "depth": 0.4},
    {"room": "Room_02", "kind": "box", "x0": 665, "y0": 140, "x1": 725, "y1": 380, "depth": 0.5},
    {"room": "Room_07", "kind": "box", "x0": 665, "y0": 400, "x1": 735, "y1": 540, "depth": 0.5},
    {"room": "Room_10", "kind": "cyl", "cx": 701, "cy": 634, "diam_m": 6.5, "depth": 0.5},
    {"room": "Corr_1015", "kind": "box", "x0": 690, "y0": 725, "x1": 748, "y1": 838, "depth": 0.5},
    {"room": "Room_05", "kind": "box", "x0": 992, "y0": 110, "x1": 1097, "y1": 380, "depth": 1.2},
    {"room": "Room_09", "kind": "box", "x0": 985, "y0": 420, "x1": 1150, "y1": 530, "depth": 0.6},
    {"room": "Room_16", "kind": "box", "x0": 890, "y0": 830, "x1": 1090, "y1": 1030, "depth": 0.5},
]

with open(DST, "w", encoding="utf-8") as f:
    json.dump(L, f, ensure_ascii=False, indent=1)
print("Сохранено:", DST)
print("Высоты пола:", DZ)
print("Водных участков:", len(L["water"]))
