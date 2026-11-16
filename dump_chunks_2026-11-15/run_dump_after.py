# -*- coding: utf-8 -*-
"""Оркестратор съёмки дампа: гоняет чанки через ue-mcp.py, пул 4 воркера, ретрай ×2."""
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "out_after"
OUT.mkdir(exist_ok=True)
UE_MCP = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"

jobs = json.loads((BASE / "chunks_manifest.json").read_text(encoding="utf-8"))
only = set(sys.argv[1:])

log_lock = threading.Lock()

def log(msg):
    with log_lock:
        print(time.strftime("%H:%M:%S"), msg, flush=True)

def parse_chunk(txt):
    """ue-mcp.py печатает JSON-строку (иногда вложенную в returnValue) — достаём dict чанка."""
    try:
        s = json.loads(txt)
    except Exception:
        return None
    if isinstance(s, dict) and isinstance(s.get("returnValue"), str):
        s = s["returnValue"]
    if isinstance(s, str):
        try:
            s = json.loads(s)
        except Exception:
            return None
    if isinstance(s, dict) and "actors" in s and "count" in s:
        return s
    return None

def run_job(job):
    out_file = OUT / f"{job['name']}.json"
    cmd = [sys.executable, UE_MCP, "--timeout", "580", "call",
           "ProgrammaticToolset", "execute_tool_script", f"@{job['args']}"]
    last = ""
    for attempt in (1, 2, 3):
        try:
            p = subprocess.run(cmd, capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=600)
            txt = p.stdout or ""
            last = txt
            chunk = parse_chunk(txt)
            if p.returncode == 0 and chunk is not None:
                out_file.write_text(json.dumps(chunk, ensure_ascii=False), encoding="utf-8")
                log(f"[OK] {job['name']} attempt {attempt} ({chunk['count']} actors)")
                return True
            log(f"[FAIL rc={p.returncode}] {job['name']} attempt {attempt}: {(p.stderr or txt)[-250:]}")
        except subprocess.TimeoutExpired:
            log(f"[TIMEOUT] {job['name']} attempt {attempt}")
        time.sleep(3)
    out_file.write_text(last, encoding="utf-8")
    log(f"[GIVEUP] {job['name']}")
    return False

q = queue.Queue()
for j in jobs:
    if only and j["name"] not in only:
        continue
    q.put(j)

results = {}

def worker():
    while True:
        try:
            job = q.get_nowait()
        except queue.Empty:
            return
        results[job["name"]] = run_job(job)
        q.task_done()

threads = [threading.Thread(target=worker, daemon=True) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
ok = sum(1 for v in results.values() if v)
log(f"DONE {ok}/{len(results)}")
sys.exit(0 if ok == len(results) else 1)
