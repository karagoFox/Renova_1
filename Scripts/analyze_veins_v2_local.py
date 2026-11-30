# -*- coding: utf-8 -*-
import json, collections, math, re

ROOMS = {
    "01": (-1300, 780, 1420, 2670), "02": (-650, 2240, -390, 710),
    "03": (2850, 4030, -410, 1030), "04": (3860, 4990, 510, 2190),
    "05": (3200, 4070, 1100, 2470), "06": (1150, 3000, 1000, 2480),
    "07": (3400, 4920, 3000, 4190), "08": (4045, 4850, 2495, 5995),
    "09": (2400, 4600, 4150, 5100), "11": (-280, 1880, 4470, 5670),
    "12": (-700, 1190, 2990, 4990), "13": (-980, 990, 2190, 2960),
    "14": (-1220, -320, 880, 2090),
}

data = json.load(open("Saved/veins_v2_live.json", encoding="utf-8"))["v2"]
by_room = collections.defaultdict(list)
for a in data:
    by_room[a["label"][1:3]].append(a)

for room, actors in sorted(by_room.items()):
    meshes = collections.Counter(a["mesh"].split("Growth_vein_")[-1].split(".")[0] for a in actors)
    scales = [a["transform"]["scale"]["x"] for a in actors]
    x0, x1, y0, y1 = ROOMS[room]
    outside = []
    for a in actors:
        loc = a["transform"]["location"]
        if not (x0 <= loc["x"] <= x1 and y0 <= loc["y"] <= y1):
            actual = [r for r, (ax0, ax1, ay0, ay1) in ROOMS.items()
                      if ax0 <= loc["x"] <= ax1 and ay0 <= loc["y"] <= ay1]
            outside.append((a["label"], round(loc["x"]), round(loc["y"]), round(loc["z"]), actual))
    print("R" + room, "count", len(actors), "meshes", dict(sorted(meshes.items())),
          "scale", round(min(scales), 2), round(max(scales), 2),
          "large", sum(s >= 1.4 for s in scales))
    print(" outside", len(outside))
    for row in outside:
        print("  ", row)

# Покрытие родителей R05/R06/R14 новыми жилами в радиусе 4 м по XY.
pts = json.load(open("Scripts/_growth_pts2.json", encoding="utf-8"))
for room in ("05", "06", "14"):
    actors = by_room[room]
    uncovered = []
    counts = []
    for p in [p for p in pts[room] if p[2] <= 150]:
        near = [a for a in actors if math.dist((p[0], p[1]),
                (a["transform"]["location"]["x"], a["transform"]["location"]["y"])) <= 400]
        counts.append(len(near))
        if not near:
            uncovered.append(p)
    print("R" + room, "parent coverage", sum(c > 0 for c in counts), "/", len(counts),
          "near counts", counts, "uncovered", uncovered)
