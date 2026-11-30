# -*- coding: utf-8 -*-
"""Процедурные модели оборудования -3: насос, фильтр-колонна, клапанная стойка,
теплообменник, компрессор. См, OBJ, пивот снизу (z_min=0), ось вдоль X где логично."""
import math, os

SIDES = 20

def cyl(r, z0, z1, cx=0, cy=0, sides=SIDES, axis='z', cap=True):
    """Цилиндр вдоль axis (z|x|y) с центром (cx,cy) в плоскости сечения."""
    verts, faces = [], []
    for i in range(sides):
        a = 2 * math.pi * i / sides
        ca, sa = math.cos(a), math.sin(a)
        if axis == 'z':
            verts.append((cx + r * ca, cy + r * sa, z0)); verts.append((cx + r * ca, cy + r * sa, z1))
        elif axis == 'x':
            verts.append((z0, cx + r * ca, cy + r * sa)); verts.append((z1, cx + r * ca, cy + r * sa))
        else:
            verts.append((cx + r * sa, z0, cy + r * ca)); verts.append((cx + r * sa, z1, cy + r * ca))
    for i in range(sides):
        a = i * 2; b = ((i + 1) % sides) * 2
        faces.append((a, b, a + 1)); faces.append((b, b + 1, a + 1))
    if cap:
        c0 = len(verts); c1 = len(verts) + 1
        if axis == 'z':
            verts.append((cx, cy, z0)); verts.append((cx, cy, z1))
        elif axis == 'x':
            verts.append((z0, cx, cy)); verts.append((z1, cx, cy))
        else:
            verts.append((cx, z0, cy)); verts.append((cx, z1, cy))
        for i in range(sides):
            a = i * 2; b = ((i + 1) % sides) * 2
            faces.append((c0, b, a)); faces.append((c1, a + 1, b + 1))
    return verts, faces

def box(x0, y0, z0, x1, y1, z1):
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
         (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),
         (1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    return v, f

def torus(R, r, cz, cx=0, cy=0, axis='z', seg=20, sides=10):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides
            rr = R + r * math.cos(b)
            x, y, z = rr * math.cos(a), rr * math.sin(a), r * math.sin(b) + cz
            if axis == 'x':
                verts.append((cz + r * math.sin(b), cx + rr * math.cos(a), cy + rr * math.sin(a)))
            elif axis == 'y':
                verts.append((cx + rr * math.cos(a), cz + r * math.sin(b), cy + rr * math.sin(a)))
            else:
                verts.append((cx + x, cy + y, z))
    for i in range(seg):
        for j in range(sides):
            a = i * sides + j
            b = ((i + 1) % seg) * sides + j
            c = i * sides + (j + 1) % sides
            d = ((i + 1) % seg) * sides + (j + 1) % sides
            faces.append((a, b, c)); faces.append((b, d, c))
    return verts, faces

def lathe(profile, sides=SIDES):
    """Профиль [(r, z)] вращением вокруг Z."""
    verts, faces = [], []
    n = len(profile)
    for i in range(sides):
        a = 2 * math.pi * i / sides
        ca, sa = math.cos(a), math.sin(a)
        for (r, z) in profile:
            verts.append((r * ca, r * sa, z))
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(n - 1):
            a = i * n + j; b = ni * n + j
            faces.append((a, b, a + 1)); faces.append((b, b + 1, a + 1))
    return verts, faces

def merge(parts):
    verts, faces = [], []
    for (vv, ff) in parts:
        off = len(verts)
        verts += vv
        faces += [(a + off, b + off, c + off) for (a, b, c) in ff]
    return verts, faces

def write_obj(path, verts, faces):
    zmin = min(v[2] for v in verts)
    with open(path, 'w', encoding='utf-8') as f:
        f.write("o model\nusemtl defaultMat\n")
        for x, y, z in verts:
            f.write(f"v {x:.4f} {y:.4f} {z - zmin:.4f}\n")
        for i, (x, y, z) in enumerate(verts):
            f.write(f"vt {x/300:.4f} {(z-zmin)/300:.4f}\n")
        for a, b, c in faces:
            f.write(f"f {a+1}/{a+1} {b+1}/{b+1} {c+1}/{c+1}\n")

os.makedirs("Downloads_Fab/industrial_meshes", exist_ok=True)

# --- 1. Насосный агрегат (рамa + улитка + мотор), 2.2 м ---
parts = []
parts.append(box(-20, -45, 0, 220, 45, 18))                     # рама
parts.append(box(0, -38, 18, 30, 38, 26))                       # опора улитки
parts.append(cyl(38, 40, 95, cx=15, cy=0, axis='x'))            # улитка (корпус насоса)
parts.append(cyl(16, 95, 150, cx=15, cy=0, axis='z'))           # напорный патрубок вверх
parts.append(cyl(20, 18, 40, cx=15, cy=0, axis='x'))            # всасывающий патрубок
parts.append(cyl(30, 60, 190, cx=140, cy=0, axis='x'))          # мотор
parts.append(cyl(33, 190, 200, cx=140, cy=0, axis='x'))         # задняя крышка мотора
for zz in (70, 100, 130, 160):
    parts.append(box(140 + 0, -33, zz, 145, 33, zz + 4))        # рёбра мотора
parts.append(cyl(22, 145, 150, cx=15, cy=0, axis='z'))          # фланец напора
v, f = merge(parts); write_obj("Downloads_Fab/industrial_meshes/pump_unit.obj", v, f)

# --- 2. Фильтр-колонна Ø1.2, h2.8 ---
profile = [(0, 0), (50, 0), (60, 10), (60, 220), (58, 245), (40, 265), (0, 272)]
parts = [lathe(profile)]
parts.append(cyl(14, 250, 300, axis='z'))                       # верхний патрубок
parts.append(cyl(12, 60, 120, cx=60, cy=0, axis='x'))           # боковой ввод
parts.append(cyl(14, 118, 124, cx=64, cy=0, axis='x'))          # фланец бокового
parts.append(cyl(10, 200, 210, cx=-60, cy=0, axis='x'))         # дренаж
v, f = merge(parts); write_obj("Downloads_Fab/industrial_meshes/filter_column.obj", v, f)

# --- 3. Клапанная стойка (труба + штурвал) ---
parts = []
parts.append(cyl(13, 0, 110, axis='z'))
parts.append(cyl(17, 0, 8, axis='z'))                           # фланец основания
parts.append(cyl(17, 100, 110, axis='z'))                       # верхний фланец
parts.append(cyl(6, 110, 135, axis='z'))                        # шток
parts.append(torus(16, 2.5, 135, axis='z'))                     # штурвал
for k in range(4):
    a = math.pi / 2 * k
    parts.append(cyl(1.6, 0, 16, cx=8 * math.cos(a), cy=8 * math.sin(a), axis='z', cap=False))
v, f = merge(parts)
# сдвинуть спицы штурвала на высоту
verts = v
write_obj("Downloads_Fab/industrial_meshes/valve_stand.obj", v, f)

# --- 4. Теплообменник (горизонтальный корпус на опорах) ---
parts = []
parts.append(cyl(50, 0, 350, cx=0, cy=60, axis='x'))            # корпус
parts.append(cyl(54, -8, 0, cx=0, cy=60, axis='x'))             # фланец перед
parts.append(cyl(54, 350, 358, cx=0, cy=60, axis='x'))          # фланец зад
parts.append(cyl(20, -28, -8, cx=0, cy=60, axis='x'))           # патрубок перед
parts.append(cyl(16, 150, 190, cx=80, cy=110, axis='z'))        # патрубок верх
parts.append(cyl(16, 150, 190, cx=250, cy=110, axis='z'))
parts.append(box(30, -42, 0, 70, 42, 14))                       # опоры
parts.append(box(280, -42, 0, 320, 42, 14))
parts.append(box(30, -34, 14, 62, 34, 20))
parts.append(box(288, -34, 14, 320, 34, 20))
v, f = merge(parts)
# корпус приподнять: патрубки уже на 60+50; сместить всё так, чтобы лапы на 0
write_obj("Downloads_Fab/industrial_meshes/heat_exchanger.obj", v, f)

# --- 5. Компрессор (ресивер + блок сверху) ---
parts = []
parts.append(box(0, -52, 0, 330, 52, 20))                       # станина по всей длине
for xx in (30, 150, 290):
    parts.append(box(xx - 14, -52, 20, xx + 14, 52, 34))        # ребра станины
parts.append(cyl(60, 30, 310, cx=0, cy=75, axis='x'))           # ресивер
parts.append(cyl(62, 22, 30, cx=0, cy=75, axis='x'))
parts.append(cyl(62, 310, 318, cx=0, cy=75, axis='x'))
for xx in (60, 260):
    parts.append(box(xx - 18, -45, 20, xx + 18, 45, 40))        # лапы-седловины
parts.append(box(120, -45, 128, 250, 45, 196))                  # блок компрессора
parts.append(box(115, -48, 120, 255, 48, 130))                  # основание блока
parts.append(cyl(28, 250, 300, cx=0, cy=162, axis='x'))         # крышка блока
parts.append(cyl(12, 135, 175, cx=185, cy=196, axis='z'))       # вертикальный патрубок
parts.append(cyl(8, 300, 324, cx=0, cy=75, axis='x'))           # вал к маховику
parts.append(torus(20, 3, 100, cx=322, cy=75, axis='x'))        # маховик на валу
v, f = merge(parts); write_obj("Downloads_Fab/industrial_meshes/compressor.obj", v, f)

for nm in ["pump_unit", "filter_column", "valve_stand", "heat_exchanger", "compressor"]:
    print(nm, "ok")
