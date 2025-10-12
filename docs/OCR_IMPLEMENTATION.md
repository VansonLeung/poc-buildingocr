# OCR Implementation Guide

## Overview

This guide explains how to implement OCR processing for construction documents, blueprints, and inspection reports using PaddleOCR.

## Architecture

```
Input Image → Preprocessing → PaddleOCR → Post-processing → Structured Output
```

## Implementation

### 1. Basic OCR Usage

```python
from src.ocr import PaddleOCRProcessor

# Initialize processor
ocr = PaddleOCRProcessor(lang="en", use_gpu=False)

# Extract text from image
results = ocr.extract_text("path/to/image.jpg")

for item in results:
    print(f"Text: {item['text']}")
    print(f"Confidence: {item['confidence']}")
    print(f"BBox: {item['bbox']}")
```

### 2. Blueprint Text Extraction

```python
from src.ocr import PaddleOCRProcessor

ocr = PaddleOCRProcessor(lang="en")

# Specialized blueprint extraction
blueprint_data = ocr.extract_from_blueprint("path/to/blueprint.jpg")

print(f"Dimensions found: {len(blueprint_data['dimensions'])}")
print(f"Annotations: {len(blueprint_data['annotations'])}")
print(f"Labels: {len(blueprint_data['labels'])}")

# Print dimensions
for dim in blueprint_data['dimensions']:
    print(f"  {dim['text']} at {dim['position']}")
```

### 3. Using OCR Pipeline

The OCR pipeline provides high-level abstraction with fallback mechanisms:

```python
from src.ocr import OCRPipeline

# Initialize pipeline
pipeline = OCRPipeline(primary_lang="en", use_gpu=False)

# Process general document
result = pipeline.process(
    "path/to/document.jpg",
    document_type="general"
)
print(result['text'])

# Process blueprint
blueprint_result = pipeline.process(
    "path/to/blueprint.jpg",
    document_type="blueprint"
)

# Process form
form_result = pipeline.process(
    "path/to/form.jpg",
    document_type="form"
)

# Access extracted fields
for field in form_result['fields']:
    print(f"{field['key']}: {field['value']}")
```

### 4. Batch Processing

```python
from pathlib import Path
from src.ocr import PaddleOCRProcessor

ocr = PaddleOCRProcessor()

# Get all images
image_dir = Path("data/raw/documents")
images = list(image_dir.glob("*.jpg"))

# Batch process
results = ocr.batch_extract(images, preprocess=True)

# Save results
import json
with open("ocr_results.json", "w") as f:
    json.dump(results, f, indent=2)
```

### 5. Advanced Preprocessing

For poor quality images or blueprints:

```python
import cv2
from src.utils.image_utils import (
    load_image,
    preprocess_for_ocr,
    enhance_contrast
)
from src.ocr import PaddleOCRProcessor

# Load image
image = load_image("path/to/poor_quality.jpg")

# Enhance
enhanced = enhance_contrast(image)

# Preprocess
preprocessed = preprocess_for_ocr(enhanced)

# Save preprocessed image
cv2.imwrite("preprocessed.jpg", preprocessed)

# Run OCR
ocr = PaddleOCRProcessor()
results = ocr.extract_text(preprocessed)
```

## Best Practices

### 1. Image Quality

- **Resolution**: Minimum 300 DPI for text recognition
- **Contrast**: Ensure good contrast between text and background
- **Noise**: Apply denoising for scanned documents

### 2. Language Support

PaddleOCR supports 80+ languages. For construction documents:

```python
# English
ocr_en = PaddleOCRProcessor(lang="en")

# Chinese (for international projects)
ocr_ch = PaddleOCRProcessor(lang="ch")

# Multi-language
ocr_multi = PaddleOCRProcessor(lang="en")  # Can detect multiple languages
```

### 3. Performance Optimization

```python
# Use GPU for faster processing
ocr = PaddleOCRProcessor(
    lang="en",
    use_gpu=True,  # Requires CUDA
    det_db_thresh=0.3,  # Lower = more sensitive
    det_db_box_thresh=0.5
)

# Batch processing for multiple images
results = ocr.batch_extract(image_paths)
```

### 4. Handling Rotated Text

```python
# Enable angle classification
ocr = PaddleOCRProcessor(
    lang="en",
    use_angle_cls=True  # Detects and corrects rotation
)
```

## Use Cases

### Use Case 1: Extracting Text from Construction Photos

```python
from src.ocr import OCRPipeline

pipeline = OCRPipeline()

# Process construction site photo with visible text
result = pipeline.process(
    "construction_site.jpg",
    document_type="general"
)

# Extract all text
full_text = result['text']

# Get detailed information
for item in result['detailed']:
    if item['confidence'] > 0.7:
        print(f"Found: {item['text']}")
```

### Use Case 2: Blueprint Dimension Extraction

```python
from src.ocr import PaddleOCRProcessor
import re

ocr = PaddleOCRProcessor()
blueprint_data = ocr.extract_from_blueprint("floor_plan.jpg")

# Extract numeric dimensions
dimensions = []
for dim in blueprint_data['dimensions']:
    text = dim['text']
    # Extract numbers with units
    matches = re.findall(r'(\d+(?:\.\d+)?)\s*(mm|cm|m|ft|in)', text)
    if matches:
        dimensions.append({
            'value': float(matches[0][0]),
            'unit': matches[0][1],
            'location': dim['position']
        })

print(f"Extracted {len(dimensions)} dimensions")
```

### Use Case 3: Inspection Report Processing

```python
from src.ocr import OCRPipeline

pipeline = OCRPipeline()

# Process inspection form
result = pipeline.process(
    "inspection_form.jpg",
    document_type="form"
)

# Extract form fields
inspection_data = {}
for field in result['fields']:
    inspection_data[field['key']] = field['value']

print("Inspection Data:")
for key, value in inspection_data.items():
    print(f"  {key}: {value}")
```

## API Reference

### PaddleOCRProcessor

**Methods:**

- `extract_text(image, preprocess=False)`: Extract text with bounding boxes
- `extract_full_text(image, preprocess=False, min_confidence=0.5)`: Get concatenated text
- `extract_structured_text(image, preprocess=False)`: Get layout-aware text
- `extract_from_blueprint(image)`: Specialized blueprint extraction
- `batch_extract(image_paths, preprocess=False)`: Process multiple images

### OCRPipeline

**Methods:**

- `process(image, document_type='general', min_confidence=0.5)`: Main processing method
- `process_batch(image_paths, document_type='general')`: Batch processing

**Document Types:**
- `general`: Standard documents
- `blueprint`: Construction drawings
- `form`: Forms with fields
- `report`: Inspection reports

## Troubleshooting

### Low Accuracy

1. **Preprocess the image:**
   ```python
   result = ocr.extract_text(image, preprocess=True)
   ```

2. **Adjust thresholds:**
   ```python
   ocr = PaddleOCRProcessor(
       det_db_thresh=0.2,  # Lower = more sensitive
       det_db_box_thresh=0.6  # Higher = more strict
   )
   ```

3. **Enhance image manually:**
   ```python
   from src.utils.image_utils import enhance_contrast
   enhanced = enhance_contrast(image)
   result = ocr.extract_text(enhanced)
   ```

### Memory Issues

```python
# Process smaller batches
batch_size = 10
for i in range(0, len(images), batch_size):
    batch = images[i:i+batch_size]
    results = ocr.batch_extract(batch)
```

### Language Detection Issues

```python
# Try different language models
ocr_en = PaddleOCRProcessor(lang="en")
ocr_ch = PaddleOCRProcessor(lang="ch")

# Compare results
results_en = ocr_en.extract_text(image)
results_ch = ocr_ch.extract_text(image)
```

## Next Steps

- Read [DWG Processing Guide](DWG_IMPLEMENTATION.md)
- Read [LLM Integration Guide](LLM_INTEGRATION.md)
- Experiment with sample blueprints in `data/samples/`
