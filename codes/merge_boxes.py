import json

iou_t = 0.30          # IoU threshold for big boxes
tiny_dist = 12        # pixel distance threshold for tiny boxes 

boxes = json.load(open("boxes.json"))
merged = {}

for case, pngs in boxes.items():
    merged[case] = {}

    for png, box_list in pngs.items():
        if not box_list:
            merged[case][png] = []
            continue

        coords = [tuple(b["coordinates"]) for b in box_list]
        used = [False] * len(box_list)
        new_boxes = []

        for i in range(len(box_list)):
            if used[i]:
                continue

            group = [i]
            used[i] = True

            changed = True
            while changed:
                changed = False

                for j in range(len(box_list)):
                    if used[j]:
                        continue

                    for k in group:
                        ax1, ay1, ax2, ay2 = coords[j]
                        bx1, by1, bx2, by2 = coords[k]

                        size_j = box_list[j]["size"]
                        size_k = box_list[k]["size"]

                        # tiny: merge by center-distance (tiny_dist)
                        if size_j == "tiny" and size_k == "tiny":
                            acx = (ax1 + ax2) / 2
                            acy = (ay1 + ay2) / 2
                            bcx = (bx1 + bx2) / 2
                            bcy = (by1 + by2) / 2

                            dx = acx - bcx
                            dy = acy - bcy

                            if (dx * dx + dy * dy) <= (tiny_dist * tiny_dist):
                                used[j] = True
                                group.append(j)
                                changed = True
                                break

                        # big: merge by IoU threshold
                        else:
                            ix1, iy1 = max(ax1, bx1), max(ay1, by1)
                            ix2, iy2 = min(ax2, bx2), min(ay2, by2)
                            iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
                            inter = iw * ih

                            area_a = (ax2 - ax1) * (ay2 - ay1)
                            area_b = (bx2 - bx1) * (by2 - by1)
                            iou = inter / (area_a + area_b - inter + 1e-9)

                            if iou >= iou_t:
                                used[j] = True
                                group.append(j)
                                changed = True
                                break

            # merge coordinates
            xs1 = [coords[k][0] for k in group]
            ys1 = [coords[k][1] for k in group]
            xs2 = [coords[k][2] for k in group]
            ys2 = [coords[k][3] for k in group]

            # set merged size: if any member is big: big, else: tiny
            merged_size = "tiny"
            for k in group:
                if box_list[k]["size"] == "big":
                    merged_size = "big"
                    break

            new_boxes.append({
                "coordinates": (min(xs1), min(ys1), max(xs2), max(ys2)),
                "size": merged_size
            })

        merged[case][png] = new_boxes

json.dump(merged, open("boxes_merged.json", "w"), indent=2)
print("boxes merged and saved")