"""Vision analyzer implementations: Mock (default), Manual, YOLO adapter, Vision-LLM adapter."""
from __future__ import annotations

import hashlib
import logging
import random

from app.core.config import settings
from app.integrations.vision import ocr_trainer
from app.integrations.vision import opencv_processor as cvp
from app.integrations.vision.base import (
    DetectedStructure,
    VisionAnalyzer,
    VisionInput,
    VisionNotConfigured,
    VisionOutput,
)
from app.utils.game_knowledge import CORE_STRUCTURES, DEFENSES

logger = logging.getLogger(__name__)


def _manual_structures(data: VisionInput) -> list[DetectedStructure]:
    out = []
    for d in data.known_defenses:
        if d.x is None or d.y is None:
            continue
        out.append(DetectedStructure(
            structure_type=d.type, level=d.level, x=d.x, y=d.y, confidence=None,
            category="core" if d.type in CORE_STRUCTURES else "defense", source="manual",
        ))
    return out


def _image_meta(data: VisionInput) -> dict:
    if data.image_path:
        try:
            return cvp.image_stats(data.image_path)
        except Exception as exc:  # noqa: BLE001
            logger.warning("OpenCV preprocessing failed: %s", exc)
            return {"processor": "opencv", "error": "preprocessing_failed"}
    return {}


class ManualVisionAnalyzer(VisionAnalyzer):
    """Uses only player-supplied structure positions. Not a prediction."""

    name = "manual"
    is_mock = False

    def analyze(self, data: VisionInput) -> VisionOutput:
        return VisionOutput(analyzer=self.name, is_mock=False, structures=_manual_structures(data),
                            image_metadata=_image_meta(data),
                            notes=["Structures come solely from player-supplied data."])


class MockVisionAnalyzer(VisionAnalyzer):
    """Deterministic MOCK detections seeded from image bytes. NOT real computer vision output."""

    name = "mock_vision"
    is_mock = True

    def analyze(self, data: VisionInput) -> VisionOutput:
        manual = _manual_structures(data)
        seed_src = data.image_path or f"th{data.town_hall_level}"
        try:
            if data.image_path:
                with open(data.image_path, "rb") as fh:
                    seed_src = hashlib.sha256(fh.read()).hexdigest()
        except OSError as exc:
            logger.debug("Falling back to path-based seed: %s", exc)
        rng = random.Random(seed_src)  # noqa: S311 - deterministic mock data, not security-sensitive
        available = [n for n, d in DEFENSES.items() if d["min_th"] <= data.town_hall_level]
        structures = list(manual)
        manual_types = {s.structure_type for s in manual}
        # Town Hall near center, then ring of defenses
        if "Town Hall" not in manual_types:
            structures.append(DetectedStructure(structure_type="Town Hall", category="core",
                                                x=round(0.5 + rng.uniform(-0.05, 0.05), 3),
                                                y=round(0.5 + rng.uniform(-0.05, 0.05), 3),
                                                width=0.06, height=0.06, confidence=None, source="mock"))
        for name in available:
            if name in manual_types or name == "Town Hall":
                continue
            count = 1 if DEFENSES[name]["threat"] > 0.8 else rng.randint(1, 3)
            for _ in range(count):
                radius = rng.uniform(0.08, 0.38) if name not in CORE_STRUCTURES else rng.uniform(0.04, 0.18)
                angle = rng.uniform(0, 6.283)
                import math
                structures.append(DetectedStructure(
                    structure_type=name, category="core" if name in CORE_STRUCTURES else "defense",
                    x=round(min(max(0.5 + radius * math.cos(angle), 0.02), 0.98), 3),
                    y=round(min(max(0.5 + radius * math.sin(angle), 0.02), 0.98), 3),
                    width=0.04, height=0.04, confidence=None, source="mock",
                ))
        return VisionOutput(
            analyzer=self.name, is_mock=True, structures=structures, image_metadata=_image_meta(data),
            notes=["MOCK OUTPUT: structure positions are synthetic placeholders, not CV predictions.",
                   "Player-supplied structures (source=manual) are preserved as given."],
        )


class YoloVisionAnalyzer(VisionAnalyzer):
    """Adapter for a YOLO-compatible detector (e.g. ultralytics). Requires a trained weights file.

    Set VISION_PROVIDER=yolo and YOLO_WEIGHTS=/path/to/best.pt. Class names in the model must match
    structure names in app.utils.game_knowledge.DEFENSES.
    """

    name = "yolo"
    is_mock = False

    def __init__(self, weights: str | None = None):
        import os

        self.weights = weights or os.getenv("YOLO_WEIGHTS")
        if not self.weights:
            raise VisionNotConfigured("YOLO_WEIGHTS not configured")
        try:
            from ultralytics import YOLO  # type: ignore
        except ImportError as exc:
            raise VisionNotConfigured("ultralytics package not installed") from exc
        self.model = YOLO(self.weights)

    def analyze(self, data: VisionInput) -> VisionOutput:  # pragma: no cover - requires model
        if not data.image_path:
            raise VisionNotConfigured("YOLO requires an image")
        results = self.model(data.image_path)[0]
        h, w = results.orig_shape
        out = []
        for box in results.boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            nx, ny = cvp.pixel_to_normalized((x1 + x2) / 2, (y1 + y2) / 2, w, h)
            name = results.names[int(box.cls)]
            out.append(DetectedStructure(structure_type=name, x=nx, y=ny, width=(x2 - x1) / w,
                                         height=(y2 - y1) / h, confidence=float(box.conf), source="model",
                                         category="core" if name in CORE_STRUCTURES else "defense"))
        return VisionOutput(analyzer=self.name, is_mock=False, structures=out + _manual_structures(data),
                            image_metadata=_image_meta(data))


class VisionLLMAnalyzer(VisionAnalyzer):
    """Adapter for a multimodal LLM. Plug a provider client implementing `describe_base(image_path, th)`
    that returns a list of dicts matching DetectedStructure (source='model')."""

    name = "vision_llm"
    is_mock = False

    def __init__(self, client=None):
        if client is None:
            raise VisionNotConfigured("No Vision LLM client configured")
        self.client = client

    def analyze(self, data: VisionInput) -> VisionOutput:
        raw = self.client.describe_base(data.image_path, data.town_hall_level)
        structs = [DetectedStructure(**{**r, "source": "model"}) for r in raw]
        return VisionOutput(analyzer=self.name, is_mock=False, structures=structs + _manual_structures(data),
                            image_metadata=_image_meta(data))


class OcrMapVisionAnalyzer(VisionAnalyzer):
    """OpenCV + trained RandomForest map patch classifier + Windows OCR analyzer."""

    name = "opencv_ocr_rf"
    is_mock = False

    def analyze(self, data: VisionInput) -> VisionOutput:
        if not data.image_path:
            return MockVisionAnalyzer().analyze(data)
        raw_detections, ocr_info = ocr_trainer.detect_map_structures(data.image_path)
        structs = [
            DetectedStructure(
                structure_type=d["structure_type"],
                category=d["category"],
                x=d["x"],
                y=d["y"],
                width=d["width"],
                height=d["height"],
                confidence=d["confidence"],
                source="model",
            )
            for d in raw_detections
        ]
        meta = _image_meta(data)
        meta.update(ocr_info)
        return VisionOutput(
            analyzer=self.name,
            is_mock=False,
            structures=structs + _manual_structures(data),
            image_metadata=meta,
            notes=[
                "Detections generated by trained OpenCV + RandomForest map patch classifier.",
                f"OCR engine: {ocr_info.get('ocr_engine')} | Text: {ocr_info.get('ocr_text') or 'none detected'}",
            ],
        )


def get_vision_analyzer(provider: str | None = None) -> VisionAnalyzer:
    provider = (provider or settings.VISION_PROVIDER).lower()
    try:
        if provider == "yolo":
            return YoloVisionAnalyzer()
        if provider == "manual":
            return ManualVisionAnalyzer()
        if provider in ("ocr_map", "opencv_ocr_rf", "auto"):
            return OcrMapVisionAnalyzer()
    except VisionNotConfigured as exc:
        logger.warning("Vision provider %s unavailable (%s); falling back to mock", provider, exc)
    return MockVisionAnalyzer()
