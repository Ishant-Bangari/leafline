"""Lazy-loaded TensorFlow inference for the saved Leafline classifier."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any


DEFAULT_MODEL_DIR = Path(__file__).resolve().parents[1] / "training" / "results"
MODEL_DIR = Path(os.getenv("PLANT_MODEL_DIR", str(DEFAULT_MODEL_DIR))).expanduser().resolve()
MODEL_PATH = MODEL_DIR / "best_plant_disease_model.keras"
LABELS_PATH = MODEL_DIR / "labels.json"


DISPLAY_NAMES = {
    "Pepper__bell___Bacterial_spot": "Bacterial spot",
    "Pepper__bell___healthy": "Healthy",
    "Potato___Early_blight": "Early blight",
    "Potato___Late_blight": "Late blight",
    "Potato___healthy": "Healthy",
    "Tomato_Bacterial_spot": "Bacterial spot",
    "Tomato_Early_blight": "Early blight",
    "Tomato_Late_blight": "Late blight",
    "Tomato_Leaf_Mold": "Leaf mold",
    "Tomato_Septoria_leaf_spot": "Septoria leaf spot",
    "Tomato_Spider_mites_Two_spotted_spider_mite": "Two-spotted spider mites",
    "Tomato__Target_Spot": "Target spot",
    "Tomato__Tomato_YellowLeaf__Curl_Virus": "Tomato yellow leaf curl virus",
    "Tomato__Tomato_mosaic_virus": "Tomato mosaic virus",
    "Tomato_healthy": "Healthy",
}


def _crop_name(label: str) -> str:
    if label.startswith("Pepper__bell___"):
        return "Bell pepper"
    if label.startswith("Potato___"):
        return "Potato"
    return "Tomato"


@lru_cache(maxsize=1)
def _get_model() -> tuple[Any, list[str], Any]:
    if not MODEL_PATH.is_file() or not LABELS_PATH.is_file():
        raise FileNotFoundError(
            f"Trained model files are missing from {MODEL_DIR}. "
            "Run training/train_local.py before starting diagnosis."
        )

    import tensorflow as tf

    with LABELS_PATH.open(encoding="utf-8") as file:
        metadata = json.load(file)
    model = tf.keras.models.load_model(MODEL_PATH)
    return model, metadata["class_names"], tf


def predict_image(contents: bytes) -> dict[str, Any]:
    model, class_names, tf = _get_model()
    try:
        image = tf.io.decode_image(contents, channels=3, expand_animations=False)
    except tf.errors.InvalidArgumentError as error:
        raise ValueError("Could not read this image. Please upload a JPG or PNG photo.") from error
    image.set_shape([None, None, 3])
    image = tf.image.resize(image, (160, 160), antialias=True)
    scores = model.predict(tf.cast(image[None, ...], tf.float32), verbose=0)[0]

    best_ids = scores.argsort()[-3:][::-1]
    label = class_names[int(best_ids[0])]
    score = float(scores[int(best_ids[0])])
    healthy = label.endswith("healthy")
    uncertain = score < 0.55

    precautions = (
        [
            "The model did not match this image to one of its 14 disease classes. Keep checking the plant as it grows.",
            "If symptoms appear, photograph several leaves and ask a local agricultural expert to review them.",
        ]
        if healthy
        else [
            "Inspect nearby plants and both sides of the leaves; note when the symptoms began.",
            "Avoid wetting foliage and improve airflow around plants where practical.",
            "Clean tools after handling affected plants and avoid moving plant debris between plots.",
            "Confirm the cause with a local agricultural expert before treatment. Follow local product labels and protective instructions.",
        ]
    )
    if uncertain:
        precautions.insert(0, "The model score is low. Retake a clear, well-lit photo and get an expert check before acting.")

    return {
        "crop": _crop_name(label),
        "condition": DISPLAY_NAMES.get(label, label.replace("_", " ")),
        "label": label,
        "score": score,
        "healthy": healthy,
        "uncertain": uncertain,
        "top_predictions": [
            {
                "label": class_names[int(index)],
                "condition": DISPLAY_NAMES.get(class_names[int(index)], class_names[int(index)].replace("_", " ")),
                "score": float(scores[int(index)]),
            }
            for index in best_ids
        ],
        "precautions": precautions,
        "disclaimer": (
            "This model recognizes 15 PlantVillage classes for tomato, potato, and bell pepper. "
            "It can be wrong, especially on field photos, and does not prescribe treatment."
        ),
    }
