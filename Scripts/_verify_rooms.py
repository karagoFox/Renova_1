import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

pts = json.load(open('Scripts/_growth_pts.json'))
fg = json.load(open('Scripts/_floor_grid.json'))
walls = json.load(open('Scripts/walls_m4.json', encoding='utf-8'))

# интерьерные прямоугольники (предложение): room: (x0,x1,y0,y1, zmin,zmax)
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

fig, ax = plt.subplots(figsize=(18, 18))
# floor grid as background
x0, y0, step = fg['x0'], fg['y0'], fg['step']
grid = fg['grid']
for r, row in enumerate(grid):
    for c, z in enumerate(row):
        if z is None:
            continue
        x = x0 + c*step; y = y0 + r*step
        color = '#aaddee' if z < -50 else ('#bbddbb' if z < 60 else '#ddddaa')
        ax.add_patch(Rectangle((x-100, y-100), 200, 200, color=color, alpha=0.5))
for w in walls:
    ax.add_patch(Rectangle((w['cx']-w['ex'], w['cy']-w['ey']), 2*w['ex'], 2*w['ey'], color='gray', alpha=0.6))
for room, (rx0, rx1, ry0, ry1, _, _) in ROOMS.items():
    ax.add_patch(Rectangle((rx0, ry0), rx1-rx0, ry1-ry0, fill=False, edgecolor='red', lw=1.5))
    ax.annotate(room, ((rx0+rx1)/2, (ry0+ry1)/2), color='red', fontsize=11, ha='center')
for room, ppts in pts.items():
    xs = [p[0] for p in ppts]; ys = [p[1] for p in ppts]
    ax.scatter(xs, ys, s=8, c='blue')
ax.set_xlim(-1600, 7000); ax.set_ylim(-2200, 6400)
ax.set_aspect('equal')
ax.set_xticks(range(-1600, 7001, 500)); ax.set_yticks(range(-2200, 6401, 500))
ax.grid(True, alpha=0.25)
plt.savefig('Scripts/_rooms_verify.png', dpi=75, bbox_inches='tight')
print('ok')
