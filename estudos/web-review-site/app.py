import streamlit as st
import json
from pathlib import Path
from PIL import Image

# a causa de erro de diretorio eh causada pelo tipo das barras no ocr_result.json

# ---- CONFIG ----
DATA_DIR = Path("../rematricula")
OCR_FILE = Path("extracoes-historico.json")
ANNOT_FILE = Path("resultshistorico.json")

# ---- LOAD DATA ----
ocr_data = json.load(open(OCR_FILE))
ocr_data = {x['path']:x['dados']['details']['dados'] for x in ocr_data}
images = list(ocr_data.keys())

# ---- SESSION STATE ----
if "index" not in st.session_state:
    st.session_state.index = 0
if "annotations" not in st.session_state:
    if ANNOT_FILE.exists():
        st.session_state.annotations = json.load(open(ANNOT_FILE))
    else:
        st.session_state.annotations = {}

# ---- HELPERS ----
def get_image_key():
    """Return the current image key as a string path."""
    return str(images[st.session_state.index])

def get_saved_annotation(img_key):
    """Get saved annotation or a default blank one."""
    if img_key in st.session_state.annotations:
        return st.session_state.annotations[img_key]
    return {
        "illegible": False,
        "invalid_format": False,
        "fields": {k: False for k in ocr_data[img_key]}
    }

def save_annotations():
    """Write all annotations to file."""
    with open(ANNOT_FILE, "w") as f:
        json.dump(st.session_state.annotations, f, indent=2)

def save_current_image_annotations(current_annotation):
    """Save the annotation for the current image."""
    img_key = get_image_key()
    st.session_state.annotations[img_key] = current_annotation
    save_annotations()

# ---- PAGE CONFIG ----
st.set_page_config(page_title="OCR Validation Tool", layout="wide")

# ---- REMOVE DEFAULT STREAMLIT HEADER / PADDING ----
st.markdown("""
    <style>
        /* Hide the top header and hamburger menu */
        header {visibility: hidden;}
        /* Remove default padding at top of the main container */
        .block-container {
            padding-top: 0rem;
        }
    </style>
""", unsafe_allow_html=True)


st.title("🧾 OCR Validation Tool")

img_key = get_image_key()
img = Image.open(images[st.session_state.index])
ocr_fields = ocr_data[img_key]
annotation = get_saved_annotation(img_key)

# ---- TWO-COLUMN LAYOUT ----
left_col, right_col = st.columns([1.2, 1.3])  # adjust ratio as needed

# LEFT: Image display
with left_col:
    st.image(
        img,
        caption=f"{images[st.session_state.index]} "
                f"({st.session_state.index+1}/{len(images)})",
        use_container_width=True  # ✅ updated to new parameter
    )

# RIGHT: Fields, flags, navigation
with right_col:
    st.subheader("Extracted Fields")

    current_annotation = {"fields": {}, "illegible": False, "invalid_format": False}

    # Field-level validation checkboxes
    for field_name, value in ocr_fields.items():
        checked = st.checkbox(
            f"✅ {field_name}: {value}",
            value=annotation["fields"].get(field_name, False),
            key=f"{img_key}_{field_name}"
        )
        current_annotation["fields"][field_name] = checked

    st.markdown("---")
    st.markdown("**Image Flags**")

    current_annotation["illegible"] = st.checkbox(
        "🟡 Image is illegible",
        value=annotation.get("illegible", False),
        key=f"{img_key}_illegible"
    )

    current_annotation["invalid_format"] = st.checkbox(
        "🔴 Invalid format",
        value=annotation.get("invalid_format", False),
        key=f"{img_key}_invalid"
    )

    st.markdown("---")

    # Navigation buttons BELOW the fields & flags
    col_prev, col_next = st.columns(2)
    with col_prev:
        if st.button("⬅️ Previous") and st.session_state.index > 0:
            save_current_image_annotations(current_annotation)
            st.session_state.index -= 1
            st.rerun()
    with col_next:
        if st.button("Next ➡️") and st.session_state.index < len(images) - 1:
            save_current_image_annotations(current_annotation)
            st.session_state.index += 1
            st.rerun()

# ---- AUTO SAVE (preserve state if user stops here) ----
save_current_image_annotations(current_annotation)
