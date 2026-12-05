"""OpenCV preprocessing: real, deterministic image statistics (NOT structure detection)."""
from __future__ import annotations

import cv2
import numpy as np


def load_image(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Unable to decode image")
    return img


def image_stats(path: str) -> dict:
    img = load_image(path)
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    significant_contours = sum(1 for c in contours if cv2.contourArea(c) >= 24)
    mid_y, mid_x = max(h // 2, 1), max(w // 2, 1)
    quadrants = {
        "nw": round(float((edges[:mid_y, :mid_x] > 0).mean()), 4),
        "ne": round(float((edges[:mid_y, mid_x:] > 0).mean()), 4),
        "sw": round(float((edges[mid_y:, :mid_x] > 0).mean()), 4),
        "se": round(float((edges[mid_y:, mid_x:] > 0).mean()), 4),
    }
    small = cv2.resize(img, (32, 32)).reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, labels, centers = cv2.kmeans(small, 3, None, criteria, 1, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten(), minlength=3)
    dominant = [
        {"bgr": [int(c) for c in centers[i]], "share": round(float(counts[i] / counts.sum()), 3)}
        for i in np.argsort(-counts)
    ]
    return {
        "width": int(w), "height": int(h),
        "mean_brightness": round(float(gray.mean()), 2),
        "edge_density": round(float((edges > 0).mean()), 4),
        "contour_count": int(significant_contours),
        "quadrant_edge_density": quadrants,
        "dominant_colors": dominant,
        "processor": "opencv",
    }


def preprocess_for_model(path: str, size: int = 640) -> tuple[np.ndarray, float, tuple[int, int]]:
    """Letterbox-resize to size x size (YOLO-style). Returns image, scale, (pad_x, pad_y)."""
    img = load_image(path)
    h, w = img.shape[:2]
    scale = size / max(h, w)
    nh, nw = int(h * scale), int(w * scale)
    resized = cv2.resize(img, (nw, nh))
    canvas = np.full((size, size, 3), 114, dtype=np.uint8)
    px, py = (size - nw) // 2, (size - nh) // 2
    canvas[py:py + nh, px:px + nw] = resized
    return canvas, scale, (px, py)


def pixel_to_normalized(x: float, y: float, w: int, h: int) -> tuple[float, float]:
    return (min(max(x / w, 0.0), 1.0), min(max(y / h, 0.0), 1.0))


def normalized_to_pixel(x: float, y: float, w: int, h: int) -> tuple[int, int]:
    return int(round(x * w)), int(round(y * h))


def draw_annotations(path: str, annotations: list[dict], out_path: str) -> str:
    """Render normalized annotations onto the image (kept separate from strategy logic)."""
    img = load_image(path)
    h, w = img.shape[:2]
    colors = {"entry_point": (0, 255, 0), "threat_zone": (0, 0, 255), "deployment_zone": (255, 200, 0),
              "attack_direction": (0, 255, 255), "step_number": (255, 255, 255)}
    for a in annotations:
        pts = [normalized_to_pixel(p["x"], p["y"], w, h) for p in a.get("points", [])]
        color = colors.get(a.get("annotation_type"), (200, 200, 200))
        if a.get("radius") and pts:
            cv2.circle(img, pts[0], int(a["radius"] * max(w, h)), color, 2)
        elif len(pts) >= 2 and a.get("annotation_type") == "attack_direction":
            cv2.arrowedLine(img, pts[0], pts[-1], color, 2)
        elif len(pts) >= 3:
            cv2.polylines(img, [np.array(pts, dtype=np.int32)], True, color, 2)
        elif pts:
            cv2.circle(img, pts[0], 6, color, -1)
        if pts and a.get("label"):
            cv2.putText(img, str(a["label"])[:24], (pts[0][0] + 6, pts[0][1] - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
    cv2.imwrite(out_path, img)
    return out_path
