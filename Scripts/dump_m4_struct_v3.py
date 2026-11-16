# -*- coding: utf-8 -*-
"""Дамп -4 v3: прямые HTTP-вызовы MCP (одна сессия), таймауты, инкрементальный лог."""
import json, time, urllib.request

PORT = 8000
LOG = open(r"E:\Games-with-AI\Renova 5.8\Scripts\dump_m4_struct_v3.log", "w", encoding="utf-8")

def log(msg):
    LOG.write(msg + "\n")
    LOG.flush()

def post(body, sid=None, timeout=40):
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if sid:
        headers["Mcp-Session-Id"] = sid
    req = urllib.request.Request("http://127.0.0.1:%d/mcp" % PORT, data=data,
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", "replace")
        ctype = r.headers.get("Content-Type", "")
        new_sid = r.headers.get("Mcp-Session-Id") or sid
    msg = None
    if "text/event-stream" in ctype:
        for line in raw.splitlines():
            if line.startswith("data:"):
                try:
                    j = json.loads(line[5:].strip())
                except ValueError:
                    continue
                if "id" in j or "error" in j:
                    msg = j
    elif raw.strip():
        msg = json.loads(raw)
    return msg, new_sid

n = 0
sid = None
n += 1
msg, sid = post({"jsonrpc": "2.0", "id": n, "method": "initialize",
                 "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                            "clientInfo": {"name": "dump-v3", "version": "1"}}}, None, 30)
assert msg and "result" in msg, msg
try:
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid, 10)
except Exception:
    pass

def call(toolset, tool, args, timeout=40):
    global n, sid
    n += 1
    msg, sid = post({"jsonrpc": "2.0", "id": n, "method": "tools/call",
                     "params": {"name": "call_tool",
                                "arguments": {"toolset_name": toolset,
                                              "tool_name": tool,
                                              "arguments": args}}}, sid, timeout)
    if msg is None:
        raise RuntimeError("empty response")
    if "error" in msg:
        raise RuntimeError(json.dumps(msg["error"])[:300])
    res = msg["result"]
    return json.loads(res["content"][0]["text"])

SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

PATTERNS = [
    "LevelBorder", "Потолок", "Дверь", "К02_", "К06_", "К01_", "К05_",
    "П_Вода", "П_Бассейн", "П_Канал", "Магистраль",
    "К03_", "К04_", "К07_", "К08_", "К10_", "К11_", "К12_", "К13_", "К14_",
    "АМ_",
]

seen = {}
t0 = time.time()
for pat in PATTERNS:
    try:
        res = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})
    except Exception as e:
        log(f"FIND-FAIL {pat}: {str(e)[:150]}")
        continue
    refs = res["returnValue"]
    new = [r for r in refs if r["refPath"] not in seen]
    log(f"PATTERN {pat}: refs={len(refs)} new={len(new)} elapsed={time.time()-t0:.0f}s")
    for ref in new:
        rp = ref["refPath"]
        try:
            lab = call(ACT, "get_label", {"actor": {"refPath": rp}}, 20)["returnValue"]
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": rp}, "only_colliding_components": False}, 20)["returnValue"]
        except Exception as e:
            log(f"  ERR {rp}: {str(e)[:120]}")
            continue
        seen[rp] = {"label": lab, "min": b["min"], "max": b["max"]}
        if len(seen) % 200 == 0:
            log(f"  progress: {len(seen)}, {time.time()-t0:.0f}s")

out = r"E:\Games-with-AI\Renova 5.8\Scripts\m4_struct_2026-11-14.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(list(seen.values()), f, ensure_ascii=False, indent=1)
log(f"TOTAL: {len(seen)} in {time.time()-t0:.0f}s")
LOG.close()
print("DONE", len(seen))
