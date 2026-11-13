import json, urllib.request, os, sys

ASSETS = [
    # бочки и канистры
    "Barrel_01", "Barrel_02", "barrel_03", "can_rusted",
    "metal_jerrycan", "metal_jerrycan_green",
    # ящики
    "old_military_crate", "wooden_military_crate", "wooden_crate_01",
    "wooden_crate_02", "ammo_box",
    # стеллажи
    "worn_metal_rack", "steel_frame_shelves_01",
    # машины-заменители насосов
    "old_military_compressor", "drill_press_01", "portable_generator",
    # лестницы
    "ladder_sectioned_01", "wooden_ladder_02",
    # мелочь
    "metal_stool_01", "oil_tin", "metal_trash_can",
]

OUT = "Models_src"
os.makedirs(OUT, exist_ok=True)

def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))

ok, fail = [], []
for a in ASSETS:
    try:
        files = get(f"https://api.polyhaven.com/files/{a}")
        fbx = files.get("fbx", {})
        url = None
        for res in ("2k", "4k", "1k", "8k"):
            node = fbx.get(res, {}).get("fbx")
            if node and "url" in node:
                url = node["url"]
                break
        if not url:
            print(f"NO FBX: {a}"); fail.append(a); continue
        dst = os.path.join(OUT, f"{a}.fbx")
        if os.path.exists(dst) and os.path.getsize(dst) > 0:
            print(f"SKIP {a}"); ok.append(a); continue
        urllib.request.urlretrieve(url, dst)
        print(f"OK   {a}  {os.path.getsize(dst)//1024} KB")
        ok.append(a)
    except Exception as e:
        print(f"FAIL {a}: {e}")
        fail.append(a)

print(f"\nDONE: {len(ok)} ok, {len(fail)} fail")
