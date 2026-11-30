# -*- coding: utf-8 -*-
"""Восстановление ИСХОДНОЙ раскладки жил scatter_veins.py (seed 777001),
без спавна: повторяются все вызовы random в том же порядке, трассы - через MCP.
Выход: Saved/veins_original.json  {label: {x,y,z,pitch,yaw,roll,sx,sy,sz,mesh}}"""
import json, subprocess, math, random, os

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
VEINS = [("Growth_vein_S", 0.45), ("Growth_vein_M", 0.35), ("Growth_vein_B", 0.2)]


def mcp(batch):
    open("Scripts/_mcp_recon.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_recon.json"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                res.append(json.loads(line))
            except Exception:
                res.append(None)
    return res


def pick():
    r = random.random()
    acc = 0
    for m, w in VEINS:
        acc += w
        if r <= acc:
            return m
    return VEINS[0][0]


orig = {}
pts = json.load(open("Scripts/_growth_pts2.json"))
random.seed(777001)

for n, room_pts in pts.items():
    floor_pts = [p for p in room_pts if p[2] <= 150]
    if not floor_pts:
        continue
    plan = []
    for (px, py, pz) in floor_pts:
        k = random.randint(4, 6)
        base_ang = random.uniform(0, 6.283)
        for i in range(k):
            ang = base_ang + i * (6.283 / k) + random.uniform(-0.5, 0.5)
            sx = px + 25 * math.cos(ang)
            sy = py + 25 * math.sin(ang)
            plan.append({"x": sx, "y": sy, "yaw": math.degrees(ang), "pz": pz})
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in plan]
    res = mcp(batch)
    idx = 0
    for p, r0 in zip(plan, res):
        if not r0 or r0.get("returnValue") is None:
            continue
        z = 480 - r0["returnValue"]
        if not (-90 <= z <= 160) or abs(z - p["pz"]) > 90:
            continue
        sc = random.uniform(0.8, 1.3)
        nm = f"К{n}_Жила_{idx:03d}"
        idx += 1
        mesh = pick()
        sz = random.uniform(0.7, 1.0)
        orig[nm] = {"x": p["x"], "y": p["y"], "z": z - 2, "pitch": 0,
                    "yaw": p["yaw"], "roll": 0, "sx": sc, "sy": sc, "sz": sz, "mesh": mesh}
    print(f"R{n}: floor veins={idx}", flush=True)

ROOMS = {
    "01": (-1300, 780, 1420, 2670),  "02": (-650, 2240, -390, 710),
    "03": (2850, 4030, -410, 1030),  "04": (3860, 4990, 510, 2190),
    "05": (3200, 4070, 1100, 2470),  "06": (1150, 3000, 1000, 2480),
    "07": (3400, 4920, 3000, 4190),  "08": (4045, 4850, 2495, 5995),
    "09": (2400, 4600, 4150, 5100),  "11": (-280, 1880, 4470, 5670),
    "12": (-700, 1190, 2990, 4990),  "13": (-980, 990, 2190, 2960),
    "14": (-1220, -320, 880, 2090),
}
ZCEIL = 500
for n, (X0, X1, Y0, Y1) in ROOMS.items():
    w, h = X1 - X0, Y1 - Y0
    perim_m = 2 * (w + h) / 100.0
    area_m2 = w * h / 10000.0
    n_wall = max(6, int(perim_m / 2.2))
    n_ceil = max(3, int(area_m2 / 30))
    idx = 0
    for _ in range(n_wall):
        side = random.choice([0, 1, 2, 3])
        if side == 0:
            wx, wy, yaw = X0 + 4, random.uniform(Y0 + 60, Y1 - 60), 90
        elif side == 1:
            wx, wy, yaw = X1 - 4, random.uniform(Y0 + 60, Y1 - 60), -90
        elif side == 2:
            wx, wy, yaw = random.uniform(X0 + 60, X1 - 60), Y0 + 4, 0
        else:
            wx, wy, yaw = random.uniform(X0 + 60, X1 - 60), Y1 - 4, 180
        pitch = random.choices([0, -90, 90], weights=[0.5, 0.35, 0.15])[0]
        wz = random.uniform(40, 320) if pitch == 0 else random.uniform(60, 200)
        sc = random.uniform(0.8, 1.3)
        nm = f"К{n}_Жила_стена_{idx:03d}"
        idx += 1
        mesh = pick()
        yaw2 = yaw + random.uniform(-20, 20) if pitch == 0 else yaw
        roll = random.uniform(-15, 15)
        sz = random.uniform(0.7, 1.0)
        orig[nm] = {"x": wx, "y": wy, "z": wz, "pitch": pitch,
                    "yaw": yaw2, "roll": roll, "sx": sc, "sy": sc, "sz": sz, "mesh": mesh}
    for _ in range(n_ceil):
        sc = random.uniform(0.9, 1.4)
        nm = f"К{n}_Жила_пот_{idx:03d}"
        idx += 1
        mesh = pick()
        x = random.uniform(X0 + 80, X1 - 80)
        y = random.uniform(Y0 + 80, Y1 - 80)
        yaw = random.uniform(0, 360)
        sz = random.uniform(0.7, 1.0)
        orig[nm] = {"x": x, "y": y, "z": ZCEIL - 2, "pitch": 0,
                    "yaw": yaw, "roll": 180, "sx": sc, "sy": sc, "sz": sz, "mesh": mesh}
    print(f"R{n}: walls={n_wall} ceil={n_ceil}", flush=True)

json.dump(orig, open("Saved/veins_original.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total original:", len(orig))
