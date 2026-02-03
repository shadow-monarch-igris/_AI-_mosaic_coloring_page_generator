import cv2
import numpy as np
from sklearn.cluster import KMeans
import os
import math

# ==============================
# CONFIG
# ==============================

A4_WIDTH = 2480
A4_HEIGHT = 3508
POLY_SIZE = 60
NUM_COLORS = 9
FONT_SCALE = 0.7
FONT_THICKNESS = 1
BORDER_THICKNESS = 2

# ==============================
# HELPER
# ==============================

def hexagon(cx, cy, r):
    return np.array([
        (
            int(cx + r * math.cos(math.radians(a))),
            int(cy + r * math.sin(math.radians(a)))
        )
        for a in range(0, 360, 60)
    ], np.int32)

# ==============================
# MAIN FUNCTION
# ==============================

def run_polygon(INPUT_IMAGE):
    OUTPUT_DIR = "output_polygon"
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # LOAD IMAGE
    img = cv2.imread(INPUT_IMAGE)
    if img is None:
        raise ValueError("Input image not found")

    img = cv2.resize(img, (A4_WIDTH, A4_HEIGHT))
    img_blur = cv2.GaussianBlur(img, (5, 5), 0)

    # COLOR QUANTIZATION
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

    # OUTPUT CANVAS
    bw_canvas = np.zeros((A4_HEIGHT, A4_WIDTH), dtype=np.uint8)
    color_canvas = np.zeros_like(img)

    R = POLY_SIZE // 2
    X_STEP = int(math.sqrt(3) * R * 1.2 )
    Y_STEP = int(1.5 * R * 1.2 )

    # DRAW POLYGON MOSAIC
    for row, y in enumerate(range(0, A4_HEIGHT, Y_STEP)):
        for col, x in enumerate(range(0, A4_WIDTH, X_STEP)):

            cx = x + (X_STEP // 2 if row % 2 else 0)
            cy = y

            if cx >= A4_WIDTH or cy >= A4_HEIGHT:
                continue

            region = label_map[
                max(0, cy - R):min(A4_HEIGHT, cy + R),
                max(0, cx - R):min(A4_WIDTH, cx + R)
            ].flatten()

            if len(region) == 0:
                continue

            dominant = np.bincount(region).argmax()
            color = palette_bgr[dominant].tolist()

            poly = hexagon(cx, cy, R)

            # Colored preview
            cv2.fillPoly(color_canvas, [poly], color)
            cv2.polylines(color_canvas, [poly], True, (0, 0, 0), 1)

            # B/W page
            cv2.fillPoly(bw_canvas, [poly], 255)
            cv2.polylines(bw_canvas, [poly], True, 0, BORDER_THICKNESS)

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

    # SAVE MAIN OUTPUTS
    cv2.imwrite(f"{OUTPUT_DIR}/polygon_coloring_sheet_bw.png", bw_canvas)
    cv2.imwrite(f"{OUTPUT_DIR}/polygon_colored_preview.png", color_canvas)

    # COLOR LEGEND
    legend_cell = 120
    legend = np.ones((legend_cell * NUM_COLORS, 300, 3), dtype=np.uint8) * 255

    for i, color in enumerate(palette_bgr):
        y = i * legend_cell

        pts = hexagon(80, y + legend_cell // 2, 35)
        cv2.fillPoly(legend, [pts], color.tolist())
        cv2.polylines(legend, [pts], True, (0, 0, 0), 2)

        cv2.putText(
            legend,
            str(i + 1),
            (150, y + legend_cell // 2 + 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 0),
            2
        )

    cv2.imwrite(f"{OUTPUT_DIR}/polygon_color_legend.png", legend)

    print("✅ Polygon mosaic + legend generated")
