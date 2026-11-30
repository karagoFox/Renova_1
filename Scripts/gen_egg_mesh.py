# -*- coding: utf-8 -*-
"""Генератор двухслойной икринки: внешняя оболочка (слот shell) + ядро (слот core).
OBJ с двумя usemtl-группами, UV-сферические координаты, пивот снизу (z_min=0)."""
import math, random

random.seed(7)

def icosphere(subdiv=3, radius=50.0, noise_amp=0.0, noise_freq=3.0, zoff=0.0, seed=1):
    rnd = random.Random(seed)
    t = (1 + math.sqrt(5)) / 2
    verts = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0),
             (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
             (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
             (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
             (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    def norm(v):
        l = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        return (v[0]/l, v[1]/l, v[2]/l)
    verts = [norm(v) for v in verts]
    cache = {}
    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key in cache:
            return cache[key]
        va, vb = verts[a], verts[b]
        vm = norm(((va[0]+vb[0])/2, (va[1]+vb[1])/2, (va[2]+vb[2])/2))
        verts.append(vm)
        cache[key] = len(verts)-1
        return cache[key]
    for _ in range(subdiv):
        new = []
        for a, b, c in faces:
            ab = mid(a, b); bc = mid(b, c); ca = mid(c, a)
            new += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = new
    # шумовая деформация (медленный шум по направлению)
    out_v = []
    for v in verts:
        n = 1.0
        if noise_amp:
            n += noise_amp * (math.sin(v[0]*noise_freq + seed*1.7)
                              * math.sin(v[1]*noise_freq*1.3 + seed*2.3)
                              * math.sin(v[2]*noise_freq*0.9 + seed*3.1))
        r = radius * n
        out_v.append((v[0]*r, v[1]*r, v[2]*r + zoff))
    return out_v, faces

def write_obj(path, groups):
    """groups: [(name, verts, faces)] — faces локально-индексные; z_min выравнивается на 0."""
    zmin = min(v[2] for _, vv, _ in groups for v in vv)
    with open(path, 'w', encoding='utf-8') as f:
        offset = 0
        for name, vv, ff in groups:
            f.write(f"o {name}\nusemtl {name}\n")
            for x, y, z in vv:
                f.write(f"v {x:.4f} {y:.4f} {z - zmin:.4f}\n")
            for x, y, z in vv:
                u = 0.5 + math.atan2(y, x) / (2*math.pi)
                zl = z - zmin
                f.write(f"vt {u:.4f} {zl/100.0:.4f}\n")
            for x, y, z in vv:
                l = math.sqrt(x*x + y*y + z*z) or 1
                f.write(f"vn {x/l:.4f} {y/l:.4f} {z/l:.4f}\n")
            for a, b, c in ff:
                a += offset; b += offset; c += offset
                f.write(f"f {a+1}/{a+1}/{a+1} {b+1}/{b+1}/{b+1} {c+1}/{c+1}/{c+1}\n")
            offset += len(vv)

shell_v, shell_f = icosphere(subdiv=3, radius=50.0, noise_amp=0.06, noise_freq=3.0, seed=11)
core_v, core_f = icosphere(subdiv=2, radius=43.0, noise_amp=0.10, noise_freq=4.0, zoff=-6.0, seed=23)
write_obj("Downloads_Fab/growth_meshes/egg_twolayer.obj",
          [("shell", shell_v, shell_f), ("core", core_v, core_f)])
print("verts:", len(shell_v), len(core_v))
print("ok")
