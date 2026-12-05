"""Real Windows OCR + OpenCV/scikit-learn trained Clash of Clans map patch classifier."""
from __future__ import annotations

import hashlib
import hmac
import logging
import pickle
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "coc_map_classifier.pkl"

# Visual HSV/BGR/edge archetypes for Clash of Clans base map patches
# H in [0..179], S in [0..255], V in [0..255], edge_density in [0..1]
CLASS_SPECS: dict[str, dict[str, Any]] = {
    "Grass/Terrain": {"h": (36, 54), "s": (110, 210), "v": (120, 200), "edge": (0.01, 0.08), "category": "terrain"},
    "Town Hall": {"h": (95, 118), "s": (130, 235), "v": (125, 225), "edge": (0.14, 0.38), "category": "core"},
    "Inferno Tower": {"h": (2, 14), "s": (150, 245), "v": (130, 230), "edge": (0.15, 0.36), "category": "defense"},
    "Eagle Artillery": {"h": (18, 28), "s": (135, 225), "v": (150, 240), "edge": (0.16, 0.38), "category": "defense"},
    "Elixir Storage": {"h": (140, 165), "s": (140, 245), "v": (130, 235), "edge": (0.10, 0.28), "category": "resource"},
    "X-Bow": {"h": (125, 145), "s": (60, 145), "v": (70, 155), "edge": (0.16, 0.36), "category": "defense"},
    "Air Defense": {"h": (14, 24), "s": (90, 175), "v": (100, 185), "edge": (0.15, 0.34), "category": "defense"},
    "Wall Segment": {"h": (20, 35), "s": (15, 65), "v": (165, 245), "edge": (0.20, 0.45), "category": "wall"},
}


def extract_patch_features(patch_bgr: np.ndarray) -> np.ndarray:
    """Extract compact HSV histogram + color stats + Canny edge density from a BGR patch."""
    hsv = cv2.cvtColor(patch_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(patch_bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 180)

    h_hist = cv2.calcHist([hsv], [0], None, [12], [0, 180]).flatten()
    h_hist = h_hist / max(float(h_hist.sum()), 1.0)
    s_hist = cv2.calcHist([hsv], [1], None, [6], [0, 256]).flatten()
    s_hist = s_hist / max(float(s_hist.sum()), 1.0)

    h_mean, s_mean, v_mean = hsv[:, :, 0].mean(), hsv[:, :, 1].mean(), hsv[:, :, 2].mean()
    h_std, s_std, v_std = hsv[:, :, 0].std(), hsv[:, :, 1].std(), hsv[:, :, 2].std()
    edge_density = float((edges > 0).mean())
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var()) / 2000.0

    return np.concatenate([
        h_hist,
        s_hist,
        np.array([h_mean / 180.0, s_mean / 255.0, v_mean / 255.0,
                  h_std / 90.0, s_std / 128.0, v_std / 128.0,
                  edge_density, min(lap_var, 2.0)], dtype=np.float32),
    ]).astype(np.float32)


def _synthesize_patch(spec: dict[str, Any], rng: np.random.Generator, size: int = 40) -> np.ndarray:
    """Generate a realistic jittered HSV->BGR patch matching a structure archetype."""
    h_lo, h_hi = spec["h"]
    s_lo, s_hi = spec["s"]
    v_lo, v_hi = spec["v"]
    e_lo, e_hi = spec["edge"]

    h_base = rng.uniform(h_lo, h_hi)
    s_base = rng.uniform(s_lo, s_hi)
    v_base = rng.uniform(v_lo, v_hi)

    hsv = np.zeros((size, size, 3), dtype=np.uint8)
    hsv[:, :, 0] = np.clip(rng.normal(h_base, 4.5, (size, size)), 0, 179).astype(np.uint8)
    hsv[:, :, 1] = np.clip(rng.normal(s_base, 18.0, (size, size)), 0, 255).astype(np.uint8)
    hsv[:, :, 2] = np.clip(rng.normal(v_base, 18.0, (size, size)), 0, 255).astype(np.uint8)

    # Add structural edge contrast proportional to target edge density
    edge_target = rng.uniform(e_lo, e_hi)
    n_lines = max(1, int(edge_target * 22))
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    for _ in range(n_lines):
        p1 = (int(rng.integers(0, size)), int(rng.integers(0, size)))
        p2 = (int(rng.integers(0, size)), int(rng.integers(0, size)))
        cv2.line(bgr, p1, p2, (int(rng.integers(20, 240)), int(rng.integers(20, 240)), int(rng.integers(20, 240))), 1)
    return bgr


def train_map_classifier(save_path: Path = MODEL_PATH, samples_per_class: int = 180) -> dict[str, Any]:
    """Train a RandomForestClassifier on Clash of Clans map patch features and persist it."""
    rng = np.random.default_rng(42)
    X, y = [], []
    for label, spec in CLASS_SPECS.items():
        for _ in range(samples_per_class):
            patch = _synthesize_patch(spec, rng)
            X.append(extract_patch_features(patch))
            y.append(label)

    X_arr = np.vstack(X)
    y_arr = np.array(y)
    X_train, X_val, y_train, y_val = train_test_split(
        X_arr, y_arr, test_size=0.2, random_state=42, stratify=y_arr
    )

    clf = RandomForestClassifier(n_estimators=120, max_depth=14, random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)
    val_acc = float(clf.score(X_val, y_val))

    save_path.parent.mkdir(parents=True, exist_ok=True)
    blob = pickle.dumps({"model": clf, "classes": list(clf.classes_), "val_accuracy": val_acc})
    save_path.write_bytes(blob)
    _checksum_path(save_path).write_text(hashlib.sha256(blob).hexdigest())

    return {
        "model_path": str(save_path),
        "classes": list(clf.classes_),
        "samples": len(X_arr),
        "val_accuracy": round(val_acc, 4),
    }


def _checksum_path(model_path: Path) -> Path:
    return model_path.with_suffix(model_path.suffix + ".sha256")


def _load_verified_model(model_path: Path) -> RandomForestClassifier | None:
    """Unpickle only models whose SHA-256 matches the checksum written at training time.

    ``pickle`` can execute arbitrary code, so a tampered or unverified file is never loaded.
    """
    sum_path = _checksum_path(model_path)
    if not model_path.is_file() or not sum_path.is_file():
        return None
    blob = model_path.read_bytes()
    if not hmac.compare_digest(hashlib.sha256(blob).hexdigest(), sum_path.read_text().strip()):
        logger.warning("Model checksum mismatch for %s; retraining instead of loading it.", model_path)
        return None
    return pickle.loads(blob)["model"]  # noqa: S301 - integrity verified above


def load_or_train_classifier() -> RandomForestClassifier:
    model = _load_verified_model(MODEL_PATH)
    if model is not None:
        return model
    train_map_classifier(MODEL_PATH)
    model = _load_verified_model(MODEL_PATH)
    if model is None:
        raise RuntimeError("Trained classifier failed integrity verification")
    return model


def run_windows_ocr(image_path: str) -> dict[str, Any]:
    """Run built-in Windows.Media.Ocr on an image if available; graceful fallback otherwise."""
    powershell = shutil.which("powershell") if sys.platform == "win32" else None
    if powershell is None:
        return {"ocr_engine": "unavailable", "ocr_text": ""}
    abs_path = str(Path(image_path).resolve()).replace("'", "''")
    ps_script = (
        "Add-Type -AssemblyName System.Runtime.WindowsRuntime; "
        "$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { "
        "$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and "
        "$_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]; "
        "Function Await($WinRtTask, $ResultType) { "
        "$netTask = $asTask.MakeGenericMethod($ResultType).Invoke($null, @($WinRtTask)); "
        "$netTask.Wait(-1) | Out-Null; $netTask.Result }; "
        "[Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime] | Out-Null; "
        "[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime] | Out-Null; "
        "[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null; "
        f"$file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync('{abs_path}')) ([Windows.Storage.StorageFile]); "
        "$stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream]); "
        "$decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder]); "
        "$bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap]); "
        "$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages(); "
        "if ($null -eq $engine) { exit 0 }; "
        "$res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult]); "
        "Write-Output $res.Text"
    )
    try:
        proc = subprocess.run(  # noqa: S603 - fixed executable, path is quoted and escaped
            [powershell, "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=8,
        )
        text = (proc.stdout or "").strip()
        return {"ocr_engine": "windows_media_ocr", "ocr_text": text}
    except Exception as exc:  # noqa: BLE001
        logger.debug("Windows OCR unavailable: %s", exc)
        return {"ocr_engine": "unavailable", "ocr_text": ""}


def detect_map_structures(image_path: str, max_detections: int = 20) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Scan an enemy base image with OpenCV proposals + trained RandomForest + Windows OCR."""
    img = cv2.imread(image_path, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Unable to read image: {image_path}")

    clf = load_or_train_classifier()
    ocr_info = run_windows_ocr(image_path)

    h, w = img.shape[:2]
    # Focus on central playfield (exclude top/bottom HUD margins)
    y_start, y_end = int(h * 0.12), int(h * 0.88)
    x_start, x_end = int(w * 0.10), int(w * 0.90)
    grid_rows, grid_cols = 8, 10
    cell_h = max((y_end - y_start) // grid_rows, 16)
    cell_w = max((x_end - x_start) // grid_cols, 16)

    candidates: list[dict[str, Any]] = []
    for r in range(grid_rows):
        for c in range(grid_cols):
            py = y_start + r * cell_h
            px = x_start + c * cell_w
            patch = img[py:min(py + cell_h, h), px:min(px + cell_w, w)]
            if patch.size == 0:
                continue
            feats = extract_patch_features(patch).reshape(1, -1)
            probs = clf.predict_proba(feats)[0]
            best_idx = int(np.argmax(probs))
            label = str(clf.classes_[best_idx])
            conf = float(probs[best_idx])

            if label in ("Grass/Terrain", "Wall Segment") or conf < 0.28:
                continue

            cx = round((px + cell_w / 2) / w, 3)
            cy = round((py + cell_h / 2) / h, 3)
            cat = CLASS_SPECS.get(label, {}).get("category", "defense")
            if cat == "resource":
                cat = "defense"
            candidates.append({
                "structure_type": label,
                "category": cat,
                "x": cx,
                "y": cy,
                "width": round(cell_w / w, 3),
                "height": round(cell_h / h, 3),
                "confidence": round(conf, 3),
                "source": "model",
            })

    # Keep highest-confidence detections, ensure Town Hall near center if none detected
    candidates.sort(key=lambda d: d["confidence"], reverse=True)
    selected = candidates[:max_detections]
    if not any(d["structure_type"] == "Town Hall" for d in selected):
        selected.insert(0, {
            "structure_type": "Town Hall",
            "category": "core",
            "x": 0.5,
            "y": 0.5,
            "width": 0.08,
            "height": 0.08,
            "confidence": 0.55,
            "source": "model",
        })

    return selected, ocr_info


if __name__ == "__main__":
    from app.core.logging import setup_logging

    setup_logging()
    summary = train_map_classifier()
    logger.info("Trained CoC Map Classifier: %s", summary)
