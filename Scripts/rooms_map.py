# -*- coding: utf-8 -*-
import json, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

items = json.load(open('Scripts/dump_2026-11-16.json', encoding='utf-8'))

def room_of(label):
    m = re.match(r'К(\d+)', label)
    return 'R' + m.group(1) if m else None

pts = {}
for it in items:
    lab = it['label']
    r = room_of(lab)
    if not r: continue
    if 'Налёт' not in lab and 'Слизь' not in lab and 'Икринка' not in lab and 'Кладка' not in lab: continue
    xf = it.get('xf') or {}
    loc = xf.get('location', {})
    if not loc: continue
    z = loc.get('z', 0)
    if z > 550: continue  # только -4
    pts.setdefault(r, []).append((loc.get('x',0), loc.get('y',0)))

fig, ax = plt.subplots(figsize=(15, 14))
colors = plt.cm.tab20.colors
for i, r in enumerate(sorted(pts, key=lambda k: -len(pts[k]))):
    xs = [p[0] for p in pts[r]]
    ys = [p[1] for p in pts[r]]
    ax.scatter(xs, ys, s=14, color=colors[i % 20], label=r + ' (%d)' % len(pts[r]))
    ax.annotate(r, (sum(xs)/len(xs), sum(ys)/len(ys)), fontsize=16, weight='bold',
                color=colors[i % 20], ha='center')
ax.legend(loc='upper right', fontsize=8)
ax.set_xlim(-1200, 6600); ax.set_ylim(-1000, 6600)
ax.set_aspect('equal'); ax.grid(True, alpha=0.3)
ax.set_title('Floor -4: room clusters by growth prefixes (z<550)')
plt.savefig('Scripts/rooms_m4.png', dpi=110, bbox_inches='tight')
for r in sorted(pts): print(r, len(pts[r]), 'cx~%d cy~%d' % (sum(p[0] for p in pts[r])//len(pts[r]), sum(p[1] for p in pts[r])//len(pts[r])))
