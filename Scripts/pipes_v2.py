# -*- coding: utf-8 -*-
"""Трубные системы −4, v2.
Отличия от v1: обрезка трасс по границам комнат (персентили по дампу), отступ от стены
= радиус + 35 см (не в стене), резка по дверным проёмам, стояки в стороне от проёмов,
пол трассируется на обрезанном сегменте. Старые АТ_ удаляются и пересоздаются.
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

def remove(label):
    for ref in find(label):
        call("remove_from_scene", {"actor": ref})

def trace_floor(x, y):
    for z0 in (150.0, 280.0):
        tr = call("trace_world", {"start": {"x": x, "y": y, "z": z0},
                                  "end": {"x": x, "y": y, "z": z0 - 700}})
        dist = tr["returnValue"]
        if dist is not None and dist > 1:
            top = z0 - dist
            if -250 <= top <= 170:
                return top
    return None

CYL = "/Engine/BasicShapes/Cylinder.Cylinder"
SPH = "/Engine/BasicShapes/Sphere.Sphere"
TIERS = [0.5, 1.1, 1.7]
CABLE_Z = 2.3
DOOR_MARGIN = 120.0   # резка проёма, см в обе стороны от центра
RISER_DOOR_CLEAR = 80.0

walls = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))

# границы комнат (персентили 3..97)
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
print("границы:", {k: [round(x) for x in v] for k, v in BBOX.items()})

# двери: группировка наличников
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
print("дверей:", len(doors))

# 1) удаляем все АТ_
removed = 0
for wp in walls:
    tag = wp[7]
    for lab in ([f"АТ_{tag}_Ярус_{i}" for i in range(3)] + [f"АТ_{tag}_Кабель"] +
                [f"АТ_{tag}_Стояк_{e}" for e in (0, 1)] +
                [f"АТ_{tag}_Отвод_{e}_{t}" for e in (0, 1) for t in range(3)]):
        for ref in find(lab):
            call("remove_from_scene", {"actor": ref})
            removed += 1
print(f"удалено старых АТ_: {removed}")

spawned = 0
def spawn(label, x, y, z, rot, scale, folder, asset):
    global spawned
    r = call("add_to_scene_from_asset", {
        "asset_path": asset, "name": label,
        "xform": {"location": {"x": x, "y": y, "z": z},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}},
    })
    ref = r["returnValue"]["refPath"]
    call("set_actor_folder", {"actor": {"refPath": ref}, "folder_path": folder})
    spawned += 1

# 2) пересоздаём
for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if room.startswith('Corridor'):
        print(f"пропуск {tag} (коридор — до уточнения пола)")
        continue
    bb = BBOX.get(room)
    if bb:
        lo = bb[1] if axis == 'y' else bb[0]
        hi = bb[3] if axis == 'y' else bb[2]
        a0 = max(a0, lo + 45)
        a1 = min(a1, hi - 45)
    if a1 - a0 < 150:
        print(f"пропуск {tag}: сегмент слишком короткий после обрезки")
        continue
    mid = (a0 + a1) / 2
    fx, fy = (fixed, mid) if axis == 'y' else (mid, fixed)
    floor = trace_floor(fx, fy)
    if floor is None:
        print(f"пропуск {tag}: пол не найден")
        continue
    # отступ от стены: радиус + 35
    off = fixed + (1 if inward > 0 else -1) * (diam * 50 + 35)
    # резка по дверям
    cuts = []
    for dr in doors:
        if dr['room'] not in room and room not in ('Room_' + dr['room'],):
            pass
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
    z0, z1 = floor + TIERS[0] * 100, floor + TIERS[-1] * 100
    rot_h = [90, 90, 0] if axis == 'y' else [90, 0, 0]
    first = True
    for si, (s0, s1) in enumerate(segs):
        Lseg = s1 - s0
        midseg = (s0 + s1) / 2
        if axis == 'y':
            c = (off, midseg)
        else:
            c = (midseg, off)
        for ti, tz in enumerate(TIERS):
            spawn(f"АТ_{tag}_Ярус_{si}_{ti}", c[0], c[1], floor + tz * 100, rot_h,
                  [diam, diam, Lseg / 100], f"ArtPipes/{room}", CYL)
        cab = list(c)
        if axis == 'y':
            cab[0] += 14 if inward > 0 else -14
        else:
            cab[1] += 14 if inward > 0 else -14
        spawn(f"АТ_{tag}_Кабель_{si}", cab[0], cab[1], floor + CABLE_Z * 100, rot_h,
              [0.08, 0.08, Lseg / 100], f"ArtPipes/{room}", CYL)
        # отводы на концах сегмента
        for ei, e in enumerate((s0, s1)):
            if axis == 'y':
                for ti, tz in enumerate(TIERS):
                    spawn(f"АТ_{tag}_Отвод_{si}_{ei}_{ti}", off, e, floor + tz * 100, [0, 0, 0],
                          [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
            else:
                for ti, tz in enumerate(TIERS):
                    spawn(f"АТ_{tag}_Отвод_{si}_{ei}_{ti}", e, off, floor + tz * 100, [0, 0, 0],
                          [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
        # стояки: только на краях всей трассы и не в дверном проёме
        if first:
            ends = [s0] + ([s1] if si == len(segs) - 1 else [])
        else:
            ends = [s1] if si == len(segs) - 1 else []
        first = False
        for e in ends:
            near_door = any(abs(e - ((dr['cx'] if axis == 'y' else dr['cy']))) < 130 and
                            abs((dr['cy'] if axis == 'y' else dr['cx']) - fixed) < 80
                            for dr in doors)
            if near_door:
                e = e + (RISER_DOOR_CLEAR if e == s0 else -RISER_DOOR_CLEAR)
            if axis == 'y':
                spawn(f"АТ_{tag}_Стояк_{si}_{'a' if e==s0 else 'b'}", off, e, (z0 + z1) / 2, [0, 0, 0],
                      [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", CYL)
                for ti, tz in enumerate(TIERS):
                    spawn(f"АТ_{tag}_Узел_{si}_{'a' if e==s0 else 'b'}_{ti}", off, e, floor + tz * 100, [0, 0, 0],
                          [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
            else:
                spawn(f"АТ_{tag}_Стояк_{si}_{'a' if e==s0 else 'b'}", e, off, (z0 + z1) / 2, [0, 0, 0],
                      [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", CYL)
                for ti, tz in enumerate(TIERS):
                    spawn(f"АТ_{tag}_Узел_{si}_{'a' if e==s0 else 'b'}_{ti}", e, off, floor + tz * 100, [0, 0, 0],
                          [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
    print(f"{tag}: пол {floor:.0f}, сегментов {len(segs)}, отступ {diam*50+35:.0f}")

print(f"создано: {spawned}")
