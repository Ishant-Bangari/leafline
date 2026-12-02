# Plant disease model training

This folder contains the image-classification training code, a model-comparison notebook, and saved model artifacts. The dataset is an external PlantVillage image folder with one subfolder per class; it is not bundled with the app.

The inspected dataset has 20,638 usable images across 15 classes for tomato, potato, and bell pepper. Both training workflows detect a duplicate nested `PlantVillage` directory if the supplied folder has one.

## Model used by the app

The backend's default model directory is `training/results`. It loads:

- `best_plant_disease_model.keras` — trained model weights and network structure
- `labels.json` — class order and image input details required to interpret outputs
- `metrics.json` — the saved held-out test metrics

The current default app artifact is the locally trained MobileNetV2 model. Its saved held-out results are **89.18% accuracy** and **88.26% macro-F1** on 3,096 PlantVillage test images. These numbers do not measure accuracy on independent field photos.

The backend lazily loads this model on the first diagnosis request and caches it for later requests. `PLANT_MODEL_DIR` can point to another directory, but it must contain the two expected filenames above. The notebook comparison outputs use a different selected-model filename and do not automatically replace the app's model.

## Train locally

The local runner is `train_local.py`. It uses TensorFlow/Keras, MobileNetV2 by default, ImageNet transfer learning, data augmentation, class weights, and stratified train/validation/test splits. It resizes input photos to 160 × 160 pixels. Training first learns a new classification head, then fine-tunes part of the pretrained network.

From the project root in PowerShell, provide the location of your PlantVillage folder explicitly:

```powershell
.\.venv-training\Scripts\python.exe training\train_local.py --dataset "D:\datasets\PlantVillage"
```

The path can be the outer folder or the inner folder containing the 15 class folders. To choose another architecture or output folder:

```powershell
.\.venv-training\Scripts\python.exe training\train_local.py --dataset "D:\datasets\PlantVillage" --architecture EfficientNetB0 --output training\my-results
```

Supported architecture values are `MobileNetV2` and `EfficientNetB0`. Training can take a while, especially on CPU. The default output is `training/results`; it writes the inference model, labels, metrics, and best validation checkpoint there. To refresh the model used by the app, use the default output location and preserve the expected model and labels filenames.

## Compare models with the notebook

`plant_disease_model_comparison.ipynb` trains EfficientNetB0 and MobileNetV2, compares them using validation macro-F1, then evaluates the selected candidate on the held-out test split. Set `DATASET_ROOT` in the notebook setup cell to the dataset location available in the notebook environment. Set or mount the output location as needed for that environment.

The checked-in notebook run selected EfficientNetB0, with **94.93% test accuracy** and **94.56% test macro-F1**. It saves candidate models and metrics under `training/model-comparison-output`. That directory is kept separate from `training/results`, which the backend uses by default. Treat the notebook result as a comparison experiment until its artifact is deliberately prepared for the backend's expected filenames and evaluated for the intended use.

## Understanding the metrics and limits

- **Accuracy** is the fraction of held-out images whose top prediction matched the known class.
- **Macro-F1** computes an F1 score per class and averages those scores, giving each class equal weight.
- A held-out PlantVillage score is not proof of performance on real farm photos, unfamiliar backgrounds, different cameras, or diseases outside these 15 classes.

Before using model predictions to guide field decisions, evaluate it on separate, expert-checked field photos. Treat a prediction as an initial clue, and confirm diagnoses and treatment decisions with a qualified local agricultural source.
