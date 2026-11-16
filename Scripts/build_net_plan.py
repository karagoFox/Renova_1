# -*- coding: utf-8 -*-
"""План спавна потолочной сети из ceiling_network_draft.json.
Квантование 100 см, слияние коллинеарных, трубы pipe02 (порезка 800 см),
изломы — pipe04 (ротаторы владельца), спуски — pipe06 + вертикаль pipe02."""
import json

PIPE_L0, PIPE_D0, PIPE_HALF = 1407.3, 49.6, 703.65
# BUG-2026-11-15: в pipe_ops pivot для сегментов с travel -X/-Y ставился не на тот
# конец (геометрия pipe02 занимает [pivot-L, pivot]) — 11 кусков ушли в зеркало,
# исправлено вживую перестановкой pivot. При регенерации: pivot = дальний по ходу конец.
TEE_CX, TEE_H = 31.0, 71.9
ELBOW_CX = 42.7
ENTRY = 4.0
Z_TRUNK = 445.0
BUNDLE_OFF = 45.0       # смещение параллельной Ø25 в пучке
SEG_MAX = 800.0

DRAFT = json.load(open('Scripts/ceiling_network_draft.json', encoding='utf-8'))
ROUTES = {r['name']: r for r in DRAFT['routes']}

def quantize(pts, step=100):
    out = []
    for x, y in pts:
        q = (round(x / step) * step, round(y / step) * step)
        if not out or q != out[-1]:
            out.append(q)
    return out

def simplify(pts):
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        ax, ay = pts[i][0] - out[-1][0], pts[i][1] - out[-1][1]
        bx, by = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        if (ax, ay) != (0, 0) and (bx, by) != (0, 0) and \
           (ax * by - ay * bx) != 0:          # не коллинеарны
            out.append(pts[i])
    out.append(pts[-1])
    return out

def dirs(p0, p1):
    """Ось и знак направления от p0 к p1 (только ортогональные)."""
    if p1[0] != p0[0]:
        return ('X', 1 if p1[0] > p0[0] else -1)
    return ('Y', 1 if p1[1] > p0[1] else -1)

def rot_for_axis(axis, sign):
    return (0, 0, 0) if axis == 'X' else (0, 90, 0)

def pipe_ops(name, p0, p1, z, D):
    """Порезка сегмента на pipe02. pivot = target + половина длины."""
    axis, sgn = dirs(p0, p1)
    L = abs(p1[0] - p0[0]) if axis == 'X' else abs(p1[1] - p0[1])
    ops = []
    n = max(1, int(L / SEG_MAX + 0.999))
    seg = L / n
    s_len = round(seg / PIPE_L0, 3)
    s_diam = round(D / PIPE_D0, 3)
    half = PIPE_HALF * s_len
    for i in range(n):
        a = i * seg
        mid = a + seg / 2
        tx = p0[0] + (mid if axis == 'X' else 0) * sgn
        ty = p0[1] + (mid if axis == 'Y' else 0) * sgn
        pivot = (tx + half * sgn if axis == 'X' else tx,
                 ty + half * sgn if axis == 'Y' else ty,
                 z)
        ops.append({'kind': 'pipe', 'name': f'{name}_Т{i}', 'pivot': [round(v, 1) for v in pivot],
                    'rot': list(rot_for_axis(axis, sgn)),
                    'scale': [s_len, s_diam, s_diam]})
    return ops, L

def elbow_ops(name, bend, legA, legB, D):
    """pipe04 в изломе. legA/legB — направления ОТ излома К соседям ('N','S','E','W')."""
    pair = frozenset((legA, legB))
    rot = {frozenset(('N', 'W')): (0, 0, 90),
           frozenset(('N', 'E')): (0, 90, -90),
           frozenset(('S', 'W')): (0, 180, 90),
           frozenset(('S', 'E')): (0, -90, 90)}[pair]
    s_fit = round(D / 40.0, 3)
    c = ELBOW_CX * s_fit
    # центр геометрии после ротатора лежит вдоль мировой оси, зависящей от yaw-части
    if rot == (0, 0, 90):      # центр +X
        pivot = [bend[0] - c, bend[1], Z_TRUNK]
    elif rot == (0, 90, -90):  # +Y
        pivot = [bend[0], bend[1] - c, Z_TRUNK]
    elif rot == (0, 180, 90):  # -X
        pivot = [bend[0] + c, bend[1], Z_TRUNK]
    else:                      # (0,-90,90) -Y
        pivot = [bend[0], bend[1] + c, Z_TRUNK]
    return {'kind': 'elbow', 'name': name, 'pivot': [round(v, 1) for v in pivot],
            'rot': list(rot), 'scale': [s_fit, s_fit, s_fit]}

def tee_ops(name, at, axis, D):
    s_fit = round(D / 40.0, 3)
    c = TEE_CX * s_fit
    if axis == 'X':
        pivot = [at[0] - c, at[1], Z_TRUNK]
        rot = (0, 0, 0)
    else:
        pivot = [at[0], at[1] - c, Z_TRUNK]
        rot = (0, 90, 0)
    return {'kind': 'tee', 'name': name, 'pivot': [round(v, 1) for v in pivot],
            'rot': list(rot), 'scale': [s_fit, s_fit, s_fit]}

def drop_ops(name, at, D, z_top, z_bot):
    L = z_top - z_bot
    s_len = round(L / PIPE_L0, 3)
    s_diam = round(D / PIPE_D0, 3)
    half = PIPE_HALF * s_len
    return {'kind': 'pipe', 'name': name, 'pivot': [at[0], at[1], round(z_top - half, 1)],
            'rot': [90, 0, 0], 'scale': [s_len, s_diam, s_diam]}

def offset_pt(p0, p1, d):
    """Смещение точки перпендикулярно направлению p0->p1 вправо."""
    axis, sgn = dirs(p0, p1)
    if axis == 'X':
        return (p0[0], p0[1] - d * sgn)
    return (p0[0] + d * sgn, p0[1])

ops = []
drops = []   # (точка, ось trunk, имя)

for rname, r in ROUTES.items():
    pts = simplify(quantize(r['pts']))
    total = sum(abs(pts[i+1][0]-pts[i][0]) + abs(pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1))
    if total < 300:
        print('skip short route:', rname, total)
        continue
    D = r['diam']
    # сегменты
    for i in range(len(pts) - 1):
        segs, L = pipe_ops(f'АМ_Сеть_{rname}', pts[i], pts[i + 1], Z_TRUNK, D)
        ops.extend(segs)
    # изломы
    for i in range(1, len(pts) - 1):
        ax, asg = dirs(pts[i - 1], pts[i])
        bx, bsg = dirs(pts[i], pts[i + 1])
        DA = ('E' if asg > 0 else 'W') if ax == 'X' else ('N' if asg > 0 else 'S')
        DB = ('E' if bsg > 0 else 'W') if bx == 'X' else ('N' if bsg > 0 else 'S')
        # направления ОТ излома: против хода входа, по ходу выхода
        opp = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
        ops.append(elbow_ops(f'АМ_Сеть_{rname}_Излом_{i}', pts[i], opp[DA], DB, D))
    # пучок: параллельная Ø25 — miter-join смещение ломаной (пересечение смещённых линий)
    if D == 40:
        def left_normal(p0, p1):
            ax_, sg = dirs(p0, p1)
            return (0, BUNDLE_OFF * sg) if ax_ == 'X' else (-BUNDLE_OFF * sg, 0)
        bpts = [ (pts[0][0] + left_normal(pts[0], pts[1])[0],
                   pts[0][1] + left_normal(pts[0], pts[1])[1]) ]
        for i in range(1, len(pts) - 1):
            n_in = left_normal(pts[i - 1], pts[i])
            n_out = left_normal(pts[i], pts[i + 1])
            bpts.append((pts[i][0] + n_in[0] + n_out[0], pts[i][1] + n_in[1] + n_out[1]))
        n_last = left_normal(pts[-2], pts[-1])
        bpts.append((pts[-1][0] + n_last[0], pts[-1][1] + n_last[1]))
        for i in range(len(bpts) - 1):
            segs, _ = pipe_ops(f'АМ_Сеть_{rname}_П', bpts[i], bpts[i + 1], Z_TRUNK, 25)
            ops.extend(segs)
        for i in range(1, len(bpts) - 1):
            ax, asg = dirs(bpts[i - 1], bpts[i])
            bx, bsg = dirs(bpts[i], bpts[i + 1])
            DA = ('E' if asg > 0 else 'W') if ax == 'X' else ('N' if asg > 0 else 'S')
            DB = ('E' if bsg > 0 else 'W') if bx == 'X' else ('N' if bsg > 0 else 'S')
            opp = {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}
            ops.append(elbow_ops(f'АМ_Сеть_{rname}_П_Излом_{i}', bpts[i], opp[DA], DB, 25))

# --- спуски и тройники ---
# M1 пересекает южную кромку отстойника в (1825, 625): тройник + спуск
ops.append(tee_ops('АМ_Сеть_M1_Тройник_Ю', (1825, 625), 'Y', 40))
ops.append(drop_ops('АМ_Сеть_M1_Спуск_Ю', (1825, 625), 25, 445 - TEE_H / 2, 160))
# M4 заканчивается у северной кромки (2525, 2825): спуск (конец трассы)
ops.append(drop_ops('АМ_Сеть_M4_Спуск_С', (2525, 2825), 25, 445, 160))
# M4 начало: спуск в насосную
ops.append(drop_ops('АМ_Сеть_M4_Спуск_Нач', (2675, 3575), 25, 445, 250))
# M2 у насоса К08 (конечная точка): спуск
end2 = simplify(quantize(ROUTES['M2_r10_r8pump']['pts']))[-1]
ops.append(drop_ops('АМ_Сеть_M2_Спуск_R8', end2, 25, 445, 160))
# M1 начало: вертикальный стояк вверх к шахте
ops.append(drop_ops('АМ_Сеть_M1_Стояк_Шахта', simplify(quantize(ROUTES['M1_shaft_r10']['pts']))[0], 40, 650, 445))
# M1 конец в насосной: спуск вниз
ops.append(drop_ops('АМ_Сеть_M1_Спуск_R10', simplify(quantize(ROUTES['M1_shaft_r10']['pts']))[-1], 40, 445, 250))

json.dump(ops, open('Scripts/net_plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(o['kind'] for o in ops))
print('total ops:', len(ops))
for o in ops:
    print(o['kind'], o['name'], o['pivot'], o['rot'], o['scale'])
