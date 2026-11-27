# Plant disease model training

The inspected PlantVillage extraction contains 20,638 usable images across 15 tomato, potato, and bell pepper classes. The outer folder has a duplicate `PlantVillage` subfolder; both training options below detect and use the inner copy to avoid counting the images twice.

## Local training on Windows

The local runner trains MobileNetV2 by default, using ImageNet transfer learning, class weighting, a stratified train/validation/test split, and a smaller 160 px input to keep CPU training manageable.

The project environment used Python 3.13, TensorFlow 2.21, pandas, and scikit-learn. To run it again from the project root:

```powershell
.\.venv-training\Scripts\python.exe training\train_local.py
```

To use another dataset folder or EfficientNetB0:

```powershell
.\.venv-training\Scripts\python.exe training\train_local.py --dataset "D:\PlantVillage" --architecture EfficientNetB0
```

The current local Windows setup uses CPU only. A complete run can take a while; TensorFlow does not support GPU training on native Windows in current releases. A compatible GPU setup uses WSL2, or the Colab notebook below.

The completed MobileNetV2 run is in `results/`:

- `best_plant_disease_model.keras` — selected checkpoint for inference
- `labels.json` — ordered class names and input details
- `metrics.json` — held-out test score and per-class report
- `best_checkpoint.keras` — checkpoint with the best validation loss

## Colab comparison

Open `plant_disease_model_comparison.ipynb` in Google Colab to compare ImageNet-pretrained EfficientNetB0 and MobileNetV2. Select a GPU runtime, upload the outer dataset folder to Drive, set `DATASET_ROOT` to it, and run the notebook from top to bottom. It saves the candidates and selected model to `leafline-training` in Drive.

## Evaluation limits

The test score measures performance on held-out PlantVillage images. Those images do not establish accuracy on field photos or diagnoses outside the 15 included classes. Before using predictions to guide farmers, evaluate the model on separate, correctly labeled field photos and review any treatment advice with a qualified agricultural source.
