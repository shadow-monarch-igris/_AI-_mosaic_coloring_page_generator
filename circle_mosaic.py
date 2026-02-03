import cv2
import numpy as np
from sklearn.cluster import KMeans
import os


A4_WIDTH = 2480
A4_HEIGHT = 3508
CELL_SIZE = 60
RADIUS = CELL_SIZE // 2
NUM_COLORS = 9
FONT_SCALE = 0.7
FONT_THICKNESS = 1
BORDER_THICKNESS = 2

def run_circle(INPUT_IMAGE):
    OUTPUT_DIR = "output_circle"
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

    # DRAW CIRCLE MOSAIC
    for y in range(0, A4_HEIGHT, CELL_SIZE):
        for x in range(0, A4_WIDTH, CELL_SIZE):

            cx = x + CELL_SIZE // 2
            cy = y + CELL_SIZE // 2

            if cx >= A4_WIDTH or cy >= A4_HEIGHT:
                continue

            region = label_map[y:y+CELL_SIZE, x:x+CELL_SIZE].flatten()
            if len(region) == 0:
                continue

            dominant = np.bincount(region).argmax()
            color = palette_bgr[dominant].tolist()

            # Colored preview
            cv2.circle(color_canvas, (cx, cy), RADIUS, color, -1)
            cv2.circle(color_canvas, (cx, cy), RADIUS, (0, 0, 0), 1)

            # B/W page
            cv2.circle(bw_canvas, (cx, cy), RADIUS, 255, -1)
            cv2.circle(bw_canvas, (cx, cy), RADIUS, 0, BORDER_THICKNESS)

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
    cv2.imwrite(f"{OUTPUT_DIR}/circle_coloring_sheet_bw.png", bw_canvas)
    cv2.imwrite(f"{OUTPUT_DIR}/circle_colored_preview.png", color_canvas)

    # COLOR LEGEND
    legend_cell = 120
    legend = np.ones((legend_cell * NUM_COLORS, 300, 3), dtype=np.uint8) * 255

    for i, color in enumerate(palette_bgr):
        y = i * legend_cell

        cv2.circle(
            legend,
            (80, y + legend_cell // 2),
            35,
            color.tolist(),
            -1
        )
        cv2.circle(
            legend,
            (80, y + legend_cell // 2),
            35,
            (0, 0, 0),
            2
        )

        cv2.putText(
            legend,
            str(i + 1),
            (150, y + legend_cell // 2 + 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 0),
            2
        )

    cv2.imwrite(f"{OUTPUT_DIR}/circle_color_legend.png", legend)

    print("✅ Circle mosaic + legend generated")
