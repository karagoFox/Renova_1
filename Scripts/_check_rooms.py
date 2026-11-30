import json

fg = json.load(open('Scripts/_floor_grid.json'))
x0, y0, step = fg['x0'], fg['y0'], fg['step']
grid = fg['grid']
H = len(grid); W = len(grid[0])

ROOMS = {
 'Room_01': (-1300, 780, 1420, 2670, -20, 120),
 'Room_02': (-650, 2240, -390, 710, 20, 150),
 'Room_03': (2850, 4030, -410, 1030, 80, 150),
 'Room_04': (3860, 4990, 510, 2190, 80, 150),
 'Room_05': (3200, 4070, 1100, 2470, 80, 150),
 'Room_07': (3400, 4920, 3000, 4190, -60, 200),
 'Room_09': (2400, 4600, 4150, 5100, -100, 150),
 'Room_10': (1540, 3130, 2870, 4370, -20, 80),
 'Room_11': (-280, 1880, 4470, 5670, -60, 80),
 'Room_12': (-700, 1190, 2990, 4990, -30, 100),
 'Room_13': (-980, 990, 2190, 2960, -20, 150),
 'Room_14': (-1220, -320, 880, 2090, 40, 150),
}

for room, (rx0, rx1, ry0, ry1, zmin, zmax) in sorted(ROOMS.items()):
    total = ok = nohit = badz = 0
    zs = []
    for r in range(H):
        for c in range(W):
            x = x0 + c*step; y = y0 + r*step
            if rx0 <= x <= rx1 and ry0 <= y <= ry1:
                total += 1
                z = grid[r][c]
                if z is None:
                    nohit += 1
                elif zmin <= z <= zmax:
                    ok += 1
                    zs.append(z)
                else:
                    badz += 1
    zrep = ''
    if zs:
        zs.sort()
        zrep = ' zmid=%d p10=%d p90=%d' % (zs[len(zs)//2], zs[len(zs)//10], zs[9*len(zs)//10])
    print('%s cells=%d ok=%d nohit=%d badz=%d%s' % (room, total, ok, nohit, badz, zrep))
