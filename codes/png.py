from pathlib import Path
import pydicom
import numpy as np
from PIL import Image
import json
from paths import dicom_folders, n

# create the dictionary for mapping dcm to png
dcm_to_png = {}

for case in range(1,n+1):
    dcm_to_png[case] = {}


config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])

def dicom_to_png(ds):
    img = ds.pixel_array.astype(np.float32)
    img = (img - img.min()) / (img.max() - img.min() + 1e-6) * 255
    return img.astype("uint8")

bad_files = []  # store paths that fail

for case, ct_dir in dicom_folders.items():
    ct_dir = Path(ct_dir)
    png_dir = base_path / f"LIDC-IDRI-{case:04d}" / "png"
    png_dir.mkdir(exist_ok=True)

    for dcm in ct_dir.glob("*.dcm"):
        try:
            ds = pydicom.dcmread(dcm)
            slice_num = int(getattr(ds, "InstanceNumber", 0))
            png_name = f"{case:04d}-{slice_num:03d}.png"

            Image.fromarray(dicom_to_png(ds)).save(png_dir / png_name)

            uid = str(getattr(ds, "SOPInstanceUID", dcm.name))
            dcm_to_png[case][uid] = png_name

        except Exception as e:
            bad_files.append((case, str(dcm), str(e)))
            continue

    print(f"case {case:04d} done")

# the results of this script is stored in "version0" and it is not used for 4 models (it is the first idea and png_hu.py works better) 
output_dir = Path(__file__).parent / "version0"
output_dir.mkdir(exist_ok=True)

json.dump(dcm_to_png, open(output_dir / "dcm_to_png.json", "w"), indent=2)

# some picts will be ignored cause they are bad files.
json.dump(bad_files, open(output_dir / "bad_dicoms.json", "w"), indent=2)
 