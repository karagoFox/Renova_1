# -*- coding: utf-8 -*-
"""Проект потолочной трубной сети −4 этажа: A* по свободному пространству.
Трюки: стены expandid'ны на радиус+зазор, двери/шахта — keep-out, последовательная
маршрутизация с резервированием ячеек (магистраль первой), два яруса (z 445/465)."""
import json
import heapq

B = json.load(open('Scripts/level_dump_full_2026-11-15_after_pipes_fix.json', encoding='utf-8'))['actors']

def rect(x):
    lx, ly, lz = x['loc']
    sx, sy, sz = [v * 100 for v in x['scale']]
    yaw = x['rot'][1] % 180
    if abs(yaw - 90) < 1:
        sx, sy = sy, sx
    return (lx - sx / 2, ly - sy / 2, lx + sx / 2, ly + sy / 2, lz - sz / 2, lz + sz / 2)

# ---------- стены −4 ----------
walls = []
for x in B:
    if x['folder'].startswith(('Structures_M', 'Blockout_M')):
        continue
    lbl = x['label']
    ok = (x['folder'] == 'Structures' and x['class'] == 'StaticMeshActor') or lbl.startswith('LevelBorder')
    if not ok:
        continue
    r = rect(x)
    if r[5] < 200 or r[4] > 550:      # высота: пересекает 200..550
        continue
    if (r[5] - r[4]) < 150:           # настоящие стены (не плиты потолка/пола)
        continue
    if (r[3] - r[1]) < 150 and (r[2] - r[0]) < 150:
        continue                       # колонны
    walls.append(r)
print('walls:', len(walls))

# ---------- двери (рабочие BP) — keep-out ----------
doors = []
for x in B:
    if x['label'].startswith('Дверь_') and x['label'].endswith('_BP'):
        doors.append((x['label'], x['loc'][0], x['loc'][1]))

# ---------- шахта ----------
sh = [x for x in B if x['label'] == 'К02_Шахта'][0]
sr = rect(sh)

# ---------- вода (бассейны) — терминалы у кромок ----------
pools = []
for x in B:
    if x['label'] in ('К06_Вода', 'К08_Вода', 'К11_Вода', 'К12_Вода'):
        pools.append((x['label'], rect(x)))

# ---------- сетка ----------
X0, X1, Y0, Y1 = -1600, 5600, -900, 7100
CELL = 50
NX = (X1 - X0) // CELL
NY = (Y1 - Y0) // CELL

def cell_of(x, y):
    return int((x - X0) // CELL), int((y - Y0) // CELL)

def center(cx, cy):
    return X0 + (cx + 0.5) * CELL, Y0 + (cy + 0.5) * CELL

def build_block(expand):
    blk = [[False] * NX for _ in range(NY)]
    for (x0, y0, x1, y1, z0, z1) in walls:
        cx0, cy0 = cell_of(x0 - expand, y0 - expand)
        cx1, cy1 = cell_of(x1 + expand, y1 + expand)
        for cy in range(max(0, cy0), min(NY - 1, cy1) + 1):
            row = blk[cy]
            for cx in range(max(0, cx0), min(NX - 1, cx1) + 1):
                row[cx] = True
    return blk

# ---------- узлы ----------
NODES = {
    'shaft':   (1835, 450),    # южнее шахты
    'r3':      (3055, 700),    # резервуар сточных вод
    'r6m':     (1860, 1625),   # центр отстойника (пересечение над водой)
    'r6n':     (2400, 2800),   # северная кромка отстойника (спуск)
    'r6s':     (1860, 600),    # южная кромка отстойника (спуск)
    'r10':     (2650, 3400),   # насосная
    'r8pump':  (4165, 4900),   # дренажный канал: терминал у насоса К08
}

# keep-out шахты (+1 м)
def add_keepout(blk, r, margin):
    cx0, cy0 = cell_of(r[0] - margin, r[1] - margin)
    cx1, cy1 = cell_of(r[2] + margin, r[3] + margin)
    for cy in range(max(0, cy0), min(NY - 1, cy1) + 1):
        for cx in range(max(0, cx0), min(NX - 1, cx1) + 1):
            blk[cy][cx] = True

R60 = 30   # радиус Ø60
R40 = 20
R25 = 12

reserved = []   # заблокированные ячейки (воспроизводятся в каждой сетке)

def grid_for(R):
    g = build_block(R + 12)                 # стены + рабочий зазор
    for (lbl, dx, dy) in doors:
        m = 140 + R                        # двери: кулдаун 1.4 м от BP
        add_keepout(g, (dx - m, dy - m, dx + m, dy + m, 0, 0), 0)
    add_keepout(g, sr, 100 + R)            # шахта: +1 м от кромки
    for (cx, cy) in reserved:
        g[cy][cx] = True
    return g

def snap(blk, x, y, max_r=14):
    cx, cy = cell_of(x, y)
    if not blk[cy][cx]:
        return (cx, cy)
    for rad in range(1, max_r + 1):
        best = None
        bestd = 1e9
        for ax in range(cx - rad, cx + rad + 1):
            for ay in (cy - rad, cy + rad):
                if 0 <= ax < NX and 0 <= ay < NY and not blk[ay][ax]:
                    d = abs(ax - cx) + abs(ay - cy)
                    if d < bestd:
                        best, bestd = (ax, ay), d
        for ay in range(cy - rad + 1, cy + rad):
            for ax in (cx - rad, cx + rad):
                if 0 <= ax < NX and 0 <= ay < NY and not blk[ay][ax]:
                    d = abs(ax - cx) + abs(ay - cy)
                    if d < bestd:
                        best, bestd = (ax, ay), d
        if best:
            return best
    return None

def astar(blk, start, goal):
    s = snap(blk, *start)
    g = snap(blk, *goal)
    if s is None or g is None:
        return None
    sx, sy = s
    gx, gy = g
    openq = [(0, 0, sx, sy, None)]
    g = {(sx, sy): 0}
    prev = {}
    while openq:
        f, turns, cx, cy, d0 = heapq.heappop(openq)
        if (cx, cy) == (gx, gy):
            path = []
            cur = (cx, cy)
            while cur in prev:
                path.append(cur)
                cur = prev[cur]
            path.append((sx, sy))
            return path[::-1]
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx_, ny_ = cx + ddx, cy + ddy
            if not (0 <= nx_ < NX and 0 <= ny_ < NY) or blk[ny_][nx_]:
                continue
            d1 = (ddx, ddy)
            nt = turns + (1 if d0 is not None and d1 != d0 else 0)
            ng = g[(cx, cy)] + 1 + (2.5 if d0 is not None and d1 != d0 else 0)
            if ng < g.get((nx_, ny_), 1e9):
                g[(nx_, ny_)] = ng
                prev[(nx_, ny_)] = (cx, cy)
                h = abs(nx_ - gx) + abs(ny_ - gy)
                near_wall = 0
                for ax in (-1, 0, 1):
                    for ay in (-1, 0, 1):
                        xx, yy = nx_ + ax, ny_ + ay
                        if 0 <= xx < NX and 0 <= yy < NY and blk[yy][xx]:
                            near_wall = 1
                            break
                heapq.heappush(openq, (ng + h + 0.3 * near_wall, nt, nx_, ny_, d1))
    return None

def reserve(blk, path, radius_cells):
    for (cx, cy) in path:
        for ax in range(-radius_cells, radius_cells + 1):
            for ay in range(-radius_cells, radius_cells + 1):
                xx, yy = cx + ax, cy + ay
                if 0 <= xx < NX and 0 <= yy < NY:
                    blk[yy][xx] = True

def simplify(path):
    if len(path) < 3:
        return path
    out = [path[0]]
    d0 = (path[1][0] - path[0][0], path[1][1] - path[0][1])
    for i in range(1, len(path) - 1):
        d1 = (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])
        if d1 != d0:
            out.append(path[i])
            d0 = d1
    out.append(path[-1])
    return out

# ---------- маршруты: (имя, от, до, диаметр) ----------
# Tолько связный регион (без пересечения дверных проёмов, кулдаун 1.4 м от BP-дверей соблюдён):
# shaft - r6w - r14 - r10 - r8 соединены, R3/R1/R13/R12 изолированы дверями.
ROUTES = [
    ('M1_shaft_r10', 'shaft', 'r10', 40),      # ствол: шахта -> над отстойником -> насосная
    ('M2_r10_r8pump', 'r10', 'r8pump', 40),   # ветвь в дренажный канал к насосу К08
    ('M4_r10_r6n', 'r10', 'r6n', 25),          # спуск у северной кромки отстойника
    ('M5_shaft_r6s', 'shaft', 'r6s', 25),      # спуск у южной кромки отстойника
]

result = []
for name, a, b_, d in ROUTES:
    R = {60: R60, 40: R40, 25: R25}[d]
    grid = grid_for(R)
    p = astar(grid, NODES[a], NODES[b_])
    if p is None:
        print('NO PATH:', name)
        continue
    p = simplify(p)
    pts = [center(cx, cy) for (cx, cy) in p]
    result.append({'name': name, 'diam': d, 'pts': pts})
    dil = 2 if d >= 40 else 1
    for (cx, cy) in p:
        for ax in range(-dil, dil + 1):
            for ay in range(-dil, dil + 1):
                xx, yy = cx + ax, cy + ay
                if 0 <= xx < NX and 0 <= yy < NY:
                    reserved.append((xx, yy))
    print('routed:', name, len(pts), 'points')

json.dump({'nodes': NODES, 'routes': result, 'pools': [(l, r[:4]) for l, r in pools],
           'walls': [w[:4] for w in walls], 'doors': [(l, x, y) for l, x, y in doors]},
          open('Scripts/ceiling_network_draft.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('saved draft')
