# Defect Detection Implementation Guide

## Overview

This guide covers implementing automated defect detection using YOLOv8 and classical computer vision techniques for construction inspection.

## Architecture

```
Image Input → Preprocessing → Detection Models → Post-processing → Analysis Report
                                    ↓
                              [YOLO + Classical CV]
```

## Detectable Defects

- **Cracks**: Concrete, wall, pavement
- **Spalling**: Concrete degradation
- **Corrosion**: Exposed rebar, metal deterioration
- **Water Damage**: Stains, moisture
- **Deformation**: Structural displacement
- **Exposed Rebar**: Reinforcement exposure
- **Scaling**: Surface deterioration
- **Efflorescence**: Mineral deposits

## Implementation

### 1. YOLO-based Detection

```python
from src.defect_detection import YOLODefectDetector

# Initialize detector
detector = YOLODefectDetector(
    model_path="models/yolo/best.pt",  # Your trained model
    confidence_threshold=0.5,
    iou_threshold=0.45
)

# Detect defects
result = detector.detect(
    "path/to/construction_photo.jpg",
    return_annotated=True
)

# Access results
print(f"Detected {result['detection_count']} defects")
for det in result['detections']:
    print(f"  {det['class']}: {det['confidence']:.2f} ({det['severity']})")

# Save annotated image
if 'annotated_image' in result:
    import cv2
    cv2.imwrite("annotated.jpg", result['annotated_image'])
```

### 2. Classical Crack Detection

```python
from src.defect_detection import CrackDetector

# Initialize crack detector
crack_detector = CrackDetector(
    min_crack_length=50,
    max_crack_width=20
)

# Detect cracks
result = crack_detector.detect_cracks("concrete_wall.jpg")

print(f"Found {result['cracks_detected']} cracks")
print(f"Summary: {result['summary']}")

# Save visualization
import cv2
cv2.imwrite("crack_detection.jpg", result['visualization'])

# Analyze individual cracks
for i, crack in enumerate(result['cracks']):
    print(f"\nCrack {i+1}:")
    print(f"  Length: {crack['length']:.2f} px")
    print(f"  Width: {crack['width']:.2f} px")
    print(f"  Severity: {crack['severity']}")
    print(f"  Angle: {crack['angle']:.2f}°")
```

### 3. Combined Detection

```python
from src.defect_detection import YOLODefectDetector, CrackDetector

# Initialize both detectors
yolo = YOLODefectDetector()
crack = CrackDetector()

# Run both detections
image_path = "building_facade.jpg"

yolo_result = yolo.detect(image_path)
crack_result = crack.detect_cracks(image_path)

# Combine results
all_defects = {
    'yolo_defects': yolo_result['detections'],
    'cracks': crack_result['cracks'],
    'total_issues': (
        yolo_result['detection_count'] + 
        crack_result['cracks_detected']
    )
}

print(f"Total defects found: {all_defects['total_issues']}")
```

### 4. Batch Processing

```python
from pathlib import Path
from src.defect_detection import YOLODefectDetector

detector = YOLODefectDetector()

# Get all images from directory
image_dir = Path("data/raw/inspection_photos")
images = list(image_dir.glob("*.jpg"))

# Process batch
results = detector.detect_batch(
    images,
    save_results=True,
    output_dir=Path("data/outputs/annotated")
)

# Generate summary
summary = {
    'total_images': len(results),
    'total_defects': sum(r.get('detection_count', 0) for r in results),
    'by_severity': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
}

for result in results:
    if 'summary' in result:
        for severity, count in result['summary']['by_severity'].items():
            summary['by_severity'][severity] += count

print(f"Processed {summary['total_images']} images")
print(f"Found {summary['total_defects']} defects")
print(f"Severity distribution: {summary['by_severity']}")
```

## Training Custom YOLO Model

### 1. Prepare Dataset

Organize your dataset in YOLO format:

```
dataset/
├── images/
│   ├── train/
│   │   ├── img1.jpg
│   │   ├── img2.jpg
│   │   └── ...
│   └── val/
│       ├── img1.jpg
│       └── ...
└── labels/
    ├── train/
    │   ├── img1.txt
    │   ├── img2.txt
    │   └── ...
    └── val/
        ├── img1.txt
        └── ...
```

Label format (one line per object):
```
class_id center_x center_y width height
```

Example `img1.txt`:
```
0 0.5 0.5 0.3 0.4
1 0.7 0.3 0.2 0.3
```

### 2. Create Dataset YAML

Create `data/defect_dataset.yaml`:

```yaml
# Dataset paths
path: /absolute/path/to/dataset
train: images/train
val: images/val

# Classes
nc: 8  # number of classes
names: ['crack', 'spalling', 'corrosion', 'water_damage', 
        'deformation', 'exposed_rebar', 'scaling', 'efflorescence']
```

### 3. Train Model

```python
from src.defect_detection import YOLODefectDetector

detector = YOLODefectDetector()

# Train
detector.train(
    data_yaml='data/defect_dataset.yaml',
    epochs=100,
    imgsz=640,
    batch=16
)

# Model will be saved to: defect_detection/train/weights/best.pt
```

### 4. Evaluate Model

```python
from ultralytics import YOLO

# Load trained model
model = YOLO('defect_detection/train/weights/best.pt')

# Validate on test set
metrics = model.val()

print(f"mAP50: {metrics.box.map50}")
print(f"mAP50-95: {metrics.box.map}")
```

## Best Practices

### 1. Image Preprocessing

```python
from src.utils.image_utils import (
    load_image,
    resize_image,
    enhance_contrast
)

# Load and preprocess
image = load_image("photo.jpg")
image = resize_image(image, max_size=1920)
image = enhance_contrast(image)

# Then detect
result = detector.detect(image)
```

### 2. Confidence Thresholds

```python
# Adjust based on your needs
detector = YOLODefectDetector(
    confidence_threshold=0.3,  # Lower = more detections, more false positives
    iou_threshold=0.5          # Higher = fewer overlapping boxes
)
```

### 3. Multi-scale Detection

```python
# For detecting defects at different scales
from ultralytics import YOLO

model = YOLO('best.pt')

# Detect at multiple scales
results = model.predict(
    'image.jpg',
    imgsz=[640, 1280],  # Multiple image sizes
    augment=True        # Test-time augmentation
)
```

### 4. Severity Assessment

Customize severity assessment:

```python
class CustomYOLODetector(YOLODefectDetector):
    def _assess_severity(self, defect_class, confidence):
        """Custom severity assessment"""
        
        # Critical defects
        if defect_class == 'exposed_rebar':
            return 'critical'
        
        # Based on confidence and type
        if defect_class == 'crack':
            if confidence > 0.8:
                return 'high'
            elif confidence > 0.6:
                return 'medium'
            else:
                return 'low'
        
        return super()._assess_severity(defect_class, confidence)
```

## Use Cases

### Use Case 1: Concrete Structure Inspection

```python
from src.defect_detection import YOLODefectDetector, CrackDetector
import cv2

# Load image
image_path = "concrete_beam.jpg"

# Detect with YOLO
yolo = YOLODefectDetector()
yolo_result = yolo.detect(image_path)

# Detect cracks specifically
crack_detector = CrackDetector()
crack_result = crack_detector.detect_cracks(image_path)

# Create report
report = {
    'image': image_path,
    'general_defects': yolo_result['detections'],
    'crack_analysis': {
        'count': crack_result['cracks_detected'],
        'max_length': crack_result['summary']['max_length'],
        'severity': crack_result['summary']['by_severity']
    },
    'recommendation': 'Immediate inspection required' if 
                     crack_result['summary']['by_severity']['critical'] > 0
                     else 'Regular monitoring'
}

print(f"Report for {report['image']}")
print(f"  General defects: {len(report['general_defects'])}")
print(f"  Cracks: {report['crack_analysis']['count']}")
print(f"  Recommendation: {report['recommendation']}")
```

### Use Case 2: Bridge Inspection

```python
from pathlib import Path
from src.defect_detection import YOLODefectDetector

detector = YOLODefectDetector(confidence_threshold=0.4)

# Process bridge inspection photos
bridge_photos = Path("inspections/bridge_001")
results = []

for photo in bridge_photos.glob("*.jpg"):
    result = detector.detect(photo)
    
    # Check for critical defects
    critical = [d for d in result['detections'] 
                if d['severity'] == 'critical']
    
    if critical:
        print(f"⚠️  CRITICAL: {photo.name}")
        for defect in critical:
            print(f"    {defect['class']}: {defect['confidence']:.2f}")
    
    results.append(result)

# Generate summary report
total_critical = sum(
    len([d for d in r['detections'] if d['severity'] == 'critical'])
    for r in results
)

print(f"\nBridge Inspection Summary:")
print(f"  Photos analyzed: {len(results)}")
print(f"  Critical defects: {total_critical}")
```

### Use Case 3: Automated Inspection Pipeline

```python
from src.defect_detection import YOLODefectDetector, CrackDetector
from src.llm import OpenAIAnalyzer
import json

class InspectionPipeline:
    def __init__(self):
        self.yolo = YOLODefectDetector()
        self.crack = CrackDetector()
        self.llm = OpenAIAnalyzer()
    
    def inspect(self, image_path):
        # Step 1: Detect with CV models
        yolo_result = self.yolo.detect(image_path)
        crack_result = self.crack.detect_cracks(image_path)
        
        # Step 2: Analyze with LLM
        llm_analysis = self.llm.analyze_defects(
            image_path,
            detected_defects=yolo_result['detections']
        )
        
        # Step 3: Combine results
        report = {
            'image': image_path,
            'cv_detection': {
                'yolo': yolo_result,
                'cracks': crack_result
            },
            'ai_analysis': llm_analysis['analysis'],
            'timestamp': str(datetime.now())
        }
        
        return report

# Use pipeline
pipeline = InspectionPipeline()
report = pipeline.inspect("building.jpg")

# Save report
with open("inspection_report.json", "w") as f:
    json.dump(report, f, indent=2)
```

## Performance Optimization

### 1. GPU Acceleration

```python
import torch

# Check GPU availability
if torch.cuda.is_available():
    detector = YOLODefectDetector(
        model_path="best.pt",
        # YOLO automatically uses GPU
    )
    print(f"Using GPU: {torch.cuda.get_device_name(0)}")
else:
    print("Using CPU")
```

### 2. Batch Inference

```python
from ultralytics import YOLO

model = YOLO('best.pt')

# Process multiple images at once
images = ["img1.jpg", "img2.jpg", "img3.jpg"]
results = model.predict(images, batch=3)

for i, result in enumerate(results):
    print(f"Image {i}: {len(result.boxes)} detections")
```

### 3. Model Optimization

```python
# Export to ONNX for faster inference
from ultralytics import YOLO

model = YOLO('best.pt')
model.export(format='onnx')

# Use ONNX model
onnx_model = YOLO('best.onnx')
results = onnx_model.predict('image.jpg')
```

## Troubleshooting

### Low Detection Accuracy

1. **Improve training data:**
   - Add more diverse examples
   - Balance class distribution
   - Augment images

2. **Tune hyperparameters:**
   ```python
   detector.train(
       data_yaml='data.yaml',
       epochs=200,  # More epochs
       imgsz=1280,  # Larger images
       batch=8      # Adjust based on GPU memory
   )
   ```

3. **Adjust confidence threshold:**
   ```python
   detector = YOLODefectDetector(confidence_threshold=0.3)
   ```

### False Positives

```python
# Increase confidence threshold
detector = YOLODefectDetector(confidence_threshold=0.7)

# Or filter results post-detection
filtered = [
    d for d in result['detections']
    if d['confidence'] > 0.7
]
```

### Memory Issues

```python
# Resize images before processing
from src.utils.image_utils import resize_image

image = load_image("large_image.jpg")
image = resize_image(image, max_size=1920)
result = detector.detect(image)
```

## Next Steps

- Read [LLM Integration Guide](LLM_INTEGRATION.md)
- Read [API Documentation](API_DOCS.md)
- Explore training notebooks in `notebooks/`
- Download sample datasets for training
