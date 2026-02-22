import json
from pathlib import Path
import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd

# Center all table headers and cells in st.table 
st.markdown("""
<style>
div.stTable table td, div.stTable table th {
    text-align: center !important;
}
</style>
""", unsafe_allow_html=True)

# Results
results_path = Path("results.json")

results = json.loads(results_path.read_text())

# Convert list → dict by name
results_dict = {r["name"]: r for r in results}

# Page Setup
st.set_page_config(layout="wide")
st.title("LIDC Nodule Detection")

st.sidebar.title("Menu")
st.sidebar.title("")

if "page" not in st.session_state:
    st.session_state.page = "2D Model" 

def nav_button(label):
    if st.sidebar.button(label, use_container_width=True):
        st.session_state.page = label

nav_button("2D Model")
nav_button("2.5D v1")
nav_button("2.5D v2")
nav_button("2.5D v3")
nav_button("Comparison")

page = st.session_state.page

# Functions
def show_results_table(title, model_key, result_key):
    st.divider()
    model = results_dict[model_key]
    st.markdown(f"### {title}")

    df = pd.DataFrame([{
        "Precision": model[result_key]["P"],
        "Recall": model[result_key]["R"],
        "mAP50": model[result_key]["mAP50"],
        "mAP50-95": model[result_key]["mAP50_95"],
    }])

    # remove the index column (the '0' column)
    styled = df.style.format("{:.3f}").hide(axis="index")

    st.table(styled)

def comparison_chart(metric_name):
    names = []
    values = []

    for r in results:
        names.append(r["name"])
        values.append(r["v3_test"][metric_name])

    fig = plt.figure()
    plt.bar(names, values)
    plt.xticks(rotation=20)
    plt.ylabel(metric_name)
    plt.title(f"Unified Test Comparison - {metric_name}")
    plt.tight_layout()
    st.pyplot(fig)

# descriptions
descriptions = {
    "2d_last": 
["## 2D Model", 
"#### This version is the last and the best version of using 2D images that is trained by YOLO version 8." ,
"#### Only big nodules were included and 1x negative samples were used."]
,

    "25d_v1": 
["## 2.5D Version 1 (Big Nodules + 1x Negatives)", 
"#### In this version, 2.5D images are created by stacking three consecutive CT slices into RGB channels." ,
"#### Only big nodules were used and 1x negative samples were selected."]
,

    "25d_v2":

["## 2.5D Version 2 (Big + Tiny Nodules + 2x Negatives)", 
"#### In this version, both big and tiny nodules were included, negative samples were doubled (2x positives) to reduce false positives and image size was increased to 740 and training was extended." ,
"#### This version studies the impact of tiny nodules, larger image resolution and increased negative sampling."
],

    "25d_v3": 
["## 2.5D Version 3 (Big + Tiny Nodules + 1x Negatives)", 
"#### This version includes both big and tiny nodules, but negatives were reduced to 1x positives." ,
"#### This version achieved the best balance between precision and recall."]
}

# Model Pages
def show_model_page(model_key):
    model = results_dict[model_key]
    st.divider()
    for case in descriptions[model["name"]]:
        st.markdown(case)
    

    show_results_table("Validation Results", model_key, "val")
    show_results_table("Original Test Results", model_key, "original_test")
    show_results_table("Unified V3 Test Results", model_key, "v3_test") 

# Routing
if page == "2D Model":
    show_model_page("2d_last")

elif page == "2.5D v1":
    show_model_page("25d_v1")

elif page == "2.5D v2":
    show_model_page("25d_v2")

elif page == "2.5D v3":
    show_model_page("25d_v3")

elif page == "Comparison":
    st.divider()
    st.header("Unified Test Comparison")

    st.markdown("#### This comparison uses the same V3 test dataset for all models.")
    st.write("(Note: To fairly compare models, I generated a 2D version of the V3 test dataset using the same slices and cases but original 2D images instead of 2.5D stacks.)")

    # Table of comparison part
    
    rows = []
    for r in results:
        rows.append({
            "Model": r["name"],
            "Precision": r["v3_test"]["P"],
            "Recall": r["v3_test"]["R"],
            "mAP50": r["v3_test"]["mAP50"],
            "mAP50-95": r["v3_test"]["mAP50_95"]
        })

    df = pd.DataFrame(rows)

    # Format numbers
    styled_df = (
        df.style
        .format({
            "Precision": "{:.3f}",
            "Recall": "{:.3f}",
            "mAP50": "{:.3f}",
            "mAP50-95": "{:.3f}",
        })
        .set_properties(**{"text-align": "center"})
        .set_table_styles(
            [{"selector": "th", "props": [("text-align", "center")]}]
        )
        .hide(axis="index")
    )      

    st.table(styled_df)

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("<h3 style='text-align:center;'>Recall</h3>", unsafe_allow_html=True)
        comparison_chart("R")

    with col2:
        st.markdown("<h3 style='text-align:center;'>mAP50</h3>", unsafe_allow_html=True)
        comparison_chart("mAP50")

    with col3:
        st.markdown("<h3 style='text-align:center;'>mAP50-95</h3>", unsafe_allow_html=True)
        comparison_chart("mAP50_95")
        
    