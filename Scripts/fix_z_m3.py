# -*- coding: utf-8 -*-
"""Fix Z of H_* equipment on floor -3: re-trace floor in band 700->560 cm and
move actors to the real floor. Wall-mounted (z_mode != floor) are untouched."""
import json, os, re, subprocess

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
TMP = os.path.join(WS, "Scripts/tmp_m3")
LAYOUT = json.load(open(os.path.join(WS, "Scripts/layouts/floor_minus3_v3.json"), encoding="utf-8"))
LIFT_PX = LAYOUT["lift"]["plan_px"]; LIFT_W = LAYOUT["lift"]["world"]
MPP = LAYOUT["scale_m_per_px"] * 100.0

def p2w(px, py):
    return ((px - LIFT_PX[0]) * MPP + LIFT_W[0], (py - LIFT_PX[1]) * MPP + LIFT_W[1])

def run_batch(calls, tag):
    fn = os.path.join(TMP, "fix_%s.json" % tag)
    with open(fn, "w") as f:
        json.dump(calls, f)
    out = subprocess.run(["python", MCP, "batch", "@" + fn], capture_output=True, text=True)
    txt = (out.stdout or "") + (out.stderr or "")
    open(os.path.join(TMP, "fix_out_%s.txt" % tag), "w", encoding="utf-8").write(txt)
    return txt

def scn(tool, args):
    return {"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": tool, "args": args}
def act(tool, args):
    return {"toolset": "editor_toolset.toolsets.actor.ActorTools", "tool": tool, "args": args}

spawns = json.load(open(os.path.join(TMP, "spawns.json")))
refs = json.load(open(os.path.join(TMP, "refs.json")))

floor_pts = [(i, s) for i, s in enumerate(spawns) if s["z_mode"] == "floor"]

# pass 1: tight-band traces
calls = []
for i, s in floor_pts:
    x, y = p2w(s["px"], s["py"])
    calls.append(scn("trace_world", {"start": {"x": x, "y": y, "z": 700.0},
                                     "end": {"x": x, "y": y, "z": 560.0}}))
txt = run_batch(calls, "trace")
dists = [None if m == "null" else float(m)
         for m in re.findall(r'"returnValue"\s*:\s*([0-9.]+|null)', txt)]
print("traces:", len(dists), "of", len(floor_pts))

newz = {}
moved = 0
for (i, s), d in zip(floor_pts, dists):
    z = 605.0 if d is None else 700.0 - d
    if not (560.0 <= z <= 700.0):
        z = 605.0
    newz[i] = z
    if abs(z - s["z"]) > 1.0:
        moved += 1
print("to move:", moved)

# pass 2: read current transforms (need x,y), then set new z
calls = [act("get_actor_transform", {"actor": {"refPath": refs[i]}}) for i, s in floor_pts]
txt = run_batch(calls, "gett")
locs = re.findall(r'"location"\s*:\s*\{\s*"x"\s*:\s*(-?[0-9.]+)\s*,\s*"y"\s*:\s*(-?[0-9.]+)\s*,\s*"z"\s*:\s*(-?[0-9.]+)', txt)
print("transforms read:", len(locs))

calls = []
for (i, s), (x, y, zold) in zip(floor_pts, locs):
    z = newz[i]
    if abs(z - float(zold)) > 1.0:
        calls.append(act("set_actor_transform", {
            "actor": {"refPath": refs[i]},
            "xform": {"location": {"x": float(x), "y": float(y), "z": z}}}))
print("set calls:", len(calls))
CH = 40
done = 0
for k in range(0, len(calls), CH):
    t = run_batch(calls[k:k + CH], "set_%d" % k)
    done += t.count(" ok")
print("moved ok:", done)
