import cv2
import numpy as np
from sklearn.cluster import KMeans
import os

# ==============================
# CONFIG
# ==============================

A4_WIDTH = 2480
A4_HEIGHT = 3508
CELL_SIZE = 60
NUM_COLORS = 9
FONT_SCALE = 0.7
FONT_THICKNESS = 1
BORDER_THICKNESS = 3

# ==============================
# MAIN FUNCTION (for Streamlit)
# ==============================

def run_square(INPUT_IMAGE):
    OUTPUT_DIR = "output_square"
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # --------------------------
    # LOAD IMAGE
    # --------------------------
    img = cv2.imread(INPUT_IMAGE)
    if img is None:
        raise ValueError("Input image not found")

    img = cv2.resize(img, (A4_WIDTH, A4_HEIGHT))
    img_blur = cv2.GaussianBlur(img, (5, 5), 0)

    # --------------------------
    # COLOR QUANTIZATION
    # --------------------------
    lab = cv2.cvtColor(img_blur, cv2.COLOR_BGR2LAB)
    pixels = lab.reshape((-1, 3)).astype(np.float32)

    kmeans = KMeans(n_clusters=NUM_COLORS, random_state=42, n_init=10)
    labels = kmeans.fit_predict(pixels)

    palette_lab = kmeans.cluster_centers_.astype(np.uint8)
    palette_bgr = cv2.cvtColor(
        palette_lab.reshape(1, -1, 3),
        cv2.COLOR_LAB2BGR
    ).reshape(-1, 3)

    label_map = labels.reshape((A4_HEIGHT, A4_WIDTH))

    # --------------------------
    # OUTPUT CANVAS
    # --------------------------
    bw_canvas = np.ones((A4_HEIGHT, A4_WIDTH), dtype=np.uint8) * 255
    color_canvas = np.ones_like(img) * 255

    # --------------------------
    # DRAW SQUARE MOSAIC
    # --------------------------
    for y in range(0, A4_HEIGHT, CELL_SIZE):
        for x in range(0, A4_WIDTH, CELL_SIZE):

            y2 = min(y + CELL_SIZE, A4_HEIGHT)
            x2 = min(x + CELL_SIZE, A4_WIDTH)

            region = label_map[y:y2, x:x2].flatten()
            if len(region) == 0:
                continue

            dominant = np.bincount(region).argmax()
            color = palette_bgr[dominant].tolist()

            # Colored preview
            cv2.rectangle(color_canvas, (x, y), (x2, y2), color, -1)
            cv2.rectangle(color_canvas, (x, y), (x2, y2), (0, 0, 0), 1)

            # B/W coloring page
            cv2.rectangle(bw_canvas, (x, y), (x2, y2), 0, BORDER_THICKNESS)

            cx = x + (x2 - x) // 2
            cy = y + (y2 - y) // 2
            text = str(dominant + 1)

            (tw, th), _ = cv2.getTextSize(
                text,
                cv2.FONT_HERSHEY_SIMPLEX,
                FONT_SCALE,
                FONT_THICKNESS
            )

            cv2.putText(
                bw_canvas,
                text,
                (cx - tw // 2, cy + th // 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                FONT_SCALE,
                0,
                FONT_THICKNESS,
                cv2.LINE_AA
            )

    # --------------------------
    # SAVE MAIN OUTPUTS
    # --------------------------
    cv2.imwrite(f"{OUTPUT_DIR}/coloring_sheet_bw.png", bw_canvas)
    cv2.imwrite(f"{OUTPUT_DIR}/colored_mosaic_preview.png", color_canvas)

    # --------------------------
    # COLOR LEGEND (FIXED)
    # --------------------------
    legend_cell = 120
    legend = np.ones((legend_cell * NUM_COLORS, 300, 3), dtype=np.uint8) * 255

    for i, color in enumerate(palette_bgr):
        y = i * legend_cell

        cv2.rectangle(
            legend,
            (20, y + 20),
            (140, y + legend_cell - 20),
            color.tolist(),
            -1
        )

        cv2.rectangle(
            legend,
            (20, y + 20),
            (140, y + legend_cell - 20),
            (0, 0, 0),
            2
        )

        cv2.putText(
            legend,
            str(i + 1),
            (180, y + legend_cell // 2 + 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 0),
            2
        )

    cv2.imwrite(f"{OUTPUT_DIR}/color_legend.png", legend)

    print("✅ Square mosaic + legend generated")
