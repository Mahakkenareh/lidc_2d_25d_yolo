from pathlib import Path
import json

config = json.load(open("config.json"))

# how many cases do I have:
n = config["N_CASES"]

# find the path of CT scan directory by counting the dcm files
def pick_ct_series_by_count(case_num: int):
    case_dir = Path(config["LIDC_ROOT"]) / f"LIDC-IDRI-{case_num:04d}"
    series_dirs = []
    for d in case_dir.rglob("*"):
        if d.is_dir():
            dcms = list(d.glob("*.dcm"))
            if dcms:
                series_dirs.append((d, len(dcms)))

    # sort by number of dicoms descending
    series_dirs.sort(key=lambda x: x[1], reverse=True)

    # choose the biggest series
    ct_dir, n_slices = series_dirs[0]

    # get the xml path
    xml_path = str(next(Path(ct_dir).glob("*.xml")))


    return str(ct_dir), xml_path


# add to dictionaries:
dicom_folders = {}
xml_files = {}

for case in range(1,n+1):
    ct_dir, xml_path = pick_ct_series_by_count(case)
    dicom_folders[case] = ct_dir
    xml_files[case] = xml_path

