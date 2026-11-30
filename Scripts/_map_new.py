import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

t = open('Scripts/_new_out.json', encoding='utf-8').read()
line = t[t.index('{"returnValue":"'):].strip()
obj = json.loads(json.loads(line)['returnValue'])

fg = json.load(open('Scripts/_floor_grid.json'))
x0, y0, step = fg['x0'], fg['y0'], fg['step']
grid = fg['grid']

fig, ax = plt.subplots(figsize=(14, 12))
for r, row in enumerate(grid):
    for c, z in enumerate(row):
        if z is None:
            continue
        x = x0 + c*step; y = y0 + r*step
        color = '#aaddee' if z < -50 else ('#bbddbb' if z < 60 else '#ddddaa')
        ax.add_patch(Rectangle((x-100, y-100), 200, 200, color=color, alpha=0.5))

colors = {'02_Patina': 'crimson', '03_Clutch': 'orange'}
for folder, s in obj.items():
    sub = folder.split('/')[-1]
    room = folder.split('/')[-2]
    pts = []
    for tok in s.split(';'):
        if tok:
            x, y = tok.split(',')
            pts.append((int(x), int(y)))
    ax.scatter([p[0] for p in pts], [p[1] for p in pts],
               s=30 if sub == '02_Patina' else 15,
               c=colors[sub], label=room + ' ' + sub, alpha=0.8)

ax.set_xlim(-1000, 2200); ax.set_ylim(2700, 6000)
ax.set_aspect('equal')
ax.set_xticks(range(-1000, 2201, 200)); ax.set_yticks(range(2700, 6001, 200))
ax.grid(True, alpha=0.3)
ax.legend()
plt.savefig('Scripts/_r11_r12_placement.png', dpi=90, bbox_inches='tight')
print('ok')
