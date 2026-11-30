# -*- coding: utf-8 -*-
import json, subprocess

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
A = "editor_toolset.toolsets.actor.ActorTools"
O = "editor_toolset.toolsets.object.ObjectTools"


def call(toolset, tool, args):
    p = subprocess.run(["python", MCP, "call", toolset, tool, json.dumps(args, ensure_ascii=False)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            return json.loads(line)
    raise RuntimeError("No MCP result: " + p.stderr[:300])


def mcp(batch):
    with open("Scripts/_mcp_v2_dump.json", "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_v2_dump.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = []
    for line in p.stdout.splitlines():
        if line.strip().startswith("{"):
            rows.append(json.loads(line))
    if len(rows) != len(batch):
        raise RuntimeError("MCP batch returned %d/%d rows" % (len(rows), len(batch)))
    return rows


def batched(refs, toolset, tool, arg_name="actor", size=25):
    rows = []
    for i in range(0, len(refs), size):
        rows.extend(mcp([{"toolset": toolset, "tool": tool, "args": {arg_name: a}}
                         for a in refs[i:i + size]]))
    return rows


def rv(row):
    return row.get("returnValue") if row else None


def dump_group(refs):
    labels = batched(refs, A, "get_label")
    transforms = batched(refs, A, "get_actor_transform")
    components = batched(refs, A, "get_components")
    result = []
    for a, label, tr, comps in zip(refs, labels, transforms, components):
        mesh = ""
        sm_comps = []
        for c in rv(comps) or []:
            if "StaticMeshComponent" in str(c):
                sm_comps.append(c)
        result.append({"ref": a["refPath"], "label": rv(label), "transform": rv(tr),
                       "mesh_component": sm_comps[0] if sm_comps else None})
    prop_refs = [{"refPath": a["mesh_component"]["refPath"]} for a in result if a["mesh_component"]]
    prop_rows = []
    for i in range(0, len(prop_refs), 25):
        prop_rows.extend(mcp([{"toolset": O, "tool": "get_properties",
                               "args": {"instance": c, "properties": ["StaticMesh"]}}
                              for c in prop_refs[i:i + 25]]))
    by_component = {}
    for c, p in zip(prop_refs, prop_rows):
        props = rv(p)
        if isinstance(props, str):
            props = json.loads(props)
        sm = props.get("StaticMesh") if props else None
        by_component[c["refPath"]] = str(sm.get("refPath") if isinstance(sm, dict) else sm or "")
    for a in result:
        if a["mesh_component"]:
            a["mesh"] = by_component.get(a["mesh_component"]["refPath"], "")
        else:
            a["mesh"] = ""
        a.pop("mesh_component", None)
    return result


v2_refs = call(S, "find_actors", {"name": "_в2_", "tag": "", "collision_channels": []}).get("returnValue", [])
spot_refs = call(S, "find_actors", {"name": "_Пятно", "tag": "", "collision_channels": []}).get("returnValue", [])
v2 = dump_group(v2_refs)
spots = [a for a in dump_group(spot_refs) if a["label"].startswith(("К03_", "К08_"))]
with open("Saved/veins_v2_live.json", "w", encoding="utf-8") as f:
    json.dump({"v2": v2, "spots_r03_r08": spots}, f, ensure_ascii=False, indent=2)
print("v2", len(v2), "spots", len(spots))
for a in spots:
    print(a["label"], a["mesh"], a["transform"]["location"])
