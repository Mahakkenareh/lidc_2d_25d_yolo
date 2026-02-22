import json
import xml.etree.ElementTree as ET
from paths import xml_files, n

dcm_to_png = json.load(open("dcm_to_png.json"))  
boxes= {}

for case in range(1, n + 1):
    c = str(case)
    xml_path = xml_files.get(case)
    if not xml_path:
        continue

    boxes[c] = {}

    tree = ET.parse(xml_path)
    root = tree.getroot()

    # remove namespace
    for e in root.iter():
        if "}" in e.tag:
            e.tag = e.tag.split("}", 1)[1]

    m = dcm_to_png.get(c, {})  # UID -> png name

    for r, session in enumerate(root.findall(".//readingSession"), 1):
        for j, nodule in enumerate(session.findall(".//unblindedReadNodule"), 1):

            roi_infos = []
            for roi in nodule.findall(".//roi"):
                uid = (roi.findtext("imageSOP_UID") or "").strip()
                if uid in m:                          
                    roi_infos.append((m[uid], roi))   # (png_name, roi)

            if not roi_infos:
                continue

            png_set = {png for png, _ in roi_infos}
            size = "big" if len(png_set) >= 3 else "tiny"
            nodule_id = f"case{case:04d}_r{r}_n{j}"

            for png, roi in roi_infos:
                xs, ys = [], []
                for em in roi.findall(".//edgeMap"):
                    x = em.findtext("xCoord")
                    y = em.findtext("yCoord")
                    if x and y:
                        xs.append(int(float(x)))
                        ys.append(int(float(y)))

                if xs:
                    boxes[c].setdefault(png, []).append({
                        "coordinates": (min(xs), min(ys), max(xs), max(ys)),
                        "size": size,
                        "nodule_id": nodule_id,
                        "radiologist": r,
                    })

    print(f"boxes collected for case {case:04d}")

json.dump(boxes, open("boxes.json", "w"), indent=2)
