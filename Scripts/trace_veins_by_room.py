# -*- coding: utf-8 -*-
import json, subprocess, glob, os, sys

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
TEMPLATE = open("Scripts/trace_vein_floor_sandbox.py", encoding="utf-8").read()
rooms = sorted(os.path.basename(p)[17:-5] for p in glob.glob("Saved/vein_floor_trace_*.json"))
for room in rooms:
    if os.path.exists("Saved/vein_floor_trace_result_%s.json" % room):
        print(room, "already done", flush=True)
        continue
    script = TEMPLATE.replace("__ROOM__", room)
    with open("Scripts/_mcp_trace_floor_args.json", "w", encoding="utf-8") as f:
        json.dump({"script": script}, f, ensure_ascii=False)
    p = subprocess.run(["python", MCP, "call", "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
                        "execute_tool_script", "@Scripts/_mcp_trace_floor_args.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(room, p.returncode, p.stdout[-300:], p.stderr[-200:], flush=True)
    if p.returncode != 0:
        sys.exit(p.returncode)
print("all rooms traced")
