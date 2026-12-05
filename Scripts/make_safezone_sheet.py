from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"E:\Games-with-AI\Renova 5.8")
PREVIEWS = ROOT / "Reference" / "SafeZone" / "previews"
OUT = ROOT / "Reference" / "SafeZone" / "safezone_models_sheet.jpg"
files = sorted(PREVIEWS.glob("*.png"))
cols, thumb_w, thumb_h, label_h = 6, 200, 130, 30
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), (22, 24, 27))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 14)
for i, path in enumerate(files):
    x = (i % cols) * thumb_w
    y = (i // cols) * (thumb_h + label_h)
    image = Image.open(path).convert("RGB")
    image.thumbnail((thumb_w - 8, thumb_h - 8))
    sheet.paste(image, (x + (thumb_w - image.width) // 2, y + (thumb_h - image.height) // 2))
    label = path.stem.replace("SM_", "").replace("sM_", "")
    draw.text((x + 6, y + thumb_h + 5), label[:28], font=font, fill=(235, 235, 235))
sheet.save(OUT, quality=88)
print(OUT, len(files), sheet.size, OUT.stat().st_size)
