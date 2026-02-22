from pathlib import Path
import numpy as np
from PIL import Image
from paths import n
import json

config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])

for case in range(1, n + 1):
    case_dir = base_path / f"LIDC-IDRI-{case:04d}"
    src_dir = case_dir / "png"
    out_dir = case_dir / "png25d"
    out_dir.mkdir(exist_ok=True)

    m = {}
    for p in src_dir.glob("*.png"):
        s = int(p.stem.split("-")[1])
        m[s] = p

    slices = sorted(m)
    if not slices:
        continue

    for i, s in enumerate(slices):
        prev_s = slices[i - 1] if i > 0 else s
        next_s = slices[i + 1] if i < len(slices) - 1 else s

        a = np.array(Image.open(m[prev_s]).convert("L"))
        b = np.array(Image.open(m[s]).convert("L"))
        c = np.array(Image.open(m[next_s]).convert("L"))

        rgb = np.stack([a, b, c], axis=-1)
        Image.fromarray(rgb).save(out_dir / m[s].name)

    print(f"case {case:04d} is done")