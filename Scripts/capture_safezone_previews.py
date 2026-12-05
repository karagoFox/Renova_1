from pathlib import Path
import subprocess
import shutil

ROOT = Path(r"E:\Games-with-AI\Renova 5.8")
UE_MCP = Path(r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py")
OUT = ROOT / "Reference" / "SafeZone" / "previews"
MESHES = ROOT / "Content" / "SafeZone" / "Meshes"
OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*.png"):
    old.unlink()

results = []
for mesh_file in sorted(MESHES.glob("*.uasset")):
    name = mesh_file.stem
    args = '{"assetPath":"/Game/SafeZone/Meshes/%s"}' % name
    before = set(OUT.glob("*.png"))
    proc = subprocess.run(
        ["python", str(UE_MCP), "--out", str(OUT), "call", "EditorToolset.EditorAppToolset", "CaptureAssetImage", args],
        cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
    )
    new = sorted(set(OUT.glob("*.png")) - before, key=lambda p: p.stat().st_mtime)
    target = OUT / f"{name}.png"
    if proc.returncode == 0 and new:
        newest = new[-1]
        if newest != target:
            newest.rename(target)
        # Remove duplicate images created by earlier calls with the same second-based filename.
        for duplicate in sorted(set(OUT.glob("*.png")) - {target}, key=lambda p: p.stat().st_mtime):
            if duplicate.name.startswith("CaptureAssetImage"):
                duplicate.unlink(missing_ok=True)
        results.append({"name": name, "ok": True, "file": str(target), "size": target.stat().st_size})
    else:
        results.append({"name": name, "ok": False, "error": proc.stdout[-1000:] + proc.stderr[-1000:]})

print("CAPTURED", sum(1 for r in results if r["ok"]), "OF", len(results))
for result in results:
    if not result["ok"]:
        print("ERROR", result)
print("DONE", OUT)
