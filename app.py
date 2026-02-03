import streamlit as st
import os
from PIL import Image

from ai_image import generate_flat_image
from square_mosaic import run_square
from circle_mosaic import run_circle
from polygon_mosaic import run_polygon

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="AI Mosaic Coloring Book Generator",
    layout="wide"
)

# ==============================
# HEADER
# ==============================
st.title("🧩 AI Mosaic Coloring Book Generator")
st.markdown(
    "Generate **AI illustrations** and convert them into **Square, Circle, and Polygon mosaic coloring pages**."
)

st.divider()

# ==============================
# INPUT SECTION
# ==============================
with st.container():
    col1, col2 = st.columns([3, 1])

    with col1:
        topic = st.text_input(
            "Enter topic",
            placeholder="Dog seeting on grass and see the moon"
        )

    with col2:
        generate_btn = st.button("🚀 Generate", use_container_width=True)

# ==============================
# MAIN LOGIC
# ==============================
if generate_btn:
    if not topic:
        st.error("❌ Please enter a topic")
        st.stop()

    # Directories
    os.makedirs("generated_images", exist_ok=True)

    image_path = f"generated_images/{topic.lower()}.png"

    # --------------------------
    # AI IMAGE GENERATION
    # --------------------------
    with st.spinner("🎨 Generating AI flat illustration..."):
        generate_flat_image(topic, image_path)

    st.success("✅ AI image generated")

    st.subheader("🖼 AI Source Image")
    st.image(image_path, width=350)

    st.divider()

    # --------------------------
    # MOSAIC GENERATION
    # --------------------------
    with st.spinner("🧩 Generating mosaics..."):
        run_square(image_path)
        run_circle(image_path)
        run_polygon(image_path)

    st.success("✅ All mosaic pages generated")

    # ==============================
    # OUTPUT DISPLAY
    # ==============================

    # ---------- SQUARE ----------
    st.subheader("⬛ Square Mosaic")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.image("output_square/colored_mosaic_preview.png", caption="Colored Preview", use_container_width=True)
    with c2:
        st.image("output_square/coloring_sheet_bw.png", caption="Black & White Coloring Page", use_container_width=True)
    with c3:
        st.image("output_square/color_legend.png", caption="Color Legend", use_container_width=True)

    st.divider()

    # ---------- CIRCLE ----------
    st.subheader("⚪ Circle Mosaic")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.image("output_circle/circle_colored_preview.png", caption="Colored Preview", use_container_width=True)
    with c2:
        st.image("output_circle/circle_coloring_sheet_bw.png", caption="Black & White Coloring Page", use_container_width=True)
    with c3:
        st.image("output_circle/circle_color_legend.png", caption="Color Legend", use_container_width=True)

    st.divider()

    # ---------- POLYGON ----------
    st.subheader("⬡ Polygon (Hex) Mosaic")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.image("output_polygon/polygon_colored_preview.png", caption="Colored Preview", use_container_width=True)
    with c2:
        st.image("output_polygon/polygon_coloring_sheet_bw.png", caption="Black & White Coloring Page", use_container_width=True)
    with c3:
        st.image("output_polygon/polygon_color_legend.png", caption="Color Legend", use_container_width=True)

    st.divider()

    # ==============================
    # DOWNLOAD SECTION
    # ==============================
    st.subheader("⬇ Download Outputs")

    download_col1, download_col2, download_col3 = st.columns(3)

    with download_col1:
        with open("output_square/coloring_sheet_bw.png", "rb") as f:
            st.download_button(
                "Download Square BW",
                f,
                file_name="square_coloring_page.png"
            )

    with download_col2:
        with open("output_circle/circle_coloring_sheet_bw.png", "rb") as f:
            st.download_button(
                "Download Circle BW",
                f,
                file_name="circle_coloring_page.png"
            )

    with download_col3:
        with open("output_polygon/polygon_coloring_sheet_bw.png", "rb") as f:
            st.download_button(
                "Download Polygon BW",
                f,
                file_name="polygon_coloring_page.png"
            )

    st.success("🎉 Ready for printing & book production!")
