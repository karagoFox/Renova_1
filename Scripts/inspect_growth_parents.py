# -*- coding: utf-8 -*-
import json, subprocess, collections

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
A = "editor_toolset.toolsets.actor.ActorTools"


def call(toolset, tool, args):
    p = subprocess.run(["python", MCP, "call", toolset, tool, json.dumps(args, ensure_ascii=False)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            return json.loads(line)
    raise RuntimeError("No MCP result: " + p.stderr[:300])


def mcp(batch):
    with open("Scripts/_mcp_parent_inspect.json", "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_parent_inspect.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    rows = []
    for line in p.stdout.splitlines():
        line = line.strip()
        if line.startswith("{"):
            rows.append(json.loads(line))
    return rows


def batched(refs, tool, size=25):
    rows = []
    for i in range(0, len(refs), size):
        rows.extend(mcp([{"toolset": A, "tool": tool, "args": {"actor": a}} for a in refs[i:i + size]]))
    return rows


out = {}
for room in ("03", "08"):
    found = call(S, "find_actors", {"name": "К%s_" % room, "tag": "", "collision_channels": []})
    refs = found.get("returnValue", [])
    labels = batched(refs, "get_label")
    transforms = batched(refs, "get_actor_transform")
    actors = []
    for a, label, tr in zip(refs, labels, transforms):
        actors.append({"ref": a["refPath"],
                       "label": label.get("returnValue") if label else None,
                       "transform": tr.get("returnValue") if tr else None})
    out[room] = actors
    groups = collections.Counter((a["label"] or "?").rsplit("_", 1)[0] for a in actors)
    print("R" + room, len(actors))
    for name, count in sorted(groups.items()):
        print(" ", count, name)

with open("Saved/growth_parents_r03_r08.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
