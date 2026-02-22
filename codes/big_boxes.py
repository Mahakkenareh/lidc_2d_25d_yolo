import json
from pathlib import Path

config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])

merged = json.load(open("boxes_merged.json"))
big_boxes = {}

for case, pngs in merged.items():
    out = {}
    for png, blist in pngs.items():
        big_only = [b for b in blist if b.get("size") == "big"]
        if not big_only:
            continue

        out[png] = {
            "png_path": str(base_path / f"LIDC-IDRI-{int(case):04d}" / "png" / png),
            "boxes": [{"coordinates": b["coordinates"]} for b in big_only]
        }

    if out:
        big_boxes[case] = out

json.dump(big_boxes, open("big_boxes.json", "w"), indent=2)
print("big_boxes.json is saved")