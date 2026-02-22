import json, random, math
random.seed(0)

boxes = json.load(open("boxes_merged.json"))    
negatives = json.load(open("negatives.json"))    

selected = {}

for case, pngs in boxes.items():
    pos_pngs = [png for png, blist in pngs.items() if blist]
    p = len(pos_pngs)
    if p == 0:
        continue

    cand = negatives.get(case, {})
    ctx0 = [p for p, v in cand.items() if v["context"] == 0]
    ctx1 = [p for p, v in cand.items() if v["context"] == 1]
    ctx2 = [p for p, v in cand.items() if v["context"] == 2]

    random.shuffle(ctx0); random.shuffle(ctx1); random.shuffle(ctx2)

    n1 = min(len(ctx1), math.ceil(0.50 * p))
    n0 = min(len(ctx0), math.ceil(0.25 * p))
    n2 = min(len(ctx2), p - n1 - n0)

    chosen = ctx1[:n1] + ctx0[:n0] + ctx2[:n2]

    if len(chosen) < p:
        rest = [p for p in (ctx1[n1:] + ctx0[n0:] + ctx2[n2:]) if p not in set(chosen)]
        chosen += rest[: (p - len(chosen))]

    selected[case] = {p: {"png_path": cand[p]["png_path"]} for p in chosen}

    print(f"case {int(case):04d}: positives={p}, selected_neg={len(chosen)}")

json.dump(selected, open("selected_negatives_v3.json", "w"), indent=2)
print("selected_negatives_v3.json is saved")