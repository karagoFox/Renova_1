# -*- coding: utf-8 -*-
"""Генератор мешей-жил (бионаросты): конические бугристые трубки, ползущие по полу.
3 варианта: vein_S (1.3 м), vein_M (2.4 м, изгиб), vein_B (2 м с двумя ветвями).
Пивот в основании жилы (x=0, z_min=0). См, OBJ."""
import math, random, os

def vein(length, r0, r_end, curve, zlift, seed, steps=26, sides=8, branch_at=None, branch_len=None):
    """Одна жила вдоль +X с синусоидальным изгибом и буграми.
    branch_at: список t (0..1) где отходят ветви; возвращает groups [(name, verts, faces)]."""
    rnd = random.Random(seed)
    # центральная линия
    path = []
    for i in range(steps + 1):
        t = i / steps
        x = t * length
        y = curve * math.sin(t * math.pi * rnd.uniform(1.2, 1.8) + seed)
        z = zlift * math.sin(t * math.pi) + 2.0 * math.sin(t * 9.0 + seed)
        path.append((x, y, z))

    def tube(path, r_start, r_end, seed2, name):
        verts, faces = [], []
        rn = random.Random(seed2)
        n = len(path)
        for i, (x, y, z) in enumerate(path):
            t = i / (n - 1)
            r = r_start * (1 - t) ** 0.75 + r_end
            # направление касательной
            if i < n - 1:
                dx, dy, dz = path[i+1][0]-x, path[i+1][1]-y, path[i+1][2]-z
            else:
                dx, dy, dz = x - path[i-1][0], y - path[i-1][1], z - path[i-1][2]
            l = math.sqrt(dx*dx + dy*dy + dz*dz) or 1.0
            dx, dy, dz = dx/l, dy/l, dz/l
            # базис нормалей
            up = (0, 0, 1)
            bx = dy*up[2]-dz*up[1] if abs(dz) < 0.99 else 1.0
            by = dz*up[0]-dx*up[2] if abs(dz) < 0.99 else 0.0
            bz = dx*up[1]-dy*up[0] if abs(dz) < 0.99 else 0.0
            bl = math.sqrt(bx*bx+by*by+bz*bz) or 1.0
            bx, by, bz = bx/bl, by/bl, bz/bl
            cx = dy*bz-dz*by; cy = dz*bx-dx*bz; cz = dx*by-dy*bx
            bump_phase = rn.uniform(0, 6.28)
            for j in range(sides):
                a = 2 * math.pi * j / sides
                # бугристость: продольные гребни + поперечные
                nb = 1 + 0.22 * math.sin(a * 3 + bump_phase) + 0.18 * math.sin(t * 22 + a * 2 + seed2)
                rr = r * nb
                px = x + rr * (math.cos(a) * bx + math.sin(a) * cx)
                py = y + rr * (math.cos(a) * by + math.sin(a) * cy)
                pz = z + rr * (math.cos(a) * bz + math.sin(a) * cz)
                if pz < 0.5:
                    pz = 0.5  # не уходит под пол
                verts.append((px, py, pz))
        for i in range(n - 1):
            for j in range(sides):
                a = i * sides + j
                b = i * sides + (j + 1) % sides
                c = (i + 1) * sides + j
                d = (i + 1) * sides + (j + 1) % sides
                faces.append((a, c, b)); faces.append((b, c, d))
        # крышки
        for i0 in (0, n - 1):
            base = i0 * sides
            for j in range(sides):
                a, b = base + j, base + (j + 1) % sides
                faces.append((a, b, base) if i0 == 0 else (b, a, base))
        return verts, faces

    groups = [("main",) + tube(path, r0, r_end, seed * 7 + 1, "main")]
    # ветви
    if branch_at:
        for bi, t0 in enumerate(branch_at):
            i0 = int(t0 * steps)
            px, py, pz = path[i0]
            bl = branch_len[bi] if branch_len else length * 0.45
            ang = rnd.choice([-1, 1]) * rnd.uniform(0.6, 1.1)
            bp = []
            bsteps = 14
            ca, sa = math.cos(ang), math.sin(ang)
            for k in range(bsteps + 1):
                tt = k / bsteps
                lx, ly = tt * bl, curve * 0.5 * math.sin(tt * math.pi)
                bx = px + lx * ca - ly * sa
                by = py + lx * sa + ly * ca
                bz = pz * (1 - tt * 0.6) + 1.5 * math.sin(tt * 7 + bi)
                bp.append((bx, by, bz))
            groups.append((f"branch{bi}",) + tube(bp, r0 * 0.55, r_end * 0.6, seed * 13 + bi, f"branch{bi}"))
    return groups

def write_obj(path, groups):
    zmin = min(v[2] for _, vv, _ in groups for v in vv)
    with open(path, 'w', encoding='utf-8') as f:
        offset = 0
        for name, vv, ff in groups:
            f.write(f"o {name}\nusemtl {name}\n")
            for x, y, z in vv:
                f.write(f"v {x:.4f} {y:.4f} {z - zmin:.4f}\n")
            for x, y, z in vv:
                u = x / 200.0
                w = y / 200.0
                f.write(f"vt {u:.4f} {w:.4f}\n")
            for a, b, c in ff:
                a += offset; b += offset; c += offset
                f.write(f"f {a+1}/{a+1} {b+1}/{b+1} {c+1}/{c+1}\n")
            offset += len(vv)

os.makedirs("Downloads_Fab/growth_meshes", exist_ok=True)
specs = [
    ("vein_S", dict(length=130, r0=11, r_end=2.5, curve=14, zlift=3, seed=11)),
    ("vein_M", dict(length=240, r0=15, r_end=3, curve=30, zlift=5, seed=23)),
    ("vein_B", dict(length=200, r0=13, r_end=2.5, curve=22, zlift=4, seed=37,
                    branch_at=[0.45, 0.7], branch_len=[80, 60])),
]
for name, kw in specs:
    groups = vein(**kw)
    path = f"Downloads_Fab/growth_meshes/{name}.obj"
    write_obj(path, groups)
    print(name, "verts", sum(len(g[1]) for g in groups), "->", path)
