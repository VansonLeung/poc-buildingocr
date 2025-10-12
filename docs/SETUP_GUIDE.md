# Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) CUDA-capable GPU for faster processing

## Installation Steps

### 1. Clone or Create Project Directory

```bash
cd /Users/user/Desktop/poc_buildingocr
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

### 4. Install PaddlePaddle (for OCR)

**For CPU:**
```bash
pip install paddlepaddle==2.5.2
```

**For GPU (if you have CUDA):**
```bash
# CUDA 11.7
pip install paddlepaddle-gpu==2.5.2 -f https://www.paddlepaddle.org.cn/whl/linux/gpu/develop.html
```

### 5. Download Pre-trained Models

#### Download YOLOv8 Model
```python
from ultralytics import YOLO

# Download base model (will be used for training)
model = YOLO("yolov8n.pt")
```

#### Download SAM Model (Optional)
```bash
# Download SAM checkpoint
mkdir -p models/sam
cd models/sam
wget https://dl.fbaipublicfiles.com/segment_anything/sam_vit_h_4b8939.pth
```

### 6. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env file and add your API keys
nano .env
```

Add your API keys:
```
OPENAI_API_KEY=sk-...your-key-here...
ANTHROPIC_API_KEY=sk-ant-...your-key-here...
```

### 7. Create Required Directories

```bash
mkdir -p data/{raw,processed,uploads,outputs,training}
mkdir -p models/{yolo,sam}
mkdir -p logs
```

### 8. Verify Installation

Create a test script `test_installation.py`:

```python
import sys
print("Python version:", sys.version)

# Test imports
try:
    import cv2
    print("✓ OpenCV installed")
except ImportError:
    print("✗ OpenCV not installed")

try:
    from paddleocr import PaddleOCR
    print("✓ PaddleOCR installed")
except ImportError:
    print("✗ PaddleOCR not installed")

try:
    from ultralytics import YOLO
    print("✓ Ultralytics YOLO installed")
except ImportError:
    print("✗ Ultralytics YOLO not installed")

try:
    import ezdxf
    print("✓ ezdxf installed")
except ImportError:
    print("✗ ezdxf not installed")

try:
    from openai import OpenAI
    print("✓ OpenAI installed")
except ImportError:
    print("✗ OpenAI not installed")

print("\nAll core dependencies are installed!")
```

Run it:
```bash
python test_installation.py
```

## Troubleshooting

### Issue: PaddleOCR Installation Fails

**Solution:**
```bash
# Install dependencies first
pip install shapely pyclipper

# Then install PaddleOCR
pip install paddleocr
```

### Issue: OpenCV Import Error

**Solution:**
```bash
# Uninstall conflicting packages
pip uninstall opencv-python opencv-contrib-python -y

# Reinstall
pip install opencv-python opencv-contrib-python
```

### Issue: PyTorch Installation

**Solution:** Visit [PyTorch official site](https://pytorch.org/get-started/locally/) and use their installation command for your system.

For macOS (M1/M2):
```bash
pip install torch torchvision
```

### Issue: CUDA Not Available

If you have a GPU but CUDA is not detected:
```bash
# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Install CUDA-compatible PyTorch
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## Next Steps

After successful installation:

1. Read the [OCR Implementation Guide](OCR_IMPLEMENTATION.md)
2. Read the [DWG Processing Guide](DWG_IMPLEMENTATION.md)
3. Read the [Defect Detection Guide](DEFECT_DETECTION.md)
4. Try the example notebooks in `notebooks/`

## System Requirements

### Minimum:
- CPU: 4 cores
- RAM: 8 GB
- Storage: 10 GB free space

### Recommended:
- CPU: 8+ cores
- RAM: 16+ GB
- GPU: NVIDIA GPU with 6+ GB VRAM
- Storage: 50 GB free space (for datasets and models)
