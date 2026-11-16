# -*- coding: utf-8 -*-
"""Диагностика труб −4 (ArtPipes, АМ_*) против конфига pipes_m4_v2 и правил навыка.

Сравнивает живой дамп (level_dump_full_2026-11-15.json) с ожидаемой раскладкой
(математика pipes_place.py) и проверяет правила: ориентация, высоты ярусов,
смещение вдоль стены, пересечения с дверьми/шахтой/LevelBorder.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, r"E:\Kimi-projects\daimon-share\daimon\skills\pipe-models-placement\scripts")
import pipes_place as P  # математика навыка (импорт без выполнения main)

ROOT = Path(__file__).parent
DUMP = json.loads((ROOT / "level_dump_full_2026-11-15.json").read_text(encoding="utf-8"))
CFG = json.loads((ROOT / "pipes_m4_v2_config.json").read_text(encoding="utf-8"))
R9 = json.loads((ROOT / "r9_pipes_live.json").read_text(encoding="utf-8"))

ACTORS = DUMP["actors"]
PIPES = [a for a in ACTORS if a["folder"].startswith("ArtPipes")]

def r(a, nd=1):
    return [round(v, nd) for v in a]

def expected_wall_actors(w):
    """Ожидаемые акторы стены по конфигу (метка -> pivot, rot, scale)."""
    axis = w["axis"].upper()
    diam_cm = w["diam"] * 100
    floor = w["floor"]
    off = w["fixed"] + (1 if w["inward"] > 0 else -1) * (diam_cm / 2 + 35)
    s_fit = round(diam_cm / P.FIT_CROSS, 3)
    tag = w["tag"]
    tiers = [floor + t * 100 for t in w["tiers"]]
    exp = {}
    top_i = len(tiers) - 1
    if w.get("auto_top_tier") and top_i > 0:
        below = tiers[top_i - 1]
        elbow_z = below + (P.TEE_H + P.ELBOW_H) / 2 * s_fit
        tiers[top_i] = round(elbow_z + P.ELBOW_OPEN * s_fit, 1)
    for ti, z in enumerate(tiers):
        runs = w.get("tier_runs", {}).get(str(ti), w["runs"])
        for si, (a0, a1) in enumerate(runs):
            L = a1 - a0
            mid = (a0 + a1) / 2
            t_xy = (off, mid) if axis == 'Y' else (mid, off)
            s_len = round(L / P.PIPE_L0, 3)
            s_diam = round(diam_cm / P.PIPE_D0, 3)
            pivot = P.half_offset(axis, P.PIPE_HALF * s_len, (t_xy[0], t_xy[1], z))
            exp[f"{tag}_Труба_{ti}_{si}"] = (pivot, P.ROTS[axis], (s_len, s_diam, s_diam))
    if w.get("cable"):
        for si, (a0, a1) in enumerate(w["runs"]):
            L = a1 - a0
            mid = (a0 + a1) / 2
            c_xy = (off + (14 if w["inward"] > 0 else -14), mid) if axis == 'Y' \
                else (mid, off + (14 if w["inward"] > 0 else -14))
            s_len = round(L / P.CAB_L0, 3)
            pivot = P.half_offset(axis, P.CAB_HALF * s_len, (c_xy[0], c_xy[1], floor + 230))
            exp[f"{tag}_Кабель_{si}"] = (pivot, P.ROTS[axis], (s_len, 1, 1))
    if w.get("fittings", True):
        for ti, z in enumerate(tiers):
            runs = w.get("tier_runs", {}).get(str(ti), w["runs"])
            kind = 'elbow' if ti == top_i else 'tee'
            cx = (P.ELBOW_CX if kind == 'elbow' else P.TEE_CX) * s_fit - P.ENTRY
            z_fit = z - P.ELBOW_OPEN * s_fit if kind == 'elbow' else z
            for si, (a0, a1) in enumerate(runs):
                for side, e in (('lo', a0), ('hi', a1)):
                    yaw = {'X': {'lo': 0, 'hi': 180}, 'Y': {'lo': 90, 'hi': 270}}[axis][side]
                    pos = e - cx if side == 'lo' else e + cx
                    target = (pos, off, z_fit) if axis == 'X' else (off, pos, z_fit)
                    pivot = P.fitting_pivot(axis, yaw, P.ELBOW_CX if kind == 'elbow' else P.TEE_CX, s_fit, target)
                    exp[f"{tag}_Фитинг_{ti}_{side}_{si}"] = (pivot, (0, yaw, 0), (s_fit, s_fit, s_fit))
    return exp

print("=" * 70)
print("1) СВЕРКА С КОНФИГОМ pipes_m4_v2 (стены с runs; R9 — владелец, отдельно)")
print("=" * 70)
problems = []
for w in CFG["walls"]:
    if not w["runs"]:
        continue
    exp = expected_wall_actors(w)
    live = {a["label"]: a for a in PIPES if a["label"].startswith(f"АМ_{w['tag']}_")}
    for lbl, (piv, rot, scl) in exp.items():
        a = live.get("АМ_" + lbl)
        if a is None:
            problems.append(f"{lbl}: ОТСУТСТВУЕТ в уровне")
            continue
        dl = [abs(a["loc"][i] - piv[i]) for i in range(3)]
        dr = [abs(a["rot"][i] - rot[i]) for i in range(3)]
        ds = [abs(a["scale"][i] - scl[i]) for i in range(3)]
        if max(dl) > 2 or max(dr) > 1 or max(ds) > 0.01:
            problems.append(
                f"АМ_{lbl}: Δloc={r(dl)} Δrot={r(dr)} Δscale={r(ds, 3)} | live loc={r(a['loc'])} rot={r(a['rot'])} scale={r(a['scale'], 3)} | ожид pivot={r(piv)} rot={r(rot)} scale={r(scl, 3)}")
    for lbl in live:
        if lbl[3:] not in exp:
            problems.append(f"{lbl}: лишний (нет в конфиге) loc={r(live[lbl]['loc'])}")
for p in problems:
    print(" ", p)
if not problems:
    print("  все стены совпадают с конфигом в допусках")

print()
print("=" * 70)
print("2) R9 (АМ_09_*) — сверка с эталоном владельца r9_pipes_live.json")
print("=" * 70)
r9_live = {a["label"]: a for a in PIPES if a["label"].startswith("АМ_09_")}
r9_base = {a["label"]: a for a in R9}
for lbl, b in r9_base.items():
    a = r9_live.get(lbl)
    if a is None:
        print(f"  {lbl}: УДАЛЁН владельцем после 14.11 (в эталоне был)")
        continue
    dl = [abs(a["loc"][i] - b["loc"][i]) for i in range(3)]
    dr = [abs(a["rot"][i] - b["rot"][i]) for i in range(3)]
    if max(dl) > 2 or max(dr) > 1:
        print(f"  {lbl}: сдвинут Δloc={r(dl)} Δrot={r(dr)}")
for lbl in r9_live:
    if lbl not in r9_base:
        print(f"  {lbl}: новый (не было в эталоне 14.11) loc={r(r9_live[lbl]['loc'])}")
print(f"  итог R9: live={len(r9_live)} эталон={len(r9_base)}")

print()
print("=" * 70)
print("3) ОРИЕНТАЦИЯ ТРУБ (pipe02: вдоль X=(0,0,0), вдоль Y=(0,90,0), верт=(90,0,0))")
print("=" * 70)
bad = 0
for a in PIPES:
    if "_Труба_" not in a["label"] and "_Кабель_" not in a["label"]:
        continue
    rot = a["rot"]
    s = a["scale"]
    # доминантная ось длины по масштабу
    if "_Труба_" in a["label"]:
        dom = max(range(3), key=lambda i: s[i])
        want = {0: (0, 0, 0), 1: (0, 90, 0), 2: (90, 0, 0)}[dom]
        if any(abs(rot[i] - want[i]) > 1 for i in range(3)):
            print(f"  {a['label']}: rot={r(rot)} при доминантной оси {['X','Y','Z'][dom]} (ожид {want}) scale={r(s, 3)}")
            bad += 1
print(f"  труб с неверной ориентацией: {bad}")

print()
print("=" * 70)
print("4) ПЕРЕСЕЧЕНИЯ: дверные BP, шахта лифта, LevelBorder (стены −4)")
print("=" * 70)

def bbox(a):
    cx, cy, cz = a["loc"]
    sx, sy, sz = (v * 50 for v in a["scale"])  # куб 1м базовый — приблизительно!
    return (cx - sx, cy - sy, cz - sz), (cx + sx, cy + sy, cz + sz)

# грубая оценка bbox труб: pipe02 — L вдоль оси после поворота, Ø по двум другим
def pipe_bbox(a):
    L = a["scale"][0] * P.PIPE_L0
    D = a["scale"][1] * P.PIPE_D0
    rot = a["rot"]
    x, y, z = a["loc"]
    # pivot-компенсация: центр = pivot + R·(-703.7*s_len, 0, 0)
    import math
    yaw = math.radians(rot[1])
    pitch = math.radians(rot[0])
    # локальная ось X трубы в мире (yaw вокруг Z, pitch вокруг Y)
    dx = math.cos(yaw) * math.cos(pitch)
    dy = math.sin(yaw) * math.cos(pitch)
    dz = math.sin(pitch)
    s_len = a["scale"][0]
    cx = x - 703.65 * s_len * dx
    cy = y - 703.65 * s_len * dy
    cz = z - 703.65 * s_len * dz
    hx = abs(dx) * L / 2 + (1 - abs(dx)) * D / 2
    hy = abs(dy) * L / 2 + (1 - abs(dy)) * D / 2
    hz = abs(dz) * L / 2 + (1 - abs(dz)) * D / 2
    return (cx - hx, cy - hy, cz - hz), (cx + hx, cy + hy, cz + hz)

def overlap(b1, b2, margin=0):
    (a0, a1) = b1
    (b0, b1x) = b2
    return all(a0[i] - margin < b1x[i] and b0[i] < a1[i] + margin for i in range(3))

doors = [a for a in ACTORS if "Дверь" in a["label"] and a["class"].endswith("_C")]
shaft = [a for a in ACTORS if a["label"] == "К02_Шахта"]
borders = [a for a in ACTORS if a["label"].startswith("LevelBorder") and a["folder"] == "Structures"]
print(f"  дверей BP: {len(doors)}, шахта: {len(shaft)}, LevelBorder: {len(borders)}")

for a in PIPES:
    if "_Труба_" not in a["label"]:
        continue
    pb = pipe_bbox(a)
    for d in doors:
        db = bbox(d)
        if overlap(pb, db, margin=140):
            print(f"  {a['label']}: в 1.4 м от двери {d['label']} (bbox двери грубый!)")
    for s in shaft:
        # шахта: footprint + 1 м, все ярусы
        sx, sy = s["loc"][0], s["loc"][1]
        half = 150 * s["scale"][0] + 100
        if pb[0][0] < sx + half and pb[1][0] > sx - half and pb[0][1] < sy + half and pb[1][1] > sy - half:
            print(f"  {a['label']}: пересекает footprint шахты+1м (x {r(pb[0])}..{r(pb[1])} vs шахта {r(s['loc'])})")

print()
print("5) ВЫСОТЫ ЯРУСОВ (z труб против floor+tiers конфига)")
print("-" * 70)
by_wall = {}
for a in PIPES:
    m = re.match(r"АМ_(\d+)_(\d+)_Труба_(\d+)_", a["label"])
    if m:
        by_wall.setdefault((m.group(1), m.group(2)), {}).setdefault(int(m.group(3)), []).append(a["loc"][2])
for w in CFG["walls"]:
    if not w["runs"]:
        continue
    key = tuple(w["tag"].split("_"))
    zs = by_wall.get(key, {})
    exp = [w["floor"] + t * 100 for t in w["tiers"]]
    got = [round(sum(v) / len(v), 1) for _, v in sorted(zs.items())]
    flag = "" if len(got) == len(exp) and all(abs(g - e) < 5 for g, e in zip(got, exp)) else "  <-- расхождение"
    print(f"  {w['tag']}: ярусы live z={got} ожид (конфиг)={exp}{flag}")
