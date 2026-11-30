# Линейное разбиение треугольной сетки 1->4 за проход (без сглаживания).
# Форма граней не меняется: новые вершины — середины рёбер, лежат в плоскостях.
# Сохраняет группы/usemtl и интерполирует UV.
# usage: python subdivide_mesh.py in.obj out.obj [passes=2]
import sys, os

inp = sys.argv[1]
outp = sys.argv[2]
passes = int(sys.argv[3]) if len(sys.argv) > 3 else 2

V, VT, FACES = [], [], []   # FACES: (usemtl, [(vi, ti), ...])
cur_mtl = 'defaultMat'
for ln in open(inp, encoding='utf-8', errors='replace'):
    if ln.startswith('v '):
        V.append(tuple(map(float, ln.split()[1:4])))
    elif ln.startswith('vt '):
        VT.append(tuple(map(float, ln.split()[1:3])))
    elif ln.startswith('usemtl'):
        cur_mtl = ln.split(None, 1)[1].strip()
    elif ln.startswith('f '):
        refs = []
        for tok in ln.split()[1:]:
            parts = tok.split('/')
            vi = int(parts[0])
            ti = int(parts[1]) if len(parts) > 1 and parts[1] else 0
            refs.append((vi, ti))
        # полигоны -> веер треугольников
        for i in range(1, len(refs) - 1):
            FACES.append((cur_mtl, [refs[0], refs[i], refs[i + 1]]))

print('loaded: %d verts, %d tris' % (len(V), len(FACES)))

for p in range(passes):
    mid = {}  # (a,b) -> (vi, ti)
    def midpoint(a, b):
        key = (min(a, b), max(a, b))
        if key in mid:
            return mid[key]
        va, ta = a
        vb, tb = b
        pa, pb = V[va - 1], V[vb - 1]
        V.append(tuple((pa[i] + pb[i]) / 2 for i in range(3)))
        if ta and tb:
            VT.append(((VT[ta - 1][0] + VT[tb - 1][0]) / 2,
                       (VT[ta - 1][1] + VT[tb - 1][1]) / 2))
            ti = len(VT)
        else:
            ti = 0
        nv = (len(V), ti)
        mid[key] = nv
        return nv
    new_faces = []
    for mtl, tri in FACES:
        a, b, c = tri
        ab = midpoint(a, b)
        bc = midpoint(b, c)
        ca = midpoint(c, a)
        new_faces += [(mtl, [a, ab, ca]), (mtl, [ab, b, bc]),
                      (mtl, [bc, c, ca]), (mtl, [ab, bc, ca])]
    FACES = new_faces
    print('pass %d: %d verts, %d tris' % (p + 1, len(V), len(FACES)))

with open(outp, 'w') as f:
    f.write('# subdivided x%d, linear (no smoothing)\n' % (4 ** passes))
    for x, y, z in V:
        f.write('v %.5f %.5f %.5f\n' % (x, y, z))
    for u, vv in VT:
        f.write('vt %.6f %.6f\n' % (u, vv))
    cur = None
    for mtl, tri in FACES:
        if mtl != cur:
            f.write('usemtl %s\n' % mtl)
            cur = mtl
        f.write('f ' + ' '.join('%d/%d' % (vi, ti if ti else 1) for vi, ti in tri) + '\n')
print('->', outp)
