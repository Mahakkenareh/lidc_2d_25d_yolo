import json, shutil
from pathlib import Path
from PIL import Image
from math import floor
from paths import n

config = json.load(open("config.json"))
dataset_path = Path(config["DATASETS_ROOT"]) / "dataset_25d_v2"

# auto split by n
train_n = floor(n * 2/3)
val_n   = floor(n * 1/6)

case_to_split = {}
for i in range(1, n + 1):
    if i <= train_n:
        case_to_split[str(i)] = "train"
    elif i <= train_n + val_n:
        case_to_split[str(i)] = "val"
    else:
        case_to_split[str(i)] = "test"

boxes = json.load(open("boxes_merged.json"))  # all boxes (tiny+big)
selected_neg = json.load(open("selected_negatives_v2.json"))  # new negatives

# create folders
for sp in ["train", "val", "test"]:
    (dataset_path / "images" / sp).mkdir(parents=True, exist_ok=True)
    (dataset_path / "labels" / sp).mkdir(parents=True, exist_ok=True)

pos_count = 0
neg_count = 0

def to_png25d(p):
    return Path(str(p).replace("/png/", "/png25d/"))

# positives
for case, pngs in boxes.items():
    split = case_to_split.get(case)
    if not split:
        continue

    for png_name, box_list in pngs.items():
        if not box_list:
            continue 

        # build source path from LIDC structure
        case_num = int(case)
        src = Path("/home/mahak/Desktop/manifest-1600709154662/LIDC-IDRI") / f"LIDC-IDRI-{case_num:04d}" / "png" / png_name
        src = to_png25d(src)

        if not src.exists():
            continue

        dst_img = dataset_path / "images" / split / png_name
        shutil.copy2(src, dst_img)

        W, H = Image.open(dst_img).size

        lines = []
        pad = 10

        for b in box_list:
            x1, y1, x2, y2 = b["coordinates"]

            x1 -= pad; y1 -= pad
            x2 += pad; y2 += pad

            x1 = max(0, min(x1, W - 1))
            x2 = max(0, min(x2, W - 1))
            y1 = max(0, min(y1, H - 1))
            y2 = max(0, min(y2, H - 1))

            if x2 <= x1 or y2 <= y1:
                continue

            cx = ((x1 + x2) / 2) / W
            cy = ((y1 + y2) / 2) / H
            bw = (x2 - x1) / W
            bh = (y2 - y1) / H

            lines.append(f"0 {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}")

        (dataset_path / "labels" / split / (Path(png_name).stem + ".txt")).write_text(
            "\n".join(lines) + ("\n" if lines else "")
        )

        pos_count += 1

# negatives
for case, pngs in selected_neg.items():
    split = case_to_split.get(case)
    if not split:
        continue

    for png_name, info in pngs.items():
        src = to_png25d(info["png_path"])
        if not src.exists():
            continue

        dst_img = dataset_path / "images" / split / png_name
        shutil.copy2(src, dst_img)

        (dataset_path / "labels" / split / (Path(png_name).stem + ".txt")).write_text("")
        neg_count += 1

print(f"dataset built — positives: {pos_count}, negatives: {neg_count}")

(dataset_path / "data.yaml").write_text(f"""path: {dataset_path}
train: images/train
val: images/val
test: images/test

names:
  0: nodule
""")

print("data.yaml is written")