from pathlib import Path
import json
import re
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

OUT = Path(r"E:\Games-with-AI\Renova 5.8\Reference\Fab")
OUT.mkdir(parents=True, exist_ok=True)
ITEMS = {
    "01_industrial_props": "https://www.fab.com/listings/5cb0207a-22dc-4e39-8405-f6edd1dfbd81",
    "02_abandoned_props": "https://www.fab.com/listings/3cdc8b67-fcdf-43bc-a7bc-944541be2b00",
    "03_warehouse_essentials": "https://www.fab.com/listings/a54e6a71-41bf-4e43-a30e-b6d0abf3ff2e",
    "04_air_duct_kit": "https://www.fab.com/listings/bdd899c9-04ea-428f-847b-d1012854803c",
    "05_purification_coupling": "https://www.fab.com/listings/f33b6b4f-0746-442a-82af-3d00e0ca0b01",
    "06_ducts_cloth": "https://www.fab.com/listings/ae0c851c-4667-4a0c-b95f-b99457c6864f",
    "07_cable_reel_small": "https://www.fab.com/listings/310043a5-3535-4679-90a4-f1a7628a3237",
    "08_cable_reel_large": "https://www.fab.com/listings/09bca95b-2b4c-4db3-a08f-56c025e88451",
    "09_factory_hall_sampler": "https://www.fab.com/listings/c6bb7920-0b3f-4138-8adc-421125c94f3b",
}
HEADERS = {"User-Agent": "Mozilla/5.0"}
metadata = []
for key, url in ITEMS.items():
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        def meta(prop):
            tag = soup.find("meta", property=prop) or soup.find("meta", attrs={"name": prop})
            return tag.get("content", "") if tag else ""
        title = meta("og:title")
        image_url = meta("og:image")
        record = {"key": key, "url": url, "title": title, "image_url": image_url}
        if image_url:
            image_response = requests.get(image_url, headers=HEADERS, timeout=30)
            image_response.raise_for_status()
            image = Image.open(BytesIO(image_response.content)).convert("RGB")
            image.thumbnail((1200, 900))
            image_path = OUT / f"{key}.jpg"
            image.save(image_path, quality=90)
            record["image_path"] = str(image_path)
            record["image_size"] = list(image.size)
        metadata.append(record)
        print(json.dumps(record, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"key": key, "error": str(exc)}, ensure_ascii=False))
(OUT / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

# Contact sheet for visual comparison only; these are source previews, not game assets.
thumb_w, thumb_h, label_h = 420, 300, 48
cols = 3
rows = (len(metadata) + cols - 1) // cols
sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), (25, 27, 30))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 18)
for index, record in enumerate(metadata):
    if "image_path" not in record:
        continue
    x = (index % cols) * thumb_w
    y = (index // cols) * (thumb_h + label_h)
    image = Image.open(record["image_path"]).convert("RGB")
    image.thumbnail((thumb_w - 12, thumb_h - 12))
    px = x + (thumb_w - image.width) // 2
    py = y + (thumb_h - image.height) // 2
    sheet.paste(image, (px, py))
    draw.text((x + 10, y + thumb_h + 10), record["key"], font=font, fill=(235, 235, 235))
sheet_path = OUT / "fab_candidates_sheet.jpg"
sheet.save(sheet_path, quality=90)
print(f"SHEET={sheet_path} SIZE={sheet.size}")
