# Генератор плотного меша Boolean_8BCE48B9 (плита с круглым отстойником)
# v4: единая полярная топология — все кольца сварены, без Т-стыков и щелей.
#     Профиль сечения: дно -> внутр. стенка -> полка -> внеш. стенка -> верх плиты.
#     Южный сектор: лоток (z=100) с проёмом в стенке, бермы (z=150).
import math, os

CX, CY = 155.0, 17.0          # центр чаши
R_IN = 646.0                  # радиус дна / внутр. стенки
R_OUT = 796.0                 # внешний радиус (борт)
Z_FLOOR = -170.0              # дно чаши
Z_LEDGE = 0.0                 # полка
Z_RIM = 200.0                 # верх плиты
Z_BOT = -200.0                # низ плиты
HX, HY = 1500.0, 1000.0       # половина габаритов плиты
CH_X0, CH_X1 = 25.0, 275.0    # лоток (проём)
CH_Z = 100.0                  # дно лотка
BM_X0, BM_X1 = -75.0, 350.0   # зона лоток+бермы на южной кромке
BM_Z = 150.0                  # верх берм

SEG = 144                     # угловых сегментов (шаг 2.5 град)
N_BOT = 17                    # колец дна
N_TOP = 20                    # колец морфа от борта к кромке плиты

V, VT, F = [], [], []         # F: [(expected, [(vi,ti), ...])]
MIRROR_Y = True               # OBJ-импорт UE зеркалит Y — компенсируем

def v(x, y, z):
    if MIRROR_Y:
        y = -y
    V.append((x, y, z)); return len(V)
def vt(u, vv):
    VT.append((u, vv)); return len(VT)
def face(verts_uvs, expected):
    # квады сразу режем на треугольники: у скошенных стыков секторов
    # нормаль квада неоднозначна, у треугольника — всегда корректна
    if len(verts_uvs) == 4:
        F.append([[verts_uvs[0], verts_uvs[1], verts_uvs[2]], expected])
        F.append([[verts_uvs[0], verts_uvs[2], verts_uvs[3]], expected])
    else:
        F.append([verts_uvs, expected])

def fix_normals():
    nflip = 0
    for f in F:
        idx = [p[0] for p in f[0]]
        pts = [V[i - 1] for i in idx]
        n = (0.0, 0.0, 0.0)  # Newell
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            n = (n[0] + (p[1] - q[1]) * (p[2] + q[2]),
                 n[1] + (p[2] - q[2]) * (p[0] + q[0]),
                 n[2] + (p[0] - q[0]) * (p[1] + q[1]))
        e = f[1]
        if callable(e):
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            e = e(cx, cy)
        if n[0] * e[0] + n[1] * e[1] + n[2] * e[2] < 0:
            f[0] = list(reversed(f[0]))
            nflip += 1
    return nflip

UP = (0, 0, 1)
DOWN = (0, 0, -1)
def radial(cx, cy, sign):
    dx, dy = cx - CX, cy - CY
    l = math.hypot(dx, dy) or 1.0
    return (sign * dx / l, sign * dy / l, 0)
def inward(cx, cy):  return radial(cx, cy, -1)
def outward(cx, cy): return radial(cx, cy, 1)

# ---------- геометрия секторов ----------
def boundary(theta):
    """расстояние от центра до прямоугольной кромки плиты по лучу theta"""
    dx, dy = math.cos(theta), math.sin(theta)
    ts = []
    if dx > 1e-9: ts.append((HX - CX) / dx)
    if dx < -1e-9: ts.append((-HX - CX) / dx)
    if dy > 1e-9: ts.append((HY - CY) / dy)
    if dy < -1e-9: ts.append((-HY - CY) / dy)
    return min(t for t in ts if t > 0)

def sector(theta):
    """'rim' | 'berm' | 'chute' — по выходу луча через южную кромку"""
    dx, dy = math.cos(theta), math.sin(theta)
    if dy >= -1e-9:
        return 'rim'
    R = boundary(theta)
    # выходит ли луч именно через южную кромку?
    if abs(CY + R * dy - (-HY)) > 1e-6:
        return 'rim'
    x = CX + R * dx
    if CH_X0 <= x <= CH_X1:
        return 'chute'
    if BM_X0 <= x <= BM_X1:
        return 'berm'
    return 'rim'

LVL = {'rim': Z_RIM, 'berm': BM_Z, 'chute': CH_Z}

# ---------- построение станций профиля ----------
# станция = функция от theta -> (r, x, y, z); xy для морф-колец зависят от луча
TH = [2.0 * math.pi * k / SEG for k in range(SEG)]

def ring_point(theta, kind, r=None, z=None, t=None):
    """kind: 'polar' (r,z) или 'morph' (t от борта к кромке)"""
    sec = sector(theta)
    lvl = LVL[sec]
    dx, dy = math.cos(theta), math.sin(theta)
    if kind == 'polar':
        return (CX + r * dx, CY + r * dy, z)
    R = boundary(theta)
    x0, y0 = CX + R_OUT * dx, CY + R_OUT * dy
    x1, y1 = CX + R * dx, CY + R * dy
    return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, lvl)

# список станций: (tag, params)
# tag: 'floor' (z=Z_FLOOR), 'wall_in', 'shelf', 'wall_out', 'drop', 'morph'
bot_rs = [20.0 + (R_IN - 20.0) * i / (N_BOT - 1) for i in range(N_BOT)]
STATIONS = [('floor', r, Z_FLOOR) for r in bot_rs]
STATIONS += [('wall_in', R_IN, -85.0), ('wall_in', R_IN, Z_LEDGE)]
STATIONS += [('shelf', (R_IN + R_OUT) / 2, Z_LEDGE), ('shelf', R_OUT, Z_LEDGE)]
# внешняя стенка: chute — только до CH_Z; berm/rim — до Z_RIM
def wall_out_mid(theta): return 50.0 if sector(theta) == 'chute' else 100.0
def wall_out_top(theta): return CH_Z if sector(theta) == 'chute' else Z_RIM
def drop_lvl(theta):   return LVL[sector(theta)]
STATIONS += [('wall_out', wall_out_mid), ('wall_out', wall_out_top), ('drop', drop_lvl)]
STATIONS += [('morph', (i + 1) / N_TOP) for i in range(N_TOP)]

# ---------- генерация вершин колец ----------
rings = []
for st in STATIONS:
    tag = st[0]
    ring = []
    for theta in TH:
        if tag == 'morph':
            x, y, z = ring_point(theta, 'morph', t=st[1])
        elif tag == 'wall_out':
            x, y, z = ring_point(theta, 'polar', r=R_OUT, z=st[1](theta))
        elif tag == 'drop':
            x, y, z = ring_point(theta, 'polar', r=R_OUT + 0.5, z=st[1](theta))
        else:
            x, y, z = ring_point(theta, 'polar', r=st[1], z=st[2])
        ring.append(v(x, y, z))
    rings.append(ring)

# центр дна
c0 = v(CX, CY, Z_FLOOR)

# ---------- грани ----------
def planar_uv(x, y):
    return (x / 200.0, y / 200.0)

def strip(r0, r1, expected, uv_mode, st0, st1):
    """кольцевая лента между станциями st0 и st1. uv_mode: 'planar'|'wall'"""
    for k in range(SEG):
        k1 = (k + 1) % SEG
        a0, a1 = TH[k], TH[k1]
        if uv_mode == 'planar':
            def uv_of(theta, st, ring_i):
                x, y, _ = ring_point_for_uv(theta, st)
                return planar_uv(x, y)
        else:
            # стенка: u = дуга, v = z
            r_st = st[1] if st[0] in ('wall_in', 'wall_out') else R_OUT
            if st[0] == 'wall_in':
                r_st = R_IN
            def uv_of(theta, st, ring_i):
                z = V[ring_i - 1][2]
                return (theta * r_st / 200.0, z / 200.0)
        va, vb = r0[k], r0[k1]
        vc, vd = r1[k1], r1[k]
        u_a = vt(*uv_of(a0, st0, va)); u_b = vt(*uv_of(a1, st0, vb))
        u_c = vt(*uv_of(a1, st1, vc)); u_d = vt(*uv_of(a0, st1, vd))
        face([(va, u_a), (vb, u_b), (vc, u_c), (vd, u_d)], expected)

def ring_point_for_uv(theta, st):
    tag = st[0]
    if tag == 'morph':
        return ring_point(theta, 'morph', t=st[1])
    if tag == 'wall_out':
        return ring_point(theta, 'polar', r=R_OUT, z=st[1](theta))
    if tag == 'drop':
        return ring_point(theta, 'polar', r=R_OUT + 0.5, z=st[1](theta))
    return ring_point(theta, 'polar', r=st[1], z=st[2])

def strip_expected(st0, st1):
    """ожидаемая нормаль ленты по типам станций"""
    t0, t1 = st0[0], st1[0]
    if t0 == 'wall_in':
        return inward
    if t0 in ('wall_out', 'drop'):
        return outward
    return UP

for s in range(len(STATIONS) - 1):
    st0, st1 = STATIONS[s], STATIONS[s + 1]
    uv_mode = 'wall' if st0[0] in ('wall_in', 'wall_out', 'drop') else 'planar'
    strip(rings[s], rings[s + 1], strip_expected(st0, st1), uv_mode, st0, st1)

# веер центра дна
fir = rings[0]
for k in range(SEG):
    k1 = (k + 1) % SEG
    x0, y0, _ = ring_point_for_uv(TH[k], STATIONS[0])
    x1, y1, _ = ring_point_for_uv(TH[k1], STATIONS[0])
    face([(c0, vt(*planar_uv(CX, CY))),
          (fir[k], vt(*planar_uv(x0, y0))),
          (fir[k1], vt(*planar_uv(x1, y1)))], UP)

# ---------- юбка (бока плиты) и низ — сварены с внешним кольцом ----------
outer = rings[-1]
bot_ring = []
for k, theta in enumerate(TH):
    x, y, _ = V[outer[k] - 1]
    yy = -y if MIRROR_Y else y   # вернуть проектную y
    bot_ring.append(v(x, yy, Z_BOT))
# низ: центр + веер
cb = v(CX, CY, Z_BOT)
for k in range(SEG):
    k1 = (k + 1) % SEG
    face([(cb, 1), (bot_ring[k1], 1), (bot_ring[k], 1)], DOWN)
# юбка: outer (z=ztop(theta)) -> bot_ring (z=Z_BOT)
for k in range(SEG):
    k1 = (k + 1) % SEG
    a0, a1 = TH[k], TH[k1]
    R = boundary((a0 + a1) / 2)
    u0 = (a0 * R) / 200.0
    u1 = (a1 * R) / 200.0
    face([(bot_ring[k], vt(u0, Z_BOT / 200)),
          (bot_ring[k1], vt(u1, Z_BOT / 200)),
          (outer[k1], vt(u1, Z_RIM / 200)),
          (outer[k], vt(u0, Z_RIM / 200))], outward)

# ---------- авто-нормали ----------
flips = fix_normals()

# ---------- запись OBJ ----------
out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "Assets", "Boolean_8BCE48B9_dense.obj")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f:
    f.write("# dense Boolean pool mesh v4, cm, welded polar topology\n")
    for x, y, z in V:
        f.write("v %.3f %.3f %.3f\n" % (x, y, z))
    for u, vv in VT:
        f.write("vt %.5f %.5f\n" % (u, vv))
    f.write("usemtl defaultMat\n")
    for fvs, _ in F:
        f.write("f " + " ".join("%d/%d" % p for p in fvs) + "\n")
print("verts", len(V), "faces", len(F), "normal flips", flips, "->", out)
