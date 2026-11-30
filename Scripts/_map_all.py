import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

t = open('Scripts/_pan_out.json', encoding='utf-8').read()
line = t[t.index('{"returnValue":"'):].strip()
obj = json.loads(json.loads(line)['returnValue'])

fg = json.load(open('Scripts/_floor_grid.json'))
x0, y0, step = fg['x0'], fg['y0'], fg['step']
grid = fg['grid']

fig, ax = plt.subplots(figsize=(18, 18))
for r, row in enumerate(grid):
    for c, z in enumerate(row):
        if z is None:
            continue
        x = x0 + c*step; y = y0 + r*step
        color = '#aaddee' if z < -50 else ('#bbddbb' if z < 60 else '#ddddaa')
        ax.add_patch(Rectangle((x-100, y-100), 200, 200, color=color, alpha=0.4))

total = 0
for folder, s in obj.items():
    room = folder.split('/')[-2]
    sub = folder.split('/')[-1]
    pts = []
    for tok in s.split(';'):
        if tok:
            x, y = tok.split(',')
            pts.append((int(x), int(y)))
    total += len(pts)
    col = 'crimson' if sub == '02_Patina' else 'orange'
    ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=22 if sub == '02_Patina' else 12,
               c=col, alpha=0.8)
    if pts:
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        ax.annotate(room.replace('Room_', 'R'), (cx, cy), fontsize=10, color='black', ha='center')

ax.set_xlim(-1600, 5200); ax.set_ylim(-700, 6400)
ax.set_aspect('equal')
ax.set_xticks(range(-1600, 5201, 400)); ax.set_yticks(range(-700, 6401, 400))
ax.grid(True, alpha=0.25)
print('total auto:', total)
plt.savefig('Scripts/_all_auto_map.png', dpi=80, bbox_inches='tight')
print('ok')
