import json
import shutil
from pathlib import Path
from PIL import Image
from math import floor
from paths import n


config = json.load(open("config.json"))

dataset_path = Path(config["DATASETS_ROOT"]) / "25d_test"
lidc_base = Path(config["LIDC_ROOT"])

train_n = floor(n * 2 / 3)
val_n = floor(n * 1 / 6)
test_cases = {str(i) for i in range(train_n + val_n + 1, n + 1)}

boxes = json.load(open("boxes_merged.json"))

selected_neg = json.load(open("selected_negatives_v3.json"))

(dataset_path / "images" / "test").mkdir(parents=True, exist_ok=True)
(dataset_path / "labels" / "test").mkdir(parents=True, exist_ok=True)

pad = 10
pos_count = 0
neg_count = 0


def to_png25d(p: Path) -> Path:
    return Path(str(p).replace("/png/", "/png25d/"))


# positives
for case, pngs in boxes.items():
    if case not in test_cases:
        continue

    case_num = int(case)

    for png_name, box_list in pngs.items():
        if not box_list:
            continue

        src_2d = lidc_base / f"LIDC-IDRI-{case_num:04d}" / "png" / png_name
        src = to_png25d(src_2d)

        if not src.exists():
            continue

        dst_img = dataset_path / "images" / "test" / png_name
        shutil.copy2(src, dst_img)

        W, H = Image.open(dst_img).size

        lines = []
        for b in box_list:
            x1, y1, x2, y2 = b["coordinates"]

            x1 -= pad
            y1 -= pad
            x2 += pad
            y2 += pad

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

        (dataset_path / "labels" / "test" / (Path(png_name).stem + ".txt")).write_text(
            "\n".join(lines) + ("\n" if lines else "")
        )

        pos_count += 1


# negatives
for case, pngs in selected_neg.items():
    if case not in test_cases:
        continue

    case_num = int(case)

    for png_name, info in pngs.items():
        src_2d = lidc_base / f"LIDC-IDRI-{case_num:04d}" / "png" / png_name
        src = to_png25d(src_2d)

        if not src.exists():
            continue

        dst_img = dataset_path / "images" / "test" / png_name
        shutil.copy2(src, dst_img)

        (dataset_path / "labels" / "test" / (Path(png_name).stem + ".txt")).write_text("")
        neg_count += 1


print(f"2.5D unified test dataset built — positives: {pos_count}, negatives: {neg_count}")

(dataset_path / "data.yaml").write_text("""path: .
train: images/test
val: images/test
test: images/test

names:
  0: nodule
"""
)
