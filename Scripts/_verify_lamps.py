import json, subprocess
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
script = open('Scripts/_verify_lamps_sandbox.py', encoding='utf-8').read()
p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                   input=json.dumps({'script': script}), capture_output=True, text=True, encoding='utf-8', errors='replace')
print(p.stdout); print(p.stderr)
