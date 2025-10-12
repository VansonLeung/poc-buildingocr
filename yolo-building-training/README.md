# YOLO11 Building Defect Training Toolkit

Complete toolkit for training YOLO11 models to detect building defects.

## 📋 Overview

This toolkit provides everything you need to train a custom YOLO11 model for detecting building defects such as:
- Cracks (wall cracks, floor cracks, ceiling cracks)
- Spalling (concrete deterioration)
- Corrosion (rust on reinforcement bars)
- Water damage/staining
- Structural deformation
- Missing/damaged components

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd yolo-building-training
pip install -r requirements.txt
```

### 2. Prepare Your Dataset

**Option A: Use Existing Dataset**
```bash
# Download a pre-labeled building defect dataset
python download_dataset.py
```

**Option B: Label Your Own Images**
```bash
# Install Label Studio or use Roboflow
# See "Dataset Preparation" section below
```

### 3. Organize Dataset Structure

Your dataset should follow this structure:
```
dataset/
├── images/
│   ├── train/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   │   └── ...
│   ├── val/
│   │   ├── image1.jpg
│   │   └── ...
│   └── test/
│       ├── image1.jpg
│       └── ...
└── labels/
    ├── train/
    │   ├── image1.txt
    │   ├── image2.txt
    │   └── ...
    ├── val/
    │   ├── image1.txt
    │   └── ...
    └── test/
        ├── image1.txt
        └── ...
```

### 4. Configure Training

Edit `config.yaml`:
```yaml
# Path to dataset
path: ./dataset

# Classes
names:
  0: crack
  1: spalling
  2: corrosion
  3: water_damage
  4: deformation

# Training parameters
epochs: 100
batch: 16
imgsz: 640
```

### 5. Start Training

```bash
# Basic training
python train.py

# Advanced training with custom parameters
python train.py --epochs 150 --batch 32 --img 1280

# Resume training from checkpoint
python train.py --resume runs/train/exp/weights/last.pt
```

### 6. Evaluate Model

```bash
# Test on validation set
python validate.py --weights runs/train/exp/weights/best.pt

# Test on specific images
python predict.py --weights runs/train/exp/weights/best.pt --source path/to/images
```

### 7. Export Model

```bash
# Export for production use
python export.py --weights runs/train/exp/weights/best.pt --format onnx
```

## 📊 Dataset Preparation

### Using Roboflow (Recommended)

1. **Create Account**: Sign up at [roboflow.com](https://roboflow.com)

2. **Create Project**: 
   - Project Type: Object Detection
   - Annotation Group: Building Defects

3. **Upload Images**:
   - Upload 500-1000+ images of building defects
   - More images = better model

4. **Annotate**:
   - Draw bounding boxes around defects
   - Label each box with defect type
   - Use consistent labeling

5. **Generate Dataset**:
   - Train/Val/Test split: 70/20/10
   - Augmentations: Recommended
   - Format: YOLOv11
   - Export: Download or use API

6. **Import to Toolkit**:
   ```bash
   python import_roboflow.py --api-key YOUR_KEY --workspace YOUR_WORKSPACE --project YOUR_PROJECT
   ```

### Using Label Studio (Free & Open Source)

1. **Install Label Studio**:
   ```bash
   pip install label-studio
   label-studio start
   ```

2. **Create Project**:
   - Open http://localhost:8080
   - Create new project
   - Import images
   - Use Rectangle labeling interface

3. **Export Annotations**:
   - Export as YOLO format
   - Move to dataset folder

### Manual Annotation Format

YOLO format (one `.txt` file per image):
```
# Format: <class_id> <x_center> <y_center> <width> <height>
# All values normalized to 0-1

0 0.5 0.3 0.2 0.15    # crack
1 0.7 0.6 0.1 0.1    # spalling
```

Where:
- `class_id`: Integer (0 for crack, 1 for spalling, etc.)
- `x_center, y_center`: Center point of bounding box (0-1)
- `width, height`: Box dimensions (0-1)

## 🎯 Recommended Datasets

### Pre-labeled Building Defect Datasets

1. **CODEBRIM** (Concrete Defects)
   - 6,000+ images
   - 6 defect types
   - Bridge inspection focus
   - [Download](https://zenodo.org/record/2620293)

2. **Crack Detection Dataset**
   - 40,000+ crack images
   - Binary classification
   - Various surfaces
   - [Kaggle](https://www.kaggle.com/datasets/arunrk7/surface-crack-detection)

3. **Building Defect Dataset (Custom)**
   - Use `download_dataset.py` to fetch
   - Curated building defects
   - 1,000+ labeled images

### Creating Your Own Dataset

**Tips for collecting images:**
- Use high-resolution images (1920x1080 minimum)
- Capture various lighting conditions
- Include different defect severities
- Photograph from multiple angles
- Ensure clear, focused images
- Aim for 500-1000+ images per class

## 🏋️ Training Guide

### Training Parameters Explained

```python
# Basic parameters
epochs=100           # Number of training iterations
batch=16            # Images per batch (adjust based on GPU memory)
imgsz=640           # Input image size (640, 1280, or 1920)

# Learning rate
lr0=0.01            # Initial learning rate
lrf=0.01            # Final learning rate

# Augmentation
hsv_h=0.015         # Hue augmentation
hsv_s=0.7           # Saturation augmentation
hsv_v=0.4           # Value augmentation
degrees=0.0         # Rotation (+/- degrees)
translate=0.1       # Translation (+/- fraction)
scale=0.5           # Scaling (+/- gain)
shear=0.0           # Shear (+/- degrees)
flipud=0.0          # Vertical flip probability
fliplr=0.5          # Horizontal flip probability
mosaic=1.0          # Mosaic augmentation

# Model
model='yolo11n.pt'  # n=nano, s=small, m=medium, l=large, x=xlarge
```

### GPU Memory Requirements

| Model | Batch Size | Image Size | GPU Memory |
|-------|-----------|-----------|------------|
| YOLO11n | 16 | 640 | 2-4 GB |
| YOLO11s | 16 | 640 | 4-6 GB |
| YOLO11m | 8 | 640 | 6-8 GB |
| YOLO11l | 4 | 640 | 8-12 GB |

### Training on CPU vs GPU

**GPU Training (Recommended)**:
```bash
# Will auto-detect CUDA/MPS
python train.py
```

**CPU Training (Slower)**:
```bash
python train.py --device cpu
```

**Apple Silicon (M1/M2/M3)**:
```bash
# Uses MPS acceleration
python train.py --device mps
```

### Monitoring Training

Training metrics saved to:
- `runs/train/exp/weights/best.pt` - Best model
- `runs/train/exp/weights/last.pt` - Latest checkpoint
- `runs/train/exp/results.png` - Training curves
- `runs/train/exp/confusion_matrix.png` - Confusion matrix

View with TensorBoard:
```bash
tensorboard --logdir runs/train
```

## 🧪 Model Evaluation

### Metrics Explained

**Precision**: Of all predicted defects, how many were correct?
- High precision = few false positives
- Target: > 0.85

**Recall**: Of all actual defects, how many did we find?
- High recall = few false negatives
- Target: > 0.80

**mAP50**: Mean Average Precision at IoU=0.50
- Overall detection accuracy
- Target: > 0.75

**mAP50-95**: Mean AP from IoU 0.5 to 0.95
- Stricter accuracy metric
- Target: > 0.50

### Validation

```bash
# Validate on test set
python validate.py --weights runs/train/exp/weights/best.pt --data config.yaml

# Get detailed metrics
python validate.py --weights runs/train/exp/weights/best.pt --save-json --save-conf
```

### Testing Individual Images

```bash
# Single image
python predict.py --weights runs/train/exp/weights/best.pt --source image.jpg

# Directory
python predict.py --weights runs/train/exp/weights/best.pt --source images/

# Video
python predict.py --weights runs/train/exp/weights/best.pt --source video.mp4

# Webcam
python predict.py --weights runs/train/exp/weights/best.pt --source 0
```

## 🔧 Troubleshooting

### Common Issues

**1. Out of Memory Error**
```bash
# Reduce batch size
python train.py --batch 8

# Reduce image size
python train.py --imgsz 416
```

**2. Low mAP / Poor Performance**
- Collect more diverse training data (500+ images per class)
- Check annotation quality (fix mislabeled boxes)
- Increase training epochs (100-300)
- Try data augmentation
- Use larger model (yolo11m or yolo11l)

**3. Model Doesn't Detect Anything**
- Verify dataset format (check labels match images)
- Check class IDs in config.yaml
- Ensure sufficient training (100+ epochs)
- Validate with known-good images

**4. Slow Training**
- Use GPU instead of CPU
- Reduce image size (--imgsz 416)
- Use smaller model (yolo11n)
- Reduce batch size

**5. Model Overfitting**
- Add more training data
- Increase augmentation
- Reduce model size
- Early stopping (monitor val metrics)

## 📦 Model Deployment

### Export Formats

```bash
# PyTorch (default)
python export.py --weights best.pt --format torchscript

# ONNX (recommended for production)
python export.py --weights best.pt --format onnx

# TensorFlow
python export.py --weights best.pt --format tflite

# CoreML (for iOS)
python export.py --weights best.pt --format coreml
```

### Use in Main Application

1. **Copy trained model**:
   ```bash
   cp runs/train/exp/weights/best.pt ../models/yolo/best.pt
   ```

2. **Update config**:
   Edit `.env`:
   ```
   YOLO_MODEL_PATH=models/yolo/best.pt
   ```

3. **Test in GUI**:
   ```bash
   cd ..
   python app_gui.py
   ```

## 📈 Best Practices

### Data Collection
- ✅ 500-1000+ images per defect class
- ✅ Diverse lighting conditions
- ✅ Multiple angles and distances
- ✅ Include edge cases
- ✅ High resolution (1920x1080+)
- ❌ Avoid blurry images
- ❌ Don't over-represent one class

### Annotation
- ✅ Tight bounding boxes
- ✅ Consistent labeling
- ✅ Label all instances
- ✅ Include difficult cases
- ❌ Don't skip small objects
- ❌ Avoid overlapping boxes
- ❌ Don't label occluded objects

### Training
- ✅ Start with pretrained weights
- ✅ Train for 100-300 epochs
- ✅ Use data augmentation
- ✅ Monitor validation metrics
- ✅ Save best model
- ❌ Don't overfit
- ❌ Don't stop training too early

### Validation
- ✅ Use separate test set
- ✅ Test on real-world images
- ✅ Check all classes
- ✅ Validate edge cases
- ❌ Don't evaluate on training data

## 🔗 Resources

### Documentation
- [Ultralytics YOLO Docs](https://docs.ultralytics.com/)
- [YOLO11 Paper](https://arxiv.org/abs/2305.09972)
- [Training Tips](https://docs.ultralytics.com/guides/model-training-tips/)

### Tools
- [Roboflow](https://roboflow.com) - Dataset labeling & management
- [Label Studio](https://labelstud.io/) - Open-source labeling
- [CVAT](https://cvat.org/) - Computer Vision Annotation Tool
- [Makesense.ai](https://makesense.ai/) - Browser-based labeling

### Datasets
- [CODEBRIM](https://zenodo.org/record/2620293) - Concrete defects
- [Crack500](https://github.com/fyangneil/pavement-crack-detection) - Pavement cracks
- [Roboflow Universe](https://universe.roboflow.com/) - Public datasets

## 💡 Tips for Success

1. **Start Small**: Begin with yolo11n model and small dataset
2. **Iterate**: Train → Evaluate → Collect more data → Retrain
3. **Balance Dataset**: Equal representation of all classes
4. **Augmentation**: Use built-in augmentations for variety
5. **Patience**: Training takes time, 100+ epochs typical
6. **Hardware**: GPU significantly speeds up training
7. **Validation**: Always test on unseen images
8. **Real-world Testing**: Test in actual deployment conditions

## 🎓 Next Steps

After training your model:

1. ✅ **Validate Performance**: Test on real building images
2. ✅ **Integrate**: Copy model to main app
3. ✅ **Monitor**: Track detection accuracy in production
4. ✅ **Iterate**: Collect misclassified images and retrain
5. ✅ **Optimize**: Export to ONNX for faster inference
6. ✅ **Deploy**: Use in mobile/edge devices if needed

## 📞 Support

For issues or questions:
1. Check `troubleshooting.md`
2. Review Ultralytics documentation
3. Post in discussions (GitHub Discussions)
4. Check logs in `runs/train/exp/`

---

**Happy Training! 🚀**

Build better models, detect more defects, improve building safety.
