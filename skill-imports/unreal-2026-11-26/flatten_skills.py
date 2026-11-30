from pathlib import Path
import shutil

root = Path(__file__).parent / "kevinpbuckley" / "personal" / "github-com-kevinpbuckley-unreal-engine-skills" / "skills"
moved = 0
for category in sorted(path for path in root.iterdir() if path.is_dir()):
    for skill in sorted(path for path in category.iterdir() if path.is_dir()):
        if not (skill / "SKILL.md").is_file():
            continue
        target = root / skill.name
        if target.exists():
            raise RuntimeError(f"Target already exists: {target}")
        shutil.move(str(skill), str(target))
        moved += 1
print(f"Moved {moved} skills into {root}")
