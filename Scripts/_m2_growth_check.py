import json, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

d = json.load(open('Scripts/level_dump_m2_growth_2026-11-12.json', encoding='utf-8'))
g = [a for a in d if a['folder'].startswith('Growth_M2')]
li = [a for a in d if a['folder'].startswith('Lighting_M2')]
print('growth actors:', len(g), ' lights:', len(li))

SP=(652.0,995.0); SW=(3444.0,5900.0); PX=8.8
def plan(x,y): return ((x-SW[0])/PX+SP[0], (y-SW[1])/PX+SP[1])

# --- проверки ---
shaft=(618,925,692,1045)
water=[(500,885,612,1065),(698,885,780,1065),(612,1048,698,1065)]
def in_r(x,y,r,m=0):
    return min(r[0],r[2])-m<=x<=max(r[0],r[2])+m and min(r[1],r[3])-m<=y<=max(r[1],r[3])+m
bad=[]
for a in g:
    x,y,z=a['loc']; px,py=plan(x,y)
    lab=a['label']
    if 'Слизь' in lab and any(in_r(px,py,w) for w in water): bad.append((lab,'слизь в воде'))
    if in_r(px,py,shaft,10): bad.append((lab,'в шахте'))
    if z < 1100: bad.append((lab,f'ниже пола z={z}'))
print('проблемы:', bad if bad else 'нет')

# интенсивность света не сохраняется в дампе - проверяем только количество/папки
import collections
print('свет по папкам:', dict(collections.Counter(a['folder'].split('/')[1] for a in li)))

# --- схема сверху: наросты + свет ---
fig, ax = plt.subplots(figsize=(11,12))
m2=[a for a in d if '_M2' in a.get('folder','')]
colors={"Structures":"#888888","System":"#cc6600","Details":"#3366aa","Blockout":"#66aa66"}
for a in m2:
    x,y,z=a['loc']; sx,sy,sz=a['scale']
    ax.add_patch(Rectangle((x-sx*50,y-sy*50),sx*100,sy*100,
        color=colors.get(a['folder'].split('_')[0],"#999"),alpha=0.35,lw=0.3))
colmap={'01_Slime':'#7dff8a','02_Patina':'#e02a2a','03_Clutch':'#ffe14d'}
for a in g:
    key=a['folder'].split('/')[-1]
    x,y,z=a['loc']
    ax.plot(x,y,'o',ms=4 if key!='01_Slime' else 6, color=colmap.get(key,'#fff'), mec='k', mew=0.2)
for a in li:
    x,y,z=a['loc']
    ax.plot(x,y,'x',ms=5,color='#22aaff',mew=1.2)
ax.set_aspect('equal'); plt.tight_layout()
plt.savefig('Scripts/m2_growth_light_2026-11-12.png', dpi=110)
print('plot saved')
