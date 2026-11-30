# -*- coding: utf-8 -*-
"""Достройка жил по алгоритму правок владельца (анализ 65 ручных добавлений):
- радиальные веера 4-7 жил от кластера нароста, точная посадка на пол;
- масштаб 0.8-1.3 (85%), крупные магистральные 1.4-2.2 (15%);
- цепочки-ручьи между ближайшими кластерами;
- комнаты без её правок: R5, R6, R14 (веера к существующим) + R3, R8 (полные веера,
  родители берутся из живых акторов Налёт/Кладка, т.к. в старом плане их не было);
- новые меши D-H в миксе для разнообразия.
НЕ удаляет ничего. Идемпотентно по суффиксу _в2_ в имени."""
import json, subprocess, math, random, glob, collections

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
A = "editor_toolset.toolsets.actor.ActorTools"
MESH_DIR = "/Game/Growth/Meshes/"
MIX = [("Growth_vein_S", .25), ("Growth_vein_M", .25), ("Growth_vein_B", .12),
       ("Growth_vein_D", .10), ("Growth_vein_E", .05), ("Growth_vein_F", .10),
       ("Growth_vein_G", .07), ("Growth_vein_H", .06)]
random.seed(29011342)


def mcp(batch):
    open("Scripts/_mcp_vein2.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_vein2.json"],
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
    for m, w in MIX:
        acc += w
        if r <= acc:
            return m
    return MIX[0][0]


def scale_xy():
    return random.uniform(0.8, 1.3) if random.random() < 0.85 else random.uniform(1.4, 2.2)


# --- существующие жилы: максимальные индексы и веера v2 (идемпотентность) ---
cur = {}
for f in glob.glob('Saved/veins_dump_*.json'):
    for a in json.load(open(f, encoding='utf-8')):
        if 'label' in a:
            cur[a['label']] = a
maxidx = collections.defaultdict(int)
for nm in cur:
    if '_Жила_' in nm and '_в2_' not in nm:
        try:
            idx = int(nm.rsplit('_', 1)[1])
            maxidx[nm[1:3]] = max(maxidx[nm[1:3]], idx)
        except ValueError:
            pass
existing_v2 = [nm for nm in cur if '_в2_' in nm]
if existing_v2:
    print('v2 already present:', len(existing_v2), '- removing for respawn')
    refs = [cur[nm]['ref'] for nm in existing_v2]
    for i in range(0, len(refs), 30):
        mcp([{"toolset": S, "tool": "remove_from_scene", "args": {"actor": {"refPath": r}}}
             for r in refs[i:i + 30]])

# --- родители ---
pts = json.load(open("Scripts/_growth_pts2.json"))
PARENTS = {}
for n in ('05', '06', '14'):
    PARENTS[n] = [(p[0], p[1], p[2]) for p in pts.get(n, []) if p[2] <= 150]

# R3/R8: живые Налёт/Кладка на полу
for n in ('03', '08'):
    found = mcp([{"toolset": S, "tool": "find_actors",
                  "args": {"name": "К%s_Налёт" % n, "tag": "", "collision_channels": []}}])
    refs = found[0].get('returnValue') if found and found[0] else []
    tr = mcp([{"toolset": A, "tool": "get_actor_transform", "args": {"actor": {"refPath": a['refPath']}}}
              for a in refs or []])
    parents = []
    for r in tr:
        if r and 'returnValue' in r:
            loc = r['returnValue']['location']
            if loc['z'] <= 150:
                parents.append((loc['x'], loc['y'], loc['z']))
    PARENTS[n] = parents
    print('R%s live parents: %d' % (n, len(parents)), flush=True)

FAN = {'03': (4, 6), '05': (2, 3), '06': (3, 4), '08': (4, 6), '14': (2, 3)}
STREAM_ROOMS = {'03', '06', '08'}
counters = dict(maxidx)

for n in ('03', '05', '06', '08', '14'):
    parents = PARENTS[n]
    if not parents:
        continue
    plan = []
    k0, k1 = FAN[n]
    for (px, py, pz) in parents:
        k = random.randint(k0, k1)
        base_ang = random.uniform(0, 6.283)
        for i in range(k):
            ang = base_ang + i * (6.283 / k) + random.uniform(-0.5, 0.5)
            sx = px + 25 * math.cos(ang)
            sy = py + 25 * math.sin(ang)
            plan.append({'x': sx, 'y': sy, 'yaw': math.degrees(ang), 'pz': pz})
    # ручьи между ближайшими кластерами
    if n in STREAM_ROOMS and len(parents) > 1:
        used = set()
        for i, (px, py, pz) in enumerate(parents):
            best, best_j, bd = None, -1, 1e9
            for j, (qx, qy, qz) in enumerate(parents):
                if j == i or (j, i) in used:
                    continue
                d = math.dist((px, py), (qx, qy))
                if d < bd:
                    best, best_j, bd = (qx, qy), j, d
            used.add((i, best_j))
            if best and 150 < bd < 1500:
                steps = max(2, int(bd / 120))
                for s in range(1, steps):
                    t = s / steps
                    x = px + (best[0] - px) * t + random.uniform(-25, 25)
                    y = py + (best[1] - py) * t + random.uniform(-25, 25)
                    ang = math.degrees(math.atan2(best[1] - py, best[0] - px)) + random.uniform(-30, 30)
                    plan.append({'x': x, 'y': y, 'yaw': ang, 'pz': pz})
    res = mcp([{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in plan])
    batch = []
    cnt = counters.get(n, 0)
    placed = 0
    for p, r0 in zip(plan, res):
        if not r0 or r0.get("returnValue") is None:
            continue
        z = 480 - r0["returnValue"]
        if not (-120 <= z <= 160) or abs(z - p["pz"]) > 120:
            continue
        sc = scale_xy()
        cnt += 1
        nm = "К%s_Жила_в2_%03d" % (n, cnt)
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": MESH_DIR + pick(), "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z - 2},
                      "rotation": {"pitch": 0, "yaw": p["yaw"], "roll": 0},
                      "scale": {"x": sc, "y": sc, "z": random.uniform(0.7, 1.0)}},
            "snap_to_ground": False}})
        batch.append({"toolset": S, "tool": "set_actor_folder", "args": {
            "actor": {"refPath": "last"}, "folder_path": "Growth/Room_%s/02_Patina" % n}})
        # set_actor_folder по имени вместо ref: используем name после спавна отдельным проходом
        batch.pop()
        placed += 1
        if len(batch) >= 30:
            mcp(batch)
            batch = []
    if batch:
        mcp(batch)
    counters[n] = cnt
    print('R%s: parents=%d planned=%d placed=%d' % (n, len(parents), len(plan), placed), flush=True)

# --- папки ---
for n in ('03', '05', '06', '08', '14'):
    r = mcp([{"toolset": S, "tool": "find_actors",
              "args": {"name": "К%s_Жила_в2_" % n, "tag": "", "collision_channels": []}}])
    refs = r[0].get('returnValue') if r and r[0] else []
    for i in range(0, len(refs or []), 30):
        mcp([{"toolset": S, "tool": "set_actor_folder",
              "args": {"actor": {"refPath": a['refPath']},
                       "folder_path": "Growth/Room_%s/02_Patina" % n}} for a in refs[i:i + 30]])
print('folders done', flush=True)

mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print('saved', flush=True)
