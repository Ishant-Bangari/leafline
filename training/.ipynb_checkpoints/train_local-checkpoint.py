"""Train a local PlantVillage classifier with TensorFlow on Windows or Linux.

Example:
  .venv-training\\Scripts\\python.exe training\\train_local.py
  .venv-training\\Scripts\\python.exe training\\train_local.py --dataset "D:\\PlantVillage" --architecture EfficientNetB0
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight


DEFAULT_DATASET = Path(r"C:\Users\ishan\OneDrive\Desktop\dataset plant\PlantVillage")
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "results"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
SEED = 42


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET,
                        help="PlantVillage outer folder or its inner class-folder directory")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Where to write the model, labels, and metrics")
    parser.add_argument("--architecture", choices=("MobileNetV2", "EfficientNetB0"),
                        default="MobileNetV2")
    parser.add_argument("--image-size", type=int, default=160)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--head-epochs", type=int, default=5)
    parser.add_argument("--fine-tune-epochs", type=int, default=3)
    return parser.parse_args()


def dataset_root(path: Path) -> Path:
    path = path.expanduser().resolve()
    nested = path / "PlantVillage"
    if nested.is_dir() and any(p.is_dir() for p in nested.iterdir()):
        path = nested
    if not path.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {path}")
    return path


def collect_images(root: Path) -> tuple[pd.DataFrame, list[str]]:
    classes = sorted(p.name for p in root.iterdir() if p.is_dir())
    if len(classes) != 15:
        raise ValueError(f"Expected 15 class folders under {root}, found {len(classes)}: {classes}")
    class_to_id = {name: index for index, name in enumerate(classes)}
    rows = []
    for label in classes:
        for path in (root / label).rglob("*"):
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS and path.stat().st_size:
                rows.append((str(path), label, class_to_id[label]))
    frame = pd.DataFrame(rows, columns=("path", "label", "label_id"))
    if frame.empty:
        raise ValueError(f"No supported image files found under {root}")
    return frame, classes


def image_loader(image_size: tuple[int, int]):
    def load(path: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        image = tf.io.decode_image(tf.io.read_file(path), channels=3, expand_animations=False)
        image.set_shape([None, None, 3])
        image = tf.image.resize(image, image_size, antialias=True)
        return tf.cast(image, tf.float32), tf.cast(label, tf.int32)
    return load


def make_dataset(frame: pd.DataFrame, image_size: tuple[int, int], batch_size: int,
                 training: bool) -> tf.data.Dataset:
    ds = tf.data.Dataset.from_tensor_slices((frame["path"].to_numpy(), frame["label_id"].to_numpy()))
    if training:
        ds = ds.shuffle(min(len(frame), 8192), seed=SEED, reshuffle_each_iteration=True)
    ds = ds.map(image_loader(image_size), num_parallel_calls=tf.data.AUTOTUNE)
    return ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)


def main() -> None:
    args = parse_args()
    tf.keras.utils.set_random_seed(SEED)
    root = dataset_root(args.dataset)
    args.output.mkdir(parents=True, exist_ok=True)
    image_size = (args.image_size, args.image_size)
    frame, class_names = collect_images(root)
    train_val, test = train_test_split(frame, test_size=0.15, random_state=SEED,
                                       stratify=frame["label_id"])
    train, val = train_test_split(train_val, test_size=(0.15 / 0.85), random_state=SEED,
                                  stratify=train_val["label_id"])
    ids = np.arange(len(class_names))
    weights = compute_class_weight(class_weight="balanced", classes=ids,
                                   y=train["label_id"].to_numpy())
    class_weights = dict(enumerate(weights.astype(float)))

    print(f"TensorFlow: {tf.__version__}")
    print(f"Devices: {tf.config.list_physical_devices()}")
    print(f"Dataset: {root}")
    print(f"Images: {len(frame):,} | train: {len(train):,} | validation: {len(val):,} | test: {len(test):,}")
    print("Per-class counts:\n" + frame["label"].value_counts().sort_index().to_string())
    print(f"Training {args.architecture} at {args.image_size}px, batch {args.batch_size}")

    train_ds = make_dataset(train, image_size, args.batch_size, training=True)
    val_ds = make_dataset(val, image_size, args.batch_size, training=False)
    test_ds = make_dataset(test, image_size, args.batch_size, training=False)

    inputs = tf.keras.Input(shape=(*image_size, 3), name="leaf_rgb_0_255")
    x = tf.keras.layers.RandomFlip("horizontal_and_vertical", seed=SEED)(inputs)
    x = tf.keras.layers.RandomRotation(0.08, seed=SEED)(x)
    x = tf.keras.layers.RandomZoom(0.10, seed=SEED)(x)
    if args.architecture == "MobileNetV2":
        x = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1.0, name="mobilenetv2_preprocess")(x)
        base = tf.keras.applications.MobileNetV2(include_top=False, weights="imagenet",
                                                   input_shape=(*image_size, 3))
    else:
        base = tf.keras.applications.EfficientNetB0(include_top=False, weights="imagenet",
                                                     input_shape=(*image_size, 3))
    base.trainable = False
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.30)(x)
    outputs = tf.keras.layers.Dense(len(class_names), activation="softmax", name="disease_class")(x)
    model = tf.keras.Model(inputs, outputs, name=f"{args.architecture}_plantvillage_15")
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=2, restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(args.output / "best_checkpoint.keras", monitor="val_loss",
                                           save_best_only=True),
    ]
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train_ds, validation_data=val_ds, epochs=args.head_epochs,
              class_weight=class_weights, callbacks=callbacks)

    print("Fine-tuning final backbone layers")
    base.trainable = True
    fine_tune_from = max(0, len(base.layers) - 30)
    for index, layer in enumerate(base.layers):
        layer.trainable = index >= fine_tune_from and not isinstance(layer, tf.keras.layers.BatchNormalization)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(train_ds, validation_data=val_ds, epochs=args.fine_tune_epochs,
              class_weight=class_weights, callbacks=callbacks)

    best = tf.keras.models.load_model(args.output / "best_checkpoint.keras")
    probabilities = best.predict(test_ds, verbose=1)
    predictions = probabilities.argmax(axis=1)
    truth = test["label_id"].to_numpy()
    accuracy = float(accuracy_score(truth, predictions))
    macro_f1 = float(f1_score(truth, predictions, average="macro", zero_division=0))
    print(f"Test accuracy: {accuracy:.4f}")
    print(f"Test macro-F1: {macro_f1:.4f}")
    print(classification_report(truth, predictions, labels=ids, target_names=class_names,
                                zero_division=0))

    best.save(args.output / "best_plant_disease_model.keras")
    (args.output / "labels.json").write_text(json.dumps({
        "class_names": class_names,
        "image_size": list(image_size),
        "input_pixels": "RGB float values in [0, 255]",
        "architecture": args.architecture,
    }, indent=2), encoding="utf-8")
    (args.output / "metrics.json").write_text(json.dumps({
        "architecture": args.architecture,
        "test_accuracy": accuracy,
        "test_macro_f1": macro_f1,
        "class_names": class_names,
        "test_classification_report": classification_report(
            truth, predictions, labels=ids, target_names=class_names, output_dict=True, zero_division=0),
    }, indent=2), encoding="utf-8")
    print(f"Artifacts saved to: {args.output.resolve()}")


if __name__ == "__main__":
    main()
