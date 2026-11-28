import json
from pathlib import Path

path = Path('training/plant_disease_model_comparison.ipynb')
notebook = json.loads(path.read_text(encoding='utf-8'))

train_cell = next(
    cell for cell in notebook['cells']
    if cell.get('cell_type') == 'code' and "candidate_names = ['EfficientNetB0', 'MobileNetV2']" in ''.join(cell.get('source', []))
)
source = ''.join(train_cell['source'])
source = source.replace(
    'candidate_names = [\'EfficientNetB0\', \'MobileNetV2\']\nvalidation_results = {}\n',
    'candidate_names = [\'EfficientNetB0\', \'MobileNetV2\']\nvalidation_results = {}\ntraining_histories = {}\n',
)
source = source.replace(
    "    model.fit(train_ds, validation_data=val_ds, epochs=HEAD_EPOCHS,\n              class_weight=class_weights, callbacks=make_callbacks())\n",
    "    head_history = model.fit(train_ds, validation_data=val_ds, epochs=HEAD_EPOCHS,\n                              class_weight=class_weights, callbacks=make_callbacks())\n",
)
source = source.replace(
    "    model.fit(train_ds, validation_data=val_ds, epochs=FINE_TUNE_EPOCHS,\n              class_weight=class_weights, callbacks=make_callbacks())\n",
    "    fine_tune_history = model.fit(train_ds, validation_data=val_ds, epochs=FINE_TUNE_EPOCHS,\n                                   class_weight=class_weights, callbacks=make_callbacks())\n    training_histories[architecture] = {\n        'head': head_history.history,\n        'fine_tune': fine_tune_history.history,\n    }\n",
)
if 'training_histories[architecture]' not in source:
    raise RuntimeError('Could not patch the model-fit calls; notebook left unchanged.')
train_cell['source'] = source.splitlines(keepends=True)

if any(cell.get('metadata', {}).get('id') == 'evaluation-plots' for cell in notebook['cells']):
    raise RuntimeError('Plot cells already exist; refusing to add duplicate cells.')

notebook['cells'].append({
    'cell_type': 'markdown',
    'metadata': {'id': 'evaluation-plots-intro'},
    'source': [
        '## Training curves and class-wise prediction counts\n',
        '\n',
        'After the selected model is evaluated on the held-out test split, these plots show the training and validation accuracy/loss for each epoch, the multiclass confusion matrix, and one-vs-rest true/false positive/negative counts for every class.'
    ],
})
notebook['cells'].append({
    'cell_type': 'code',
    'execution_count': None,
    'metadata': {'id': 'evaluation-plots'},
    'outputs': [],
    'source': [
        'import matplotlib.pyplot as plt\n',
        '\n',
        '# Plot both training phases on one epoch axis for each candidate model.\n',
        'fig, axes = plt.subplots(2, 2, figsize=(14, 9))\n',
        "metrics_to_plot = [('accuracy', 'Accuracy'), ('loss', 'Loss')]\n",
        "colors = {'EfficientNetB0': '#2E7D32', 'MobileNetV2': '#1565C0'}\n",
        '\n',
        'for row, architecture in enumerate(candidate_names):\n',
        "    phases = training_histories[architecture]\n",
        "    head_epochs = len(phases['head'].get('loss', []))\n",
        "    for col, (metric, title) in enumerate(metrics_to_plot):\n",
        '        ax = axes[row, col]\n',
        '        for key, label, style in [(metric, \'Training\', \'-\'), (f\'val_{metric}\', \'Validation\', \'--\')]:\n',
        "            values = phases['head'].get(key, []) + phases['fine_tune'].get(key, [])\n",
        '            if values:\n',
        '                epochs = np.arange(1, len(values) + 1)\n',
        '                ax.plot(epochs, values, linestyle=style, marker=\'o\', markersize=3,\n',
        '                        color=colors[architecture], alpha=1.0 if label == \'Training\' else 0.72,\n',
        '                        label=label)\n',
        '        if head_epochs and head_epochs < len(phases[\'head\'].get(metric, [] ) + phases[\'fine_tune\'].get(metric, [])):\n',
        '            ax.axvline(head_epochs + 0.5, color=\'#777777\', linewidth=1, linestyle=\':\')\n',
        '            ax.text(head_epochs + 0.65, 0.97, \'fine-tuning starts\', rotation=90,\n',
        '                    transform=ax.get_xaxis_transform(), va=\'top\', fontsize=8, color=\'#555555\')\n',
        '        ax.set_title(f\'{architecture} - {title}\')\n',
        '        ax.set_xlabel(\'Epoch\')\n',
        "        ax.set_ylabel(title if metric == 'loss' else 'Accuracy')\n",
        '        ax.grid(True, alpha=0.25)\n',
        '        ax.legend()\n',
        'fig.suptitle(\'Training and validation history by epoch\', fontsize=15, y=1.01)\n',
        'fig.tight_layout()\n',
        'plt.show()\n',
        '\n',
        '# Build the multiclass confusion matrix in a fixed label order. Rows are true\n',
        '# classes and columns are predicted classes.\n',
        'cm = confusion_matrix(test_truth, test_predictions, labels=np.arange(len(class_names)))\n',
        '\n',
        'def readable_class_name(label):\n',
        "    if label.startswith('Pepper__bell___'):\n",
        "        crop, name = 'Bell pepper', label.removeprefix('Pepper__bell___')\n",
        "    elif label.startswith('Potato___'):\n",
        "        crop, name = 'Potato', label.removeprefix('Potato___')\n",
        "    elif label.startswith('Tomato_'):\n",
        "        crop, name = 'Tomato', label.removeprefix('Tomato_')\n",
        "    else:\n",
        "        crop, name = '', label\n",
        "    name = name.replace('__', ' ').replace('_', ' ')\n",
        "    return f'{crop}: {name}' if crop else name\n",
        '\n',
        'plot_labels = [readable_class_name(name) for name in class_names]\n',
        'fig, ax = plt.subplots(figsize=(13, 11))\n',
        "image = ax.imshow(cm, cmap='YlGn')\n",
        "ax.set_xticks(np.arange(len(plot_labels)), labels=plot_labels, rotation=75, ha='right', fontsize=8)\n",
        "ax.set_yticks(np.arange(len(plot_labels)), labels=plot_labels, fontsize=8)\n",
        "ax.set_xlabel('Predicted class')\n",
        "ax.set_ylabel('True class')\n",
        "ax.set_title(f'{winner} - held-out test confusion matrix (counts)')\n",
        'threshold = cm.max() / 2 if cm.size else 0\n',
        'for row in range(cm.shape[0]):\n',
        '    for col in range(cm.shape[1]):\n',
        "        ax.text(col, row, f'{cm[row, col]}', ha='center', va='center',\n",
        "                color='white' if cm[row, col] > threshold else '#243126', fontsize=7)\n",
        'fig.colorbar(image, ax=ax, label=\'Number of test images\', fraction=0.046, pad=0.04)\n',
        'fig.tight_layout()\n',
        'plt.show()\n',
        '\n',
        '# For each class, treat that class as positive and all remaining classes as\n',
        '# negative. This produces true-positive, false-positive, false-negative,\n',
        '# and true-negative counts using the same held-out test predictions.\n',
        'tp = np.diag(cm)\n',
        'fn = cm.sum(axis=1) - tp\n',
        'fp = cm.sum(axis=0) - tp\n',
        'tn = cm.sum() - (tp + fp + fn)\n',
        "counts_by_class = {'True positive': tp, 'True negative': tn,\n",
        "                   'False positive': fp, 'False negative': fn}\n",
        "count_colors = {'True positive': '#2E7D32', 'True negative': '#558B2F',\n",
        "                'False positive': '#EF6C00', 'False negative': '#C62828'}\n",
        'fig, axes = plt.subplots(2, 2, figsize=(15, 11), sharey=True)\n',
        'for ax, (metric_name, values) in zip(axes.flat, counts_by_class.items()):\n',
        '    bars = ax.barh(np.arange(len(plot_labels)), values, color=count_colors[metric_name])\n',
        '    ax.set_title(metric_name)\n',
        '    ax.set_xlabel(\'Count\')\n',
        "    ax.set_yticks(np.arange(len(plot_labels)), labels=plot_labels, fontsize=8)\n",
        '    ax.invert_yaxis()\n',
        '    ax.grid(axis=\'x\', alpha=0.25)\n',
        '    offset = max(int(values.max() * 0.01), 1) if len(values) else 1\n',
        '    for bar, value in zip(bars, values):\n',
        '        ax.text(bar.get_width() + offset, bar.get_y() + bar.get_height() / 2,\n',
        "                f'{int(value)}', va='center', fontsize=7)\n",
        'fig.suptitle(\'One-vs-rest prediction counts by class\', fontsize=15, y=1.01)\n',
        'fig.tight_layout()\n',
        'plt.show()\n',
    ],
})

path.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Updated {path} with epoch history capture and final plots; {len(notebook["cells"])} total cells.')
