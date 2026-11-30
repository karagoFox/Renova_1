# -*- coding: utf-8 -*-
"""Запуск execute_tool_script в открытом редакторе через MCP."""
import json, subprocess, sys

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
path = sys.argv[1]
script = open(path, encoding="utf-8").read()
args_path = "Scripts/_mcp_tool_script_args.json"
with open(args_path, "w", encoding="utf-8") as f:
    json.dump({"script": script}, f, ensure_ascii=False)
p = subprocess.run(["python", MCP, "call", "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
                    "execute_tool_script", "@" + args_path],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print(p.stdout)
if p.stderr:
    print(p.stderr, file=sys.stderr)
sys.exit(p.returncode)
