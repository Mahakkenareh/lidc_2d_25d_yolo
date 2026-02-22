from pathlib import Path
import json
import pydicom
import numpy as np
from PIL import Image
from paths import dicom_folders, n

config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])

WL, WW = -600, 1500  # lung window
low, high = WL - WW / 2, WL + WW / 2

dcm_to_png = {str(case): {} for case in range(1, n + 1)}
bad_files = []

for case, ct_dir in dicom_folders.items():
    ct_dir = Path(ct_dir)
    png_dir = base_path / f"LIDC-IDRI-{case:04d}" / "png"
    png_dir.mkdir(exist_ok=True)

    for dcm in ct_dir.glob("*.dcm"):
        try:
            ds = pydicom.dcmread(dcm)
            img = ds.pixel_array.astype(np.float32)

            slope = float(getattr(ds, "RescaleSlope", 1.0))
            intercept = float(getattr(ds, "RescaleIntercept", 0.0))
            hu = img * slope + intercept

            hu = np.clip(hu, low, high)
            hu = (hu - low) / (high - low) * 255.0
            hu = hu.astype(np.uint8)

            slice_num = int(getattr(ds, "InstanceNumber", 0))
            png_name = f"{case:04d}-{slice_num:03d}.png"

            Image.fromarray(hu).save(png_dir / png_name)

            uid = str(getattr(ds, "SOPInstanceUID", dcm.name))
            dcm_to_png[str(case)][uid] = png_name

        except Exception as e:
            bad_files.append((case, str(dcm), str(e)))
            continue

    print(f"HU PNGs done for case {case:04d}")

json.dump(dcm_to_png, open("dcm_to_png.json", "w"), indent=2)
json.dump(bad_files, open("bad_dicoms.json", "w"), indent=2)
