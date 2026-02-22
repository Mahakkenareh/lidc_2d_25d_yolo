import json
from pathlib import Path

out = Path("results.json")

versions = [
    {
        "name": "2d_last",
        "png_type": "2D",
        "dataset_yaml": "/home/mahak/Desktop/dataset/data.yaml",
        "run_dir": "/home/mahak/Desktop/Project/runs/detect/train3",
        "best_pt": "/home/mahak/Desktop/models/2d_best.pt",
        "settings": {"epochs": 100, "batch": 8, "imgsz": 640, "device": "cpu"},
        "val":  {"images": 329, "labels": 206, "P": 0.724, "R": 0.432, "mAP50": 0.533, "mAP50_95": 0.310},
        "original_test": {"images": 342, "labels": 206, "P": 0.733, "R": 0.461, "mAP50": 0.542, "mAP50_95": 0.312},
        "v3_test": {"images": 404, "labels": 261, "P": 0.649, "R": 0.333, "mAP50": 0.371, "mAP50_95": 0.101},
    },
    {
        "name": "25d_v1",
        "png_type": "2.5D",
        "dataset_yaml": "/home/mahak/Desktop/dataset_25d/data.yaml",
        "run_dir": "/home/mahak/Desktop/Project/runs/detect/train4",
        "best_pt": "/home/mahak/Desktop/models/25d_v1_best.pt",
        "settings": {"epochs": 60, "batch": 8, "imgsz": 640, "device": "cpu"},
        "val":  {"images": 329, "labels": 206, "P": 0.726, "R": 0.563, "mAP50": 0.611, "mAP50_95": 0.341},
        "original_test": {"images": 342, "labels": 206, "P": 0.720, "R": 0.524, "mAP50": 0.588, "mAP50_95": 0.331},
        "v3_test": {"images": 404, "labels": 261, "P": 0.727, "R": 0.375, "mAP50": 0.441, "mAP50_95": 0.128},
    },
    {
        "name": "25d_v2",
        "png_type": "2.5D",
        "dataset_yaml": "/home/mahak/Desktop/dataset_25d_v2/data.yaml",
        "run_dir": "/home/mahak/Desktop/Project/runs/detect/train25d_v2",
        "best_pt": "/home/mahak/Desktop/models/25d_v2_best.pt",
        "settings": {"epochs_planned": 150, "epochs_stopped": 118, "batch": 4, "imgsz": 740, "device": "cpu"},
        "val":  {"images": 759, "labels": 354, "P": 0.664, "R": 0.592, "mAP50": 0.631, "mAP50_95": 0.374},
        "original_test": {"images": 606, "labels": 261, "P": 0.779, "R": 0.425, "mAP50": 0.536, "mAP50_95": 0.299},
        "v3_test": {"images": 404, "labels": 261, "P": 0.715, "R": 0.475, "mAP50": 0.564, "mAP50_95": 0.314},
    },
    {
        "name": "25d_v3",
        "png_type": "2.5D",
        "dataset_yaml": "/home/mahak/Desktop/dataset_25d_v3/data.yaml",
        "run_dir": "/home/mahak/Desktop/Project/runs/detect/train25d_v3",
        "best_pt": "/home/mahak/Desktop/models/25d_v3_best.pt",
        "settings": {"epochs": 100, "batch": 4, "imgsz": 740, "device": "cpu"},
        "val":  {"images": 506, "labels": 354, "P": 0.683, "R": 0.610, "mAP50": 0.651, "mAP50_95": 0.389},
        "original_test": {"images": 404, "labels": 261, "P": 0.638, "R": 0.528, "mAP50": 0.561, "mAP50_95": 0.315},
        "v3_test": {"images": 404, "labels": 261, "P": 0.638, "R": 0.528, "mAP50": 0.561, "mAP50_95": 0.315},
    },
]

json.dump(versions, open(out, "w"), indent=2)
print("saved:", out.resolve())