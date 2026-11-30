# -*- coding: utf-8 -*-
"""Трубная сеть -3 по оранжевым маршрутам технического плана.
Создаёт JSON маршрутов и контрольную схему. Ничего не меняет в редакторе.
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(WS, "Scripts/layouts/floor_minus3_v3.json"), encoding="utf-8"))
LP = L["lift"]["plan_px"]; LW = L["lift"]["world"]; PX = L["scale_m_per_px"] * 100.0
FLOOR = {"Room_03":605,"Room_04":605,"Room_05":595,"Room_06":605,"Room_08":605,
         "Room_09":595,"Room_10":605,"Room_11":605,"Room_12":620,"Room_13":605,
         "Room_14":605,"Room_15":605,"Room_16":615,"Room_02":605,"Room_07":605,
         "Corr_09":605,"Corr_12":605,"Corr_1015":605,"Corr_16":605}

def p2w(px, py):
    return ((px-LP[0])*PX+LW[0], (py-LP[1])*PX+LW[1])

# name, room, diameter cm, [(px,py,'L'/'H'), ...]. L=пол+75, H=пол+330.
R = [
 ("R03_Main","Room_03",40,[(390,350,'L'),(570,350,'L'),(570,175,'L'),(570,175,'H'),(350,175,'H'),(350,350,'H')]),
 ("R04_Collector","Room_04",40,[(790,320,'L'),(900,320,'L'),(900,180,'L'),(900,180,'H'),(750,180,'H'),(750,330,'H')]),
 ("R04_Main","Room_04",90,[(750,145,'H'),(945,145,'H'),(945,335,'H')]),
 ("R05_Rim","Room_05",90,[(990,100,'H'),(1105,100,'H'),(1105,380,'H'),(1000,380,'H')]),
 ("R06_Main","Room_06",40,[(410,490,'L'),(590,490,'L'),(590,455,'L'),(590,455,'H'),(590,525,'H'),(390,525,'H'),(390,410,'H')]),
 ("R08_Main","Room_08",40,[(815,480,'L'),(950,480,'L'),(950,480,'H'),(950,525,'H'),(810,525,'H'),(810,420,'H'),(950,420,'H')]),
 ("R09_Main","Room_09",40,[(985,500,'L'),(1170,500,'L'),(1170,420,'L'),(1170,420,'H'),(1205,420,'H'),(1205,530,'H'),(985,530,'H')]),
 ("R10_WestFeed","Room_10",60,[(625,635,'L'),(650,635,'L')]),
 ("R10_EastFeed","Room_10",60,[(750,635,'L'),(775,635,'L')]),
 ("R10_Main","Room_10",100,[(625,565,'H'),(775,565,'H'),(775,700,'H'),(625,700,'H')]),
 ("R11_Main","Room_11",40,[(360,675,'L'),(560,675,'L'),(560,570,'L'),(360,570,'L'),(360,570,'H'),(360,695,'H'),(590,695,'H')]),
 ("R12_Collector","Room_12",60,[(980,620,'L'),(980,725,'L'),(1160,725,'L'),(1160,620,'L'),(1160,620,'H'),(1200,620,'H'),(1200,780,'H'),(900,780,'H')]),
 ("R12_North","Room_12",60,[(900,590,'H'),(1200,590,'H'),(1200,620,'H')]),
 ("R13_Main","Room_13",35,[(380,850,'L'),(565,850,'L'),(565,735,'L'),(380,735,'L'),(380,735,'H'),(380,855,'H'),(585,855,'H'),(585,735,'H')]),
 ("R14_Main","Room_14",90,[(320,970,'H'),(320,885,'H'),(580,885,'H'),(580,970,'H')]),
 ("R15_East","Room_15",80,[(750,855,'H'),(750,940,'H')]),
 ("R16_Main","Room_16",100,[(885,1035,'H'),(885,820,'H'),(1180,820,'H'),(1180,1040,'H'),(1040,1040,'H')]),
 ("R02_West","Room_02",80,[(660,145,'H'),(660,370,'H')]),
 ("R02_East","Room_02",80,[(715,145,'H'),(715,370,'H')]),
 ("R07_West","Room_07",80,[(625,410,'H'),(625,530,'H')]),
 ("R07_East","Room_07",80,[(780,410,'H'),(780,530,'H')]),
 ("C09_Main","Corr_09",80,[(885,560,'H'),(1205,560,'H')]),
 ("C12_Main","Corr_12",80,[(830,585,'H'),(830,670,'H')]),
 ("C1015_Main","Corr_1015",80,[(690,735,'H'),(690,825,'H')]),
 ("C16_Main","Corr_16",80,[(780,1000,'H'),(850,1000,'H')]),
]

routes=[]
for name,room,diam,pts in R:
    floor=FLOOR[room]
    pp=[]
    for px,py,h in pts:
        x,y=p2w(px,py); z=floor+(75 if h=='L' else 330)
        pp.append({"px":px,"py":py,"x":round(x,3),"y":round(y,3),"z":z,"level":h})
    routes.append({"name":"M3_"+name,"short":"M3_"+name,"room":room,"diameter":diam,"points":pp})

out=os.path.join(WS,"Scripts/tmp_m3/pipes_m3_ref_plan.json")
json.dump(routes,open(out,"w"),ensure_ascii=False,indent=2)

fig,ax=plt.subplots(figsize=(13,12))
for r in L["rooms"]:
    ax.add_patch(plt.Rectangle((r["x0"],r["y0"]),r["x1"]-r["x0"],r["y1"]-r["y0"],fill=False,ec="#777777",lw=.8))
    ax.text((r["x0"]+r["x1"])/2,(r["y0"]+r["y1"])/2,r["name"].replace("Room_","R").replace("Corr_","C"),ha="center",va="center",fontsize=7,color="#888888")
for d in L["doors"]:
    if d["axis"]=="h":
        ax.plot([d["pos"]-15,d["pos"]+15],[d["fixed"],d["fixed"]],color="#2e9dff",lw=4)
    else:
        ax.plot([d["fixed"],d["fixed"]],[d["pos"]-15,d["pos"]+15],color="#2e9dff",lw=4)
for rt in routes:
    for h,col in (("L","#e27a24"),("H","#ffd34d")):
        legs=[]; cur=[]
        for p in rt["points"]:
            if p["level"]!=h:
                if len(cur)>1: legs.append(cur)
                cur=[]
            else: cur.append((p["px"],p["py"]))
        if len(cur)>1: legs.append(cur)
        for leg in legs:
            ax.plot([p[0] for p in leg],[p[1] for p in leg],"-o",ms=2,lw=1.5 if rt["diameter"]<50 else 2.5,color=col)
ax.plot(*L["spawn_px"],marker="*",ms=14,color="#ff40ff")
ax.set_xlim(280,1240); ax.set_ylim(1080,0); ax.set_aspect("equal")
ax.set_title("Floor -3 pipes: orange=collectors +75 cm, yellow=mains +330 cm; blue=doors")
fig.savefig(os.path.join(WS,"Scripts/tmp_m3/pipes_m3_ref_preview.png"),dpi=110)
print("routes",len(routes),"points",sum(len(r["points"]) for r in routes))
