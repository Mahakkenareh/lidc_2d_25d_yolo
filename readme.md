# LIDC Nodule Detection — A Comparative 2D vs 2.5D YOLO Study

## Project Overview

This project is a study of lung nodule detection on the **[LIDC-IDRI](https://www.cancerimagingarchive.net/collection/lidc-idri/)** dataset using YOLO-based object detection models. The main goal of this project was to see how different ways of representing the images and organizing the dataset affect detection performance.

The study includes **four model versions**:

* **2D Model** — trained on single CT slices  
* **2.5D Version 1** — three consecutive slices stacked as RGB channels (big nodules only)  
* **2.5D Version 2** — big + tiny nodules, increased negative samples, larger image resolution  
* **2.5D Version 3** — balanced big + tiny nodules with optimized negative sampling  

---

## Why This Project?

Lung nodules are often small and difficult to detect, particularly in early stages.  

Traditional 2D slice-based methods do not consider the relationship between neighboring CT slices, while full 3D approaches require much more computation and memory, making them more expensive and complex to use.

This project explores a balanced solution between the two approaches:

* **2D representation** — A simple, efficient, and lightweight starting point.  
* **2.5D representation** — It includes some spatial information from neighboring slices without needing a full 3D model.
  
The main goal was to find out whether using information from neighboring slices can improve detection performance compared to using only single 2D slices.

---

## Why Four Models?

Each version was created to test a specific idea:

| Version | Main Idea |
| ------- | --------- |
| 2D | Baseline model using only big nodules |
| 2.5D v1 | Add information from neighboring slices (big nodules only)|
| 2.5D v2 | Add tiny nodules + increase negatives (2× positives) + larger resolution |
| 2.5D v3 | Balanced design: big + tiny nodules with optimized negative ratio |

This structured progression allowed analysis of:

* The impact of spatial context (2D vs 2.5D)
* The effect of including tiny nodules
* The influence of negative sampling ratio
* The impact of higher image resolution

---

## Best Performing Model

Among all versions, **2.5D Version 3** achieved the best overall balance between:

* Precision  
* Recall  
* mAP50  
* mAP50-95  

All models were evaluated on the same test dataset to ensure a fair comparison. Version 3 achieved the best balance between detecting nodules correctly and avoiding false positives.

---

## Results Visualization

To view detailed metrics and compare all models interactively, run:

```bash
streamlit run ui.py
```

The dashboard provides:

* Per-model validation and test results  
* Unified test comparison (same dataset used for all models)  
* Comparison tables (Precision, Recall, mAP50, mAP50-95)  

---

## Running the Results Dashboard

This repository includes an interactive Streamlit dashboard for viewing and comparing model performance.

The dashboard uses the precomputed metrics stored in `results.json`.  
You do not need the LIDC dataset to run the dashboard.

---

### 1. Create a Virtual Environment (Recommended)

It is recommended to use a virtual environment to avoid dependency conflicts.

Create a virtual environment in the codes directory:

```bash
python -m venv venv
```

Activate it:

Linux / macOS:
```bash
source venv/bin/activate
```

Windows:
```bash
venv\Scripts\activate
```

---

### 2. Install Required Packages

Install all required dependencies using:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes:

- numpy
- pandas
- matplotlib
- Pillow
- pydicom
- streamlit
- ultralytics

---

### 3. Run the Dashboard

Execute:

```bash
streamlit run ui.py
```

Streamlit will launch a local server and open the dashboard in your browser.

---

### Dashboard Overview

The dashboard provides:

- Individual model pages:
  - Validation results
  - Original test results
  - Unified test results

- A comparison page:
  - Side-by-side evaluation metrics
  - Unified test comparison across all models

---

### Unified Test Explanation

To ensure fair comparison, all models were evaluated on the same test dataset.

For the 2D model, we created a matching 2D version of the Version 3 test dataset using the same slices and cases. This makes sure all models were evaluated under the same conditions across:

- 2D
- 2.5D Version 1
- 2.5D Version 2
- 2.5D Version 3

The dashboard allows quick inspection of performance differences without rebuilding datasets or retraining models.

---

## Configuration

Before running preprocessing or dataset-building scripts, you must edit the `config.json` file according to your local environment.

Open `config.json` and modify the paths as needed.

---

### Parameter Description

#### LIDC_ROOT

Path to the root directory of the **[LIDC-IDRI](https://www.cancerimagingarchive.net/collection/lidc-idri/)** dataset.

The expected structure is:

```
LIDC-IDRI/
├── LIDC-IDRI-0001/
├── LIDC-IDRI-0002/
├── ...
```

Each case folder should contain:
- DICOM files
- Corresponding XML annotation file

---

#### N_CASES

Number of cases to process.

In this project, experiments were conducted on the first 60 cases:

```json
"N_CASES": 60
```

You may increase this value if you want to use more cases.

---

#### DATASETS_ROOT

Directory where generated YOLO datasets will be created.

For example:

```json
"DATASETS_ROOT": "/home/user/Desktop"
```

The following datasets will be automatically created inside this directory:

- dataset_2d
- dataset_25d
- dataset_25d_v2
- dataset_25d_v3
- 2d_test
- 25d_test

---

## Dataset Generation and YOLO Preparation

After configuring `config.json`, you can generate the datasets required for training or testing the models.

This section explains the preprocessing pipeline and how to build the YOLO datasets for each version.

---

### 1. Install Required Dependencies

If not already installed:

```bash
pip install -r requirements.txt
```

For YOLO training and evaluation, this project uses **Ultralytics YOLOv8**.

---

### 2. Preprocessing Pipeline (Required Before Dataset Creation)

The following steps must be executed in order:

#### Step 1 — Convert DICOM to PNG (HU-based)

```bash
python png_hu.py
```

This:
- Converts CT DICOM slices to PNG using Hounsfield Unit windowing (HU)
- Saves images inside each case folder
- Creates `dcm_to_png.json`

---

#### Step 2 — Extract Bounding Boxes from XML

```bash
python boxes.py
```

This:
- Parses XML annotations
- Extracts bounding boxes
- Labels nodules as big or tiny
- Creates `boxes.json`

---

#### Step 3 — Merge Radiologist Annotations

```bash
python merge_boxes.py
```

This:
- Merges overlapping boxes using IoU (big nodules)
- Merges tiny nodules using center-distance
- Creates `boxes_merged.json`

---

#### Step 4 — Generate Slice Flags

```bash
python flags.py
```

This:
- Labels each slice as:
  - 0 → negative
  - 1 → big
  - 2 → tiny
  - 3 → both big and tiny

- Creates `flags.json`.

---

#### Step 5 — Build Negative Candidates

```bash
python all_negatives.py
```

This:
- Identifies valid negative slices
- Assigns contextual information
- Creates `negatives.json`

---

### 3. Negative Selection (Depends on Version)

#### For 2D and 2.5D Version 1:

```bash
python select_negatives.py
```

Creates:
```
selected_negatives.json
```

---

#### For 2.5D Version 2:

```bash
python select_negatives_v2.py
```

Creates:
```
selected_negatives_v2.json
```

---

#### For 2.5D Version 3:

```bash
python select_negatives_v3.py
```

Creates:
```
selected_negatives_v3.json
```

---

### 4. Build YOLO Datasets

After preprocessing is complete, build datasets for each version.

---

#### 2D Dataset

```bash
python build_yolo_dataset.py
```

Creates:
```
dataset_2d/
```

---

#### 2.5D Version 1 Dataset

```bash
python png25d.py
python build_yolo_25d_dataset.py
```

Creates:
```
dataset_25d/
```

---

#### 2.5D Version 2 Dataset

```bash
python build_yolo_25d_v2_dataset.py
```

Creates:
```
dataset_25d_v2/
```

---

#### 2.5D Version 3 Dataset

```bash
python build_yolo_25d_v3_dataset.py
```

Creates:
```
dataset_25d_v3/
```

---

### 5. Dataset Structure (YOLO Format)

Each dataset follows standard YOLO format:

```
dataset_name/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
│
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
│
└── data.yaml
```

The datasets are automatically split into:
- Train (2/3)
- Validation (1/6)
- Test (1/6)

---

After dataset generation, you can train or evaluate models using Ultralytics YOLO.

---

## Model Versions and Evaluation

This section describes each model version, its design choices, and how to evaluate the provided trained weights.

All best-performing model weights are located inside the `models/` directory.

---

### 1. 2D Model (2d_last)

**Image Type:** Single CT slice (HU-based PNG)  
**Nodules Used:** Big nodules only  
**Negative Ratio:** 1× positives  
**Image Size:** 640  
**Framework:** YOLOv8  

**Model File:**
```
models/2d_best.pt
```

To evaluate on its dataset:

```bash
yolo detect val model=models/2d_best.pt data=dataset_2d/data.yaml
```

---

### 2. 2.5D Version 1 (25d_v1)

**Image Type:** Three consecutive slices stacked as RGB  
**Nodules Used:** Big nodules only  
**Negative Ratio:** 1× positives  
**Image Size:** 640  

**Model File:**
```
models/25d_v1_best.pt
```

To evaluate:

```bash
yolo detect val model=models/25d_v1_best.pt data=dataset_25d/data.yaml
```

---

### 3. 2.5D Version 2 (25d_v2)

**Image Type:** 2.5D stacked slices  
**Nodules Used:** Big + Tiny nodules  
**Negative Ratio:** 2× positives  
**Image Size:** 740  
**Training Strategy:** Extended training with larger resolution  

**Model File:**
```
models/25d_v2_best.pt
```

To evaluate:

```bash
yolo detect val model=models/25d_v2_best.pt data=dataset_25d_v2/data.yaml
```

---

### 4. 2.5D Version 3 (25d_v3)

**Image Type:** 2.5D stacked slices  
**Nodules Used:** Big + Tiny nodules  
**Negative Ratio:** 1× positives (balanced)  
**Image Size:** 740  

This version achieved the best overall balance between precision and recall.

**Model File:**
```
models/25d_v3_best.pt
```

To evaluate:

```bash
yolo detect val model=models/25d_v3_best.pt data=dataset_25d_v3/data.yaml
```

---

## Unified Test Evaluation

To ensure a fair comparison, all models were evaluated on the same unified test split (the test cases defined in Version 3).

For this purpose, two unified test datasets were generated using the exact same cases and slice indices:

- 2D unified test (single-slice PNG images)
- 2.5D unified test (three consecutive slices stacked into RGB channels)

---

### Generate Unified Test Datasets

Create the 2D unified test dataset:

```bash
python 2d_test.py
```

Create the 2.5D unified test dataset:

```bash
python 25d_test.py
```

These scripts generate:

```
2d_test/
25d_test/
```

Both datasets follow standard YOLO structure and contain only the unified test split.

---

### Evaluate Models on Unified Test

Evaluate the 2D model:

```bash
yolo detect val model=models/2d_best.pt data=2d_test/data.yaml
```

Evaluate a 2.5D model (example: Version 3):

```bash
yolo detect val model=models/25d_v3_best.pt data=25d_test/data.yaml
```

You can replace the model file with:

```
models/25d_v1_best.pt
models/25d_v2_best.pt
models/25d_v3_best.pt
```

---

## Script Description

### 1. png_hu.py

Converts DICOM slices to PNG images using Hounsfield Unit windowing.

Outputs:
- PNG images inside each case folder
- dcm_to_png.json
- bad_dicoms.json

---

### 2. boxes.py

Parses XML annotation files and extracts bounding boxes.

Each nodule is classified as:
- Big 
- Tiny

Outputs:
- boxes.json

---

### 3. merge_boxes.py

Merges overlapping bounding boxes across radiologists.

- Big nodules are merged using IoU threshold.
- Tiny nodules are merged using center-distance threshold.

Outputs:
- boxes_merged.json

---

### 4. flags.py

Assigns slice-level labels:

- 0 → negative
- 1 → big
- 2 → tiny
- 3 → both

Outputs:
- flags.json

---

### 5. all_negatives.py

Identifies valid negative slices and assigns contextual information.

Outputs:
- negatives.json

---

### 6. Negative Selection Scripts

Depending on the model version:

- select_negatives.py → for 2D and 2.5D Version 1
- select_negatives_v2.py → for 2.5D Version 2
- select_negatives_v3.py → for 2.5D Version 3

These scripts balance the number of negative samples.

Outputs:
- selected_negatives.json
- selected_negatives_v2.json
- selected_negatives_v3.json

---

### 7. big_boxes.py

Filters only big nodules.

Used for:
- 2D Model
- 2.5D Version 1

Outputs:
- big_boxes.json

---

### 8. png25d.py

Generates 2.5D images by stacking three consecutive slices into RGB channels.

Used for:
- All 2.5D versions

Creates:
- png25d folders inside each case

---

### 9. Dataset Builders

- build_yolo_dataset.py → 2D dataset
- build_yolo_25d_dataset.py → 2.5D Version 1
- build_yolo_25d_v2_dataset.py → 2.5D Version 2
- build_yolo_25d_v3_dataset.py → 2.5D Version 3

These scripts:
- Create YOLO folder structure
- Convert bounding boxes to YOLO format
- Split into train / val / test
- Generate data.yaml

---

### 10. 2d_test.py

Creates a 2D version of the Version 3 test dataset.

Used for unified evaluation across all models.

---

### 11. 25d_test.py

Creates a 2.5D version of the Version 3 test dataset.

Used for unified evaluation across all 2.5D models.

---

### 12. result_save.py

Stores evaluation results of all models in:

- results.json

This file is used by the Streamlit dashboard.

---

### 13. ui.py

Interactive visualization of model performance and comparisons.