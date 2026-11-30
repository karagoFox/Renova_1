import json
args = {
    "toolset": "ProgrammaticToolset",
    "tool": "execute_tool_script",
    "args": {
        "script_path": "E:/Games-with-AI/Renova 5.8/Scripts/_probe_floor_m4.py"
    }
}
json.dump({"calls": [args]}, open("E:/Games-with-AI/Renova 5.8/Scripts/_mcp_probe_floor.json", "w"))
print("ok")
