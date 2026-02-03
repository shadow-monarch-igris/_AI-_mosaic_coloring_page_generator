import cv2
import numpy as np
from sklearn.cluster import KMeans

def quantize_image(img, num_colors):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    pixels = lab.reshape((-1, 3)).astype(np.float32)

    kmeans = KMeans(
        n_clusters=num_colors,
        random_state=42,
        n_init=10
    )
    labels = kmeans.fit_predict(pixels)

    palette_lab = kmeans.cluster_centers_.astype(np.uint8)
    palette_bgr = cv2.cvtColor(
        palette_lab.reshape(1, -1, 3),
        cv2.COLOR_LAB2BGR
    ).reshape(-1, 3)

    label_map = labels.reshape(img.shape[:2])
    return palette_bgr, label_map


