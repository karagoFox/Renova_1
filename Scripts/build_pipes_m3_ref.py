# -*- coding: utf-8 -*-
"""Строит трубы -3 по pipes_m3_ref_plan.json через проверенный spline-генератор.
Не трогает другие объекты. Повторный запуск чистит только АМ_Путь_M3_<маршрут>_*.
"""
import json, os, sys, traceback
from pipe_path_tool import sandbox

WS=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN=json.load(open(os.path.join(WS,"Scripts/tmp_m3/pipes_m3_ref_plan.json"),encoding="utf-8"))
ONLY=set(sys.argv[1:])
results=[]
try:
    listed=sandbox({"mode":"list"})
    existing=set(listed.get("traces",[]))
except Exception:
    existing=set()
for rt in PLAN:
    if ONLY and rt["name"] not in ONLY:
        continue
    raw=rt["name"]+"_d"+str(rt["diameter"])
    trace="Трасса_"+raw
    item={"name":rt["name"],"room":rt["room"]}
    try:
        points=[[p["x"],p["y"],p["z"]] for p in rt["points"]]
        if trace not in existing:
            made=sandbox({"mode":"make","name":raw,"points":points})
            item["make"]=made
            print("MAKE",raw,flush=True)
        else:
            item["setpts"]=sandbox({"mode":"setpts","name":raw,"points":points})
            print("SETPTS",raw,flush=True)
        generated=sandbox({"mode":"gen","name":raw,"short":rt["short"],"d":rt["diameter"]})
        item["gen"]=generated
        print("GEN",raw,"ok=",generated.get("ok"),"errors=",generated.get("errors"),flush=True)
    except Exception as e:
        item["exception"]=str(e)
        print("EXCEPTION",raw,str(e),flush=True)
    results.append(item)
    with open(os.path.join(WS,"Scripts/tmp_m3/pipes_m3_build_results.json"),"w",encoding="utf-8") as f:
        json.dump(results,f,ensure_ascii=False,indent=2)
print("DONE",len(results),"routes",flush=True)
