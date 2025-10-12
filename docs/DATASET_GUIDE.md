# YOLO Training Dataset Guide

## Overview

This guide explains how to collect, prepare, and organize a dataset for training a custom YOLO model for construction defect detection.

## Dataset Requirements

### Minimum Dataset Size

| Defect Type | Minimum Images | Recommended Images |
|-------------|----------------|-------------------|
| Cracks | 500 | 1000+ |
| Spalling | 300 | 500+ |
| Corrosion | 300 | 500+ |
| Water Damage | 300 | 500+ |
| Normal/Healthy | 500 | 1000+ |
| **Total** | **1900** | **3500+** |

### Image Quality Requirements

- **Resolution**: Minimum 640x640 pixels, recommended 1280x1280 or higher
- **Format**: JPG, PNG (JPG preferred for smaller file size)
- **Lighting**: Varied lighting conditions (bright, dim, shadows)
- **Angles**: Multiple viewing angles (straight-on, angled, close-up, far)
- **Context**: Include both isolated defects and defects in context

## Dataset Collection

### 1. Image Sources

**Primary Sources:**
- Construction site photographs
- Building inspection reports
- Maintenance documentation
- Engineering assessment archives
- Public datasets (see Resources section)

**Secondary Sources:**
- Stock photo websites (with proper licensing)
- Academic research databases
- Government infrastructure reports
- Insurance claim photos (anonymized)

### 2. Data Collection Checklist

- [ ] Obtain proper permissions/licenses for all images
- [ ] Ensure images represent real-world conditions
- [ ] Include diverse building types (concrete, brick, steel)
- [ ] Capture various defect severities (minor to critical)
- [ ] Include different environmental conditions (dry, wet, weathered)
- [ ] Collect images with different camera equipment
- [ ] Document image metadata (location, date, conditions)

### 3. Diversity Requirements

**Environmental Diversity:**
- Indoor vs outdoor
- Dry vs wet conditions
- Clean vs dirty surfaces
- Different times of day
- Various weather conditions

**Structural Diversity:**
- Walls, floors, ceilings
- Beams, columns, slabs
- Different materials (concrete, brick, steel, wood)
- New vs old buildings
- Residential vs commercial

**Defect Diversity:**
- Different sizes (small hairline to large)
- Different shapes (linear, branching, network)
- Different stages (early vs advanced)
- Single vs multiple defects
- Primary vs secondary damage

## Dataset Organization

### Directory Structure

```
dataset/
├── images/
│   ├── train/           # 70% of data
│   │   ├── img_001.jpg
│   │   ├── img_002.jpg
│   │   └── ...
│   ├── val/             # 20% of data
│   │   ├── img_501.jpg
│   │   └── ...
│   └── test/            # 10% of data
│       ├── img_701.jpg
│       └── ...
└── labels/
    ├── train/
    │   ├── img_001.txt
    │   ├── img_002.txt
    │   └── ...
    ├── val/
    │   ├── img_501.txt
    │   └── ...
    └── test/
        ├── img_701.txt
        └── ...
```

### Label Format (YOLO)

Each image `image_name.jpg` has a corresponding `image_name.txt` file with format:

```
<class_id> <x_center> <y_center> <width> <height>
```

Where:
- `class_id`: Integer (0 for crack, 1 for spalling, etc.)
- `x_center`, `y_center`: Center of bounding box (normalized 0-1)
- `width`, `height`: Box dimensions (normalized 0-1)

**Example label file (img_001.txt):**
```
0 0.45 0.32 0.15 0.08
0 0.67 0.55 0.12 0.06
1 0.23 0.78 0.20 0.15
```

## Annotation Process

### 1. Annotation Tools

**Recommended Tools:**
- [LabelImg](https://github.com/tzutalin/labelImg) - Free, easy to use
- [CVAT](https://github.com/opencv/cvat) - Advanced, team collaboration
- [Roboflow](https://roboflow.com/) - Cloud-based, auto-suggestions
- [Labelbox](https://labelbox.com/) - Enterprise solution

**Our Recommendation:** Start with LabelImg for simplicity

### 2. Annotation Guidelines

**General Rules:**
- Draw tight bounding boxes around defects
- Include entire defect area but minimize extra space
- For multiple defects, create separate boxes
- Be consistent with class definitions
- Don't annotate unclear or ambiguous defects
- Review and validate all annotations

**Crack Annotation:**
- Follow the crack path, including branches
- Include crack width indicators if visible
- Annotate the entire visible crack
- For hairline cracks, use minimum viable box

**Spalling Annotation:**
- Include the entire damaged area
- Include exposed rebar if visible
- Capture the boundary of material loss
- Note: overlapping with cracks is okay

**Corrosion Annotation:**
- Include rust stains and discoloration
- Annotate visible deterioration
- Include efflorescence if related

### 3. Quality Control

**Annotation Review Process:**
1. **First pass**: Initial annotation by annotator
2. **Second pass**: Peer review by another annotator
3. **Third pass**: Expert validation (10-20% sample)
4. **Corrections**: Fix inconsistencies and errors

**Quality Metrics:**
- Inter-annotator agreement > 90%
- Average annotation time < 2 min/image
- Expert validation accuracy > 95%

## Dataset Configuration

### data.yaml Configuration

Create `data.yaml` in project root:

```yaml
# Dataset paths
path: ./dataset  # Dataset root directory
train: images/train  # Train images (relative to 'path')
val: images/val      # Validation images (relative to 'path')
test: images/test    # Test images (relative to 'path')

# Classes
names:
  0: crack
  1: spalling
  2: corrosion
  3: water_damage
  4: delamination
  5: efflorescence

# Optional: class weights (if imbalanced)
weights:
  0: 1.0
  1: 1.2
  2: 1.1
  3: 1.1
  4: 1.3
  5: 1.0
```

## Training Process

### 1. Environment Setup

```bash
# Install dependencies
pip install ultralytics

# Verify GPU (optional)
python -c "import torch; print(torch.cuda.is_available())"
```

### 2. Training Script

```python
from ultralytics import YOLO

# Load pretrained model
model = YOLO('yolo11n.pt')  # nano model
# or: yolo11s.pt (small), yolo11m.pt (medium), yolo11l.pt (large), yolo11x.pt (xlarge)

# Train the model
results = model.train(
    data='data.yaml',
    epochs=100,                # Number of training epochs
    imgsz=640,                # Image size
    batch=16,                 # Batch size (adjust for GPU)
    patience=20,              # Early stopping patience
    save=True,                # Save checkpoints
    device=0,                 # GPU device (0, 1, 2, etc.) or 'cpu'
    workers=8,                # Number of worker threads
    project='runs/detect',    # Project directory
    name='construction_defects',  # Experiment name
    exist_ok=False,           # Overwrite existing project
    pretrained=True,          # Use pretrained weights
    optimizer='AdamW',        # Optimizer
    lr0=0.01,                # Initial learning rate
    lrf=0.01,                # Final learning rate
    momentum=0.937,          # SGD momentum
    weight_decay=0.0005,     # Optimizer weight decay
    warmup_epochs=3,         # Warmup epochs
    box=7.5,                 # Box loss gain
    cls=0.5,                 # Class loss gain
    dfl=1.5,                 # DFL loss gain
    augment=True,            # Use augmentation
    mosaic=1.0,              # Mosaic augmentation probability
    mixup=0.0,               # Mixup augmentation probability
)
```

### 3. Monitor Training

Training metrics to watch:
- **mAP@0.5**: Mean Average Precision (target: > 0.8)
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)
- **Loss**: Should decrease steadily

View training curves:
```bash
tensorboard --logdir runs/detect/construction_defects
```

### 4. Model Evaluation

```python
# Validate model
metrics = model.val()
print(f"mAP50: {metrics.box.map50}")
print(f"mAP50-95: {metrics.box.map}")

# Test on specific images
results = model.predict('path/to/test_image.jpg', save=True)

# Export model
model.export(format='onnx')  # or 'torchscript', 'tensorflow', etc.
```

## Best Practices

### Data Augmentation

YOLO includes built-in augmentation:
- Mosaic (combine 4 images)
- MixUp (blend images)
- Random scaling
- Random cropping
- Color jittering
- Flipping (horizontal/vertical)

### Handling Class Imbalance

If some defect types are rare:
1. **Oversample** minority classes
2. **Use class weights** in training
3. **Focal loss** for hard examples
4. **Collect more** underrepresented samples

### Preventing Overfitting

- Use data augmentation
- Early stopping (patience parameter)
- Dropout/regularization (built into YOLO)
- More training data
- Reduce model complexity (use yolo11n instead of yolo11x)

## Resources

### Public Datasets

1. **Crack Detection:**
   - [Crack500](https://github.com/fyangneil/pavement-crack-detection)
   - [CrackForest](https://github.com/cuilimeng/CrackForest-dataset)
   - [SDNET2018](https://digitalcommons.usu.edu/all_datasets/48/)

2. **General Construction:**
   - [Construction Safety](https://www.kaggle.com/datasets/snehilsanyal/construction-site-safety-image-dataset-roboflow)
   - [Building Defects (Roboflow Universe)](https://universe.roboflow.com/)

3. **Infrastructure:**
   - [Bridge Defects](https://www.kaggle.com/datasets/cse-iitkgp/bridge-inspection-dataset)
   - [Concrete Defects](https://data.mendeley.com/datasets/jbk7zrr828/1)

### Annotation Services

If you need help with annotation:
- Amazon Mechanical Turk
- Scale AI
- Labelbox Teams
- CloudFactory
- Hive AI

### Tools & Libraries

- **Data Management**: DVC, Roboflow
- **Augmentation**: Albumentations, imgaug
- **Monitoring**: Weights & Biases, TensorBoard
- **Deployment**: ONNX Runtime, TensorRT

## Checklist

- [ ] Collected minimum required images per class
- [ ] Images are high quality and diverse
- [ ] Obtained proper permissions/licenses
- [ ] Organized dataset directory structure
- [ ] Annotated all images with bounding boxes
- [ ] Performed quality control on annotations
- [ ] Split dataset (70/20/10 train/val/test)
- [ ] Created data.yaml configuration
- [ ] Set up training environment
- [ ] Trained initial model
- [ ] Evaluated model performance
- [ ] Iterated based on results

## Support

For questions about dataset preparation:
- Check [Ultralytics Documentation](https://docs.ultralytics.com/)
- Visit [YOLO Community Forum](https://github.com/ultralytics/ultralytics/discussions)
- Review this project's issues on GitHub

---

**Good luck with your training! 🚀**
