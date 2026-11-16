# -*- coding: utf-8 -*-
"""Трубные системы −4 на готовых моделях (PipesKit Poly Haven). v2
Проверенные конвенции (пробы 13.11.2026, см. Scripts/diag_*.py):
  pipe02: нативно длина 1407.3 см вдоль ЛОКАЛЬНОЙ X, Ø ~49.6 см (y/z),
          геометрия от pivot смещена на (-703.7*sx, 0, 0).
  Повороты: вдоль X = (0,0,0); вдоль Y = (0,90,0); вертикально = (90,0,0).
  Масштаб: (длина/1407.3, Ø/49.6, Ø/49.6).
  cab_l: нативно 1396.7 см вдоль X, центр -698.3.
  elbow: размер (106.7, 49.5, 101.8), центр (-53.4, 0, 0) при scale 1.
  tee: размер (30.9, 20.6, 35.8), центр (45.1, -2.5, 17.5) при scale 1.
Идемпотентно: удаляет АТ_*, АМ_*, ТЕСТ_*, ДИАГ_*, пересоздаёт АМ_*.
"""
import json, subprocess, os, re

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

def find(label):
    return call("find_actors", {"name": label, "tag": "", "collision_channels": []})["returnValue"]

KIT = "/Game/MY_Content/Art/Models/PipesKit/"
A_PIPE = KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"
A_ELBOW = KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04"
A_TEE = KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe06"
A_CABLE = KIT + "modular_electric_cables_cable_straight_long"

PIPE_L0 = 1407.3   # нативная длина, см
PIPE_D0 = 49.6     # нативный Ø, см
PIPE_HALF = 703.65
CAB_L0 = 1396.7
CAB_HALF = 698.3
ELBOW_CX = -53.4
TEE_C = (45.1, -2.5, 17.5)
TEE_MAX = 35.8

TIERS = [0.5, 1.1, 1.7]
CABLE_Z = 2.3
DOOR_MARGIN = 120.0
RISER_DOOR_CLEAR = 80.0

FLOORS = {'01_0': 105.0, '01_1': 105.0, '02_0': 95.0, '02_1': 105.0,
          '03_0': 105.0, '03_1': 105.0, '04_0': 105.0, '04_1': 105.0, '05_0': 105.0,
          '07_0': -40.0, '07_1': -40.0, '08_0': -40.0, '08_1': -40.0,
          '09_0': -40.0, '09_1': -40.0, '10_0': 5.0, '10_1': 5.0,
          '11_0': -95.0, '11_1': -95.0, '12_0': 20.0, '12_1': 20.0,
          '13_0': 5.0, '13_1': 105.0, '14_0': 105.0, '14_1': 105.0}

ROTS = {'X': (0, 0, 0), 'Y': (0, 90, 0), 'Z': (90, 0, 0)}

def pivot_for_axis(axis, half_scaled, target):
    """pivot = target + смещение по оси длины (геометрия сидит на -half от pivot)."""
    if axis == 'X':
        return (target[0] + half_scaled, target[1], target[2])
    if axis == 'Y':
        return (target[0], target[1] + half_scaled, target[2])
    return (target[0], target[1], target[2] + half_scaled)

walls = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))

def pct(vals, p):
    vals = sorted(vals)
    return vals[max(0, min(len(vals) - 1, int(len(vals) * p)))]

room_bbox = {}
for a in d:
    f = a.get('folder') or ''
    m = re.search(r'Room_(\d\d)', f)
    if not m or '_M2' in f or '_M3' in f:
        continue
    r = 'Room_' + m.group(1)
    L = a['loc']
    room_bbox.setdefault(r, {'xs': [], 'ys': []})
    room_bbox[r]['xs'].append(L[0])
    room_bbox[r]['ys'].append(L[1])
BBOX = {}
for r, v in room_bbox.items():
    if len(v['xs']) < 8:
        continue
    BBOX[r] = (pct(v['xs'], 0.03), pct(v['ys'], 0.03), pct(v['xs'], 0.97), pct(v['ys'], 0.97))

doors = []
groups = {}
for a in d:
    lab = a['label']
    m = re.match(r'Дверь_(\w+?)_(\w+?)(_2)?_наличник_', lab)
    if m:
        groups.setdefault((m.group(1), m.group(2), m.group(3) or ''), []).append(a['loc'])
for (room, side, n), locs in groups.items():
    xs = [l[0] for l in locs]; ys = [l[1] for l in locs]
    along_x = (max(xs) - min(xs)) > (max(ys) - min(ys))
    doors.append({'room': room, 'cx': (min(xs) + max(xs)) / 2, 'cy': (min(ys) + max(ys)) / 2, 'along_x': along_x})

# ---------- cleanup ----------
removed = 0
for wp in walls:
    tag = wp[7]
    labs = []
    for si in range(4):
        labs += [f"АТ_{tag}_Ярус_{si}_{ti}" for ti in range(3)]
        labs += [f"АМ_{tag}_Труба_{si}_{ti}" for ti in range(3)]
        labs += [f"АТ_{tag}_Кабель_{si}", f"АМ_{tag}_Кабель_{si}"]
        labs += [f"АТ_{tag}_Стояк_{si}_{e}" for e in ('a', 'b')]
        labs += [f"АМ_{tag}_Стояк_{si}_{e}" for e in ('a', 'b')]
        for e in (0, 1):
            labs += [f"АТ_{tag}_Отвод_{si}_{e}_{ti}" for ti in range(3)]
            labs += [f"АМ_{tag}_Отвод_{si}_{e}_{ti}" for ti in range(3)]
        for ab in ('a', 'b'):
            labs += [f"АТ_{tag}_Узел_{si}_{ab}_{ti}" for ti in range(3)]
            labs += [f"АМ_{tag}_Узел_{si}_{ab}_{ti}" for ti in range(3)]
    for lab in labs:
        for ref in find(lab):
            call("remove_from_scene", {"actor": ref})
            removed += 1
for lab in ("ТЕСТ_труба_гориз", "ТЕСТ_труба_верт", "ТЕСТ_отвод", "ТЕСТ_кабель", "ДИАГ_"):
    for ref in find(lab):
        call("remove_from_scene", {"actor": ref})
        removed += 1
print(f"удалено старых АТ_/АМ_/ТЕСТ_/ДИАГ_: {removed}")

# ---------- spawn helpers ----------
def spawn(label, target, axis, s_len, s_diam, folder, asset):
    """Прямой участок: масштаб (s_len, s_diam, s_diam), ось длины — локальный X."""
    rot = ROTS[axis]
    half = PIPE_HALF * s_len
    p = pivot_for_axis(axis, half, target)
    r = call("add_to_scene_from_asset", {
        "asset_path": asset, "name": label,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": s_len, "y": s_diam, "z": s_diam}}})["returnValue"]
    call("set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})

def spawn_cable(label, target, axis, s_len, folder):
    rot = ROTS[axis]
    half = CAB_HALF * s_len
    p = pivot_for_axis(axis, half, target)
    r = call("add_to_scene_from_asset", {
        "asset_path": A_CABLE, "name": label,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": s_len, "y": 1, "z": 1}}})["returnValue"]
    call("set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})

def spawn_elbow(label, target, axis, s_e, folder):
    rot = ROTS[axis]
    half = -ELBOW_CX * s_e  # = +53.4*s_e
    p = pivot_for_axis(axis, half, target)
    r = call("add_to_scene_from_asset", {
        "asset_path": A_ELBOW, "name": label,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": s_e, "y": s_e, "z": s_e}}})["returnValue"]
    call("set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})

def spawn_tee(label, target, axis, s_t, folder):
    rot = ROTS[axis]
    cx, cy, cz = (v * s_t for v in TEE_C)
    if axis == 'Y':   # yaw 90: local (x,y,z) -> world (-y, x, z)
        off = (-cy, cx, cz)
    else:             # 'X': тождественно
        off = (cx, cy, cz)
    p = (target[0] - off[0], target[1] - off[1], target[2] - off[2])
    r = call("add_to_scene_from_asset", {
        "asset_path": A_TEE, "name": label,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": s_t, "y": s_t, "z": s_t}}})["returnValue"]
    call("set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})

spawned = 0
for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if tag not in FLOORS:
        print(f"пропуск {tag} (нет в FLOORS)")
        continue
    floor = FLOORS[tag]
    bb = BBOX.get(room)
    if bb:
        lo = bb[1] if axis == 'y' else bb[0]
        hi = bb[3] if axis == 'y' else bb[2]
        a0 = max(a0, lo + 45)
        a1 = min(a1, hi - 45)
    if a1 - a0 < 150:
        print(f"пропуск {tag}: короткий сегмент")
        continue
    off = fixed + (1 if inward > 0 else -1) * (diam * 50 + 35)
    cuts = []
    for dr in doors:
        if abs((dr['cy'] if axis == 'y' else dr['cx']) - fixed) < 80:
            dc = dr['cx'] if axis == 'y' else dr['cy']
            cuts.append((dc - DOOR_MARGIN, dc + DOOR_MARGIN))
    segs = [(a0, a1)]
    for c0, c1 in sorted(cuts):
        new = []
        for s0, s1 in segs:
            if c1 <= s0 or c0 >= s1:
                new.append((s0, s1))
            else:
                if c0 - s0 > 60:
                    new.append((s0, c0))
                if s1 - c1 > 60:
                    new.append((c1, s1))
        segs = new
    ax = 'Y' if axis == 'y' else 'X'
    diam_cm = diam * 100
    s_diam = round(diam_cm / PIPE_D0, 3)
    z0, z1 = floor + TIERS[0] * 100, floor + TIERS[-1] * 100
    folder = f"ArtPipes/{room}"
    first = True
    for si, (s0, s1) in enumerate(segs):
        Lseg = s1 - s0
        midseg = (s0 + s1) / 2
        tgt = (off, midseg) if axis == 'y' else (midseg, off)
        s_len = round(Lseg / PIPE_L0, 3)
        for ti, tz in enumerate(TIERS):
            spawn(f"АМ_{tag}_Труба_{si}_{ti}", (tgt[0], tgt[1], floor + tz * 100),
                  ax, s_len, s_diam, folder, A_PIPE)
            spawned += 1
        cab = list(tgt)
        if axis == 'y':
            cab[0] += 14 if inward > 0 else -14
        else:
            cab[1] += 14 if inward > 0 else -14
        spawn_cable(f"АМ_{tag}_Кабель_{si}", (cab[0], cab[1], floor + CABLE_Z * 100),
                    ax, round(Lseg / CAB_L0, 3), folder)
        spawned += 1
        s_e = round(diam_cm / PIPE_D0, 3)
        for ei, e in enumerate((s0, s1)):
            t = (off, e) if axis == 'y' else (e, off)
            for ti, tz in enumerate(TIERS):
                spawn_elbow(f"АМ_{tag}_Отвод_{si}_{ei}_{ti}", (t[0], t[1], floor + tz * 100),
                            ax, s_e, folder)
                spawned += 1
        if first:
            ends = [s0] + ([s1] if si == len(segs) - 1 else [])
        else:
            ends = [s1] if si == len(segs) - 1 else []
        first = False
        s_riser = round((z1 - z0) / PIPE_L0, 3)
        s_tee = round(diam_cm * 1.2 / TEE_MAX, 3)
        for e in ends:
            near_door = any(abs(e - ((dr['cx'] if axis == 'y' else dr['cy']))) < 130 and
                            abs((dr['cy'] if axis == 'y' else dr['cx']) - fixed) < 80
                            for dr in doors)
            if near_door:
                e = e + (RISER_DOOR_CLEAR if e == s0 else -RISER_DOOR_CLEAR)
            t = (off, e) if axis == 'y' else (e, off)
            ab = 'a' if e == s0 else 'b'
            spawn(f"АМ_{tag}_Стояк_{si}_{ab}", (t[0], t[1], (z0 + z1) / 2),
                  'Z', s_riser, s_diam, folder, A_PIPE)
            spawned += 1
            for ti, tz in enumerate(TIERS):
                spawn_tee(f"АМ_{tag}_Узел_{si}_{ab}_{ti}", (t[0], t[1], floor + tz * 100),
                          ax, s_tee, folder)
                spawned += 1
    print(f"{tag}: пол {floor:.0f}, сегментов {len(segs)}")

print(f"создано моделей: {spawned}")
