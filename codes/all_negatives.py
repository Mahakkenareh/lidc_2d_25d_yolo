import json
from pathlib import Path
from paths import n

config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])
window = 10  # 10 pictures before and after selected picture will be checked

flags = json.load(open("flags.json"))  

negatives = {}

for case in range(1, n + 1):
    c = str(case)
    if c not in flags:
        continue

    png_dir = base_path / f"LIDC-IDRI-{case:04d}" / "png"

    # slice_num -> flag  
    slice_flag = {}
    for png_name, flag in flags[c].items():
        try:
            s = int(png_name.split("-")[1].split(".")[0]) 
            slice_flag[s] = int(flag)
        except:
            continue

    negatives[c] = {}

    # negatives (flag == 0)
    for png_name, flag in flags[c].items():
        if int(flag) != 0:
            continue

        try:
            s = int(png_name.split("-")[1].split(".")[0])
        except:
            continue

        has_big = False
        has_tiny = False

        for t in range(s - window, s + window + 1):
            if t == s or t not in slice_flag:
                continue

            nf = slice_flag[t]
            if nf & 1:      # big exists nearby
                has_big = True
                break
            if nf & 2:      # tiny exists nearby
                has_tiny = True

        context = 1 if has_big else (2 if has_tiny else 0)

        negatives[c][png_name] = {
        "png_path": str(png_dir / png_name),
        "context": context
        }

    print(f"negatives built for case {case:04d}  (count={len(negatives[c])})")

json.dump(negatives, open("negatives.json", "w"), indent=2)
