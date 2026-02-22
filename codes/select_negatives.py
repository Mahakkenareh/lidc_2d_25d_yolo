import json, random, math

random.seed(0)

big_boxes = json.load(open("big_boxes.json"))          
negatives = json.load(open("negatives.json"))          

selected_negatives = {}

for case, pos_pngs in big_boxes.items():
    P = len(pos_pngs)  # number of big positive images in this case to find "portion"
    if P == 0:
        continue

    portion = math.ceil(P / 4)

    # get candidate negatives for this case
    cand = negatives.get(case, {})
    ctx0 = [png for png, v in cand.items() if v["context"] == 0]
    ctx1 = [png for png, v in cand.items() if v["context"] == 1]
    ctx2 = [png for png, v in cand.items() if v["context"] == 2]

    random.shuffle(ctx0)
    random.shuffle(ctx1)
    random.shuffle(ctx2)

    need1 = 2 * portion
    need0 = 1 * portion
    need2 = 1 * portion
    total_need = need0 + need1 + need2

    chosen = []

    take1 = ctx1[:need1]
    take0 = ctx0[:need0]
    take2 = ctx2[:need2]

    chosen += take1 + take0 + take2

    # if not enough, fill from remaining negatives (prefer 0, then 2, then 1)
    remaining = [p for p in (ctx0[need0:] + ctx2[need2:] + ctx1[need1:]) if p not in set(chosen)]
    if len(chosen) < total_need:
        chosen += remaining[: (total_need - len(chosen))]

    selected_negatives[case] = {png: {"png_path": cand[png]["png_path"]} for png in chosen}

    print(f"case {int(case):04d}: P={P}, portion={portion}, selected_neg={len(chosen)}")

json.dump(selected_negatives, open("selected_negatives.json", "w"), indent=2)
