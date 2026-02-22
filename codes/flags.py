from pathlib import Path
import json
import xml.etree.ElementTree as ET
from paths import xml_files, n

dcm_to_png = json.load(open("dcm_to_png.json"))

config = json.load(open("config.json"))
base_path = Path(config["LIDC_ROOT"])

flags = {}

# init all png flags = 0 (0  means no nodule or negative)
for case in range(1, n + 1):
    c = str(case)
    flags[c] = {}
    png_path = base_path / f"LIDC-IDRI-{case:04d}" / "png"
    for p in png_path.glob("*.png"):
        flags[c][p.name] = 0

# parse XML and update flags to 1,2,3 (1: big, 2: tiny 3: both)
big = 1
tiny = 2
for case in range(1, n + 1):
    c = str(case)
    xml_path = xml_files.get(case)
    if not xml_path:
        continue

    tree = ET.parse(xml_path)
    root = tree.getroot()

    # remove namespace (so tags match your .findall paths)
    for elem in root.iter():
        if '}' in elem.tag:
            elem.tag = elem.tag.split('}', 1)[1]


    # each readingSession = one radiologist
    for session in root.findall(".//readingSession"):
        # each unblindedReadNodule = one nodule 
        for nodule in session.findall(".//unblindedReadNodule"):
            pngs = set()

            # each roi corresponds to one slice of that nodule
            for roi in nodule.findall(".//roi"):
                uid_elem = roi.find(".//imageSOP_UID")  
                if uid_elem is None or not uid_elem.text:
                    continue
                uid = uid_elem.text.strip()

                # skip missing UIDs (some picts after case 55 have problems & is ignored (bad_dicoms.json))
                if uid not in dcm_to_png.get(c, {}):
                    continue

                pngs.add(dcm_to_png[c][uid])

            if not pngs:
                continue

            bit = big if len(pngs) >= 3 else tiny
            for png_name in pngs:
                if png_name in flags[c]:
                    flags[c][png_name] |= bit

    print(f"flags are set for case {case:04d}")

json.dump(flags, open("flags.json", "w"), indent=2)
