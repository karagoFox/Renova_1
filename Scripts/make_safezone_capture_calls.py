from pathlib import Path
import json

root = Path(r"E:\Games-with-AI\Renova 5.8")
meshes = sorted((root / "Content" / "SafeZone" / "Meshes").glob("*.uasset"))
calls = []
for mesh in meshes:
    calls.append({
        "toolset": "EditorToolset.EditorAppToolset",
        "tool": "CaptureAssetImage",
        "args": {"assetPath": f"/Game/SafeZone/Meshes/{mesh.stem}"},
    })
out = root / "Reference" / "SafeZone" / "capture_calls.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(calls, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {len(calls)} calls to {out}")
