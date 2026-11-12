import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
d = json.load(open('Scripts/level_dump_m2_objects_2026-11-11.json', encoding='utf-8'))
m2 = [a for a in d if '_M2' in a.get('folder','')]
fig, ax = plt.subplots(figsize=(11,12))
colors = {"Structures":"#888888","System":"#cc6600","Details":"#3366aa","Blockout":"#66aa66"}
for a in m2:
    x,y,z = a['loc']; sx,sy,sz = a['scale']
    ax.add_patch(Rectangle((x-sx*50, y-sy*50), sx*100, sy*100,
        color=colors.get(a['folder'].split('_')[0], "#999"), alpha=0.5, lw=0.4))
    if 'Труба' in a['label']: ax.plot(x, y, 'o', ms=2.2, color='#ff2200')
ax.set_aspect('equal'); plt.tight_layout()
plt.savefig('Scripts/m2_topdown_dense_2026-11-12.png', dpi=110)
print('actors:', len(m2))
