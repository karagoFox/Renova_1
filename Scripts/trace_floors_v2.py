# -*- coding: utf-8 -*-
"""Трассировка полов для подозрительных трасс v2.
Для каждой стены снимает серию проб по длине линии трубы (после отступа от стены)
и печатает все значения — чтобы выбрать реальный пол, а не мостик/дно чаши.
"""
import json, subprocess, os, re
from collections import Counter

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

SUSPECT = {"01_0", "01_1", "02_0", "02_1", "03_1", "05_0", "11_0", "11_1", "12_0", "12_1"}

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

for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if tag not in SUSPECT:
        continue
    bb = BBOX.get(room)
    if bb:
        lo = bb[1] if axis == 'y' else bb[0]
        hi = bb[3] if axis == 'y' else bb[2]
        a0 = max(a0, lo + 45)
        a1 = min(a1, hi - 45)
    off = fixed + (1 if inward > 0 else -1) * (diam * 50 + 35)
    n = 7
    samples = []
    for i in range(n):
        t = a0 + (a1 - a0) * i / (n - 1)
        x, y = (fixed, t) if axis == 'y' else (t, off)
        samples.append(round(trace_floor(x, y) or -999))
    cnt = Counter(s for s in samples if s != -999)
    print(f"{tag} {room} off={off:.0f} a=[{a0:.0f}..{a1:.0f}]")
    print(f"   samples: {samples}")
    print(f"   mode: {cnt.most_common(3)}")
