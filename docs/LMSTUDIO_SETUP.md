# LM Studio Setup Guide

## Overview

LM Studio is a desktop application that allows you to run Large Language Models (LLMs) locally on your computer. This guide shows you how to use it with the Building Defect Detection POC instead of OpenAI or Azure.

## Why LM Studio?

### ✅ **Advantages**

- **100% Free** - No API costs
- **Complete Privacy** - Data never leaves your machine
- **Offline** - No internet required after setup
- **Unlimited Usage** - No rate limits
- **OpenAI Compatible** - Drop-in replacement
- **Easy to Use** - Simple GUI interface

### ⚠️ **Considerations**

- **Hardware Requirements** - Needs 16GB+ RAM for good models
- **Storage** - Models are 5-20GB each
- **Speed** - Slower than cloud APIs (but still usable)
- **Quality** - Depends on model size (larger = better)

---

## Installation

### Step 1: Download LM Studio

1. Visit: https://lmstudio.ai/
2. Download for your OS (macOS/Windows/Linux)
3. Install the application
4. Launch LM Studio

### Step 2: Download a Vision Model

LM Studio supports many models. For this POC, you need a **vision model** that can analyze images.

**Recommended Models:**

| Model | Size | RAM Needed | Quality | Speed |
|-------|------|------------|---------|-------|
| **LLaVA 1.6 7B** | 7GB | 16GB | Good | Fast |
| **LLaVA 1.6 13B** | 13GB | 24GB | Better | Medium |
| **LLaVA 1.6 34B** | 34GB | 48GB+ | Best | Slow |
| **Llama 3.2 Vision 11B** | 11GB | 20GB | Good | Medium |
| **Qwen2-VL 7B** | 7GB | 16GB | Good | Fast |

**How to Download:**

1. Open LM Studio
2. Click **"Search"** tab on the left
3. Search for: `llava` or `llama vision`
4. Find a model (e.g., "llava-v1.6-vicuna-13b-GGUF")
5. Click the **Download** button
6. Wait for download to complete (can take 10-30 minutes)

### Step 3: Load the Model

1. Go to **"Chat"** tab
2. Click the model dropdown at the top
3. Select your downloaded model
4. Wait for model to load (1-2 minutes)
5. You'll see "Model Loaded" message

### Step 4: Start Local Server

1. Click **"Local Server"** tab (left sidebar with 🔌 icon)
2. Click **"Start Server"** button
3. Default endpoint: `http://localhost:1234/v1`
4. Keep LM Studio running while using the POC

---

## Configuration

### Update .env File

```bash
# Edit .env file
nano .env
```

Add/update these lines:

```bash
# LM Studio Configuration
LM_STUDIO_BASE_URL=http://192.168.2.132:1234/v1
LM_STUDIO_MODEL=Qwen/Qwen3-8B  # Optional, auto-detected

# Comment out OpenAI if not using
# OPENAI_API_KEY=sk-...
```

### Verify Configuration

```python
from src.llm import LMStudioAnalyzer

# Test connection
analyzer = LMStudioAnalyzer()

if analyzer.check_connection():
    print("✓ LM Studio connected!")
    print(f"Model: {analyzer.model_name}")
else:
    print("✗ Cannot connect. Is LM Studio running?")
```

---

## Usage

### Basic Image Analysis

```python
from src.llm import LMStudioAnalyzer

# Initialize
analyzer = LMStudioAnalyzer()

# Analyze construction image
result = analyzer.analyze_construction_image(
    'path/to/construction_photo.jpg',
    context='Analyze for structural defects'
)

print(result['analysis'])
```

### Defect Detection with LM Studio

```python
from src.llm import DefectAnalyzer

# Initialize with LM Studio (local)
analyzer = DefectAnalyzer(
    yolo_model_path='models/yolo/best.pt',
    use_llm=True,
    llm_provider='lmstudio'  # Use local LLM
)

# Complete analysis
result = analyzer.analyze_complete(
    'building_facade.jpg',
    use_crack_detection=True,
    use_yolo=True
)

# Access results
print(f"Total Defects: {result['summary']['total_defects']}")
print(f"Risk Level: {result['summary']['risk_level']}")

# LM Studio analysis (free and private!)
print(f"\nAnalysis:\n{result['llm_analysis']['analysis']}")
```

### Blueprint Interpretation

```python
from src.llm import LMStudioAnalyzer
from src.ocr import PaddleOCRProcessor

# Extract text with OCR
ocr = PaddleOCRProcessor()
ocr_text = ocr.extract_full_text('floor_plan.jpg')

# Analyze with LM Studio
analyzer = LMStudioAnalyzer()
result = analyzer.interpret_blueprint(
    'floor_plan.jpg',
    ocr_text=ocr_text
)

print(result['analysis'])
```

### Generate Inspection Report

```python
from src.llm import LMStudioAnalyzer

analyzer = LMStudioAnalyzer()

findings = [
    {
        'type': 'crack',
        'description': 'Vertical crack in wall',
        'severity': 'critical'
    },
    {
        'type': 'water_damage',
        'description': 'Water stains on ceiling',
        'severity': 'medium'
    }
]

report = analyzer.generate_inspection_report(
    findings=findings,
    building_info={'address': '123 Main St', 'year': 1995}
)

print(report)
```

---

## Switching Between Providers

### Use LM Studio (Default)

```python
from src.llm import DefectAnalyzer

analyzer = DefectAnalyzer(
    use_llm=True,
    llm_provider='lmstudio'  # Local, free
)
```

### Use OpenAI (Cloud)

```python
from src.llm import DefectAnalyzer

analyzer = DefectAnalyzer(
    use_llm=True,
    llm_provider='openai',   # Cloud, paid
    llm_api_key='sk-...'
)
```

### Comparison

```python
# Compare local vs cloud
from src.llm import LMStudioAnalyzer, OpenAIAnalyzer

image = 'test_image.jpg'

# Local (free, private, slower)
local = LMStudioAnalyzer()
local_result = local.analyze_construction_image(image)

# Cloud (paid, fast, high quality)
cloud = OpenAIAnalyzer(api_key='sk-...')
cloud_result = cloud.analyze_construction_image(image)

print("Local:", local_result['analysis'])
print("\nCloud:", cloud_result['analysis'])
```

---

## Performance Optimization

### 1. Model Selection

**For Faster Speed:**
- Use 7B models (LLaVA 7B, Qwen2-VL 2B)
- Lower quality but much faster

**For Better Quality:**
- Use 13B+ models (LLaVA 13B/34B)
- Higher quality but slower

### 2. GPU Acceleration

LM Studio automatically uses GPU if available:

- **macOS**: Uses Metal (Apple Silicon M1/M2/M3)
- **Windows/Linux**: Uses CUDA (NVIDIA GPUs)

Check in LM Studio:
- Settings → Hardware → GPU Offload

### 3. Reduce Token Count

```python
analyzer = LMStudioAnalyzer()

# Faster (fewer tokens)
result = analyzer.analyze_construction_image(
    'image.jpg',
    max_tokens=500  # Shorter response
)
```

### 4. Batch Processing

```python
from pathlib import Path

images = list(Path('inspections/').glob('*.jpg'))

for img in images:
    # Process one at a time
    result = analyzer.analyze_construction_image(img)
    # Save results
```

---

## Troubleshooting

### ❌ Cannot Connect to LM Studio

**Symptoms:**
```
ConnectionError: Could not connect to LM Studio at http://localhost:1234/v1
```

**Solutions:**
1. Make sure LM Studio is running
2. Check "Local Server" tab shows "Server Running"
3. Verify port 1234 is not in use
4. Try restarting LM Studio

**Test:**
```bash
curl http://localhost:1234/v1/models
```

### ❌ No Model Loaded

**Symptoms:**
```
No model loaded in LM Studio
```

**Solutions:**
1. Go to "Chat" tab in LM Studio
2. Select a model from dropdown
3. Wait for "Model Loaded" message
4. Then start server

### ❌ Request Timeout

**Symptoms:**
```
TimeoutError: Request timed out after 120 seconds
```

**Solutions:**
1. First request is slow (model warmup) - be patient
2. Use smaller model (7B instead of 34B)
3. Reduce `max_tokens` parameter
4. Close other memory-heavy applications

**Increase timeout:**
```python
analyzer = LMStudioAnalyzer(timeout=300)  # 5 minutes
```

### ❌ Out of Memory

**Symptoms:**
- LM Studio crashes
- System freezes
- Model fails to load

**Solutions:**
1. Use smaller model (7B instead of 13B/34B)
2. Close other applications
3. Increase system swap/paging
4. Use GPU offloading if available

**Check requirements:**
```python
# Model RAM requirements:
# 7B model  → 16GB RAM minimum
# 13B model → 24GB RAM minimum
# 34B model → 48GB+ RAM minimum
```

### ❌ Poor Analysis Quality

**Solutions:**
1. Try larger model (13B or 34B)
2. Provide more detailed context
3. Use better quality input images
4. Adjust temperature parameter

**Example with better prompt:**
```python
context = """
Analyze this construction image in detail.

Focus on:
1. Structural integrity
2. Visible defects (cracks, spalling, corrosion)
3. Safety concerns
4. Material condition
5. Recommended actions

Provide specific locations and measurements where possible.
"""

result = analyzer.analyze_construction_image(
    'image.jpg',
    context=context
)
```

---

## Model Recommendations

### For Testing / Development
- **Qwen2-VL 2B** - Very fast, low RAM
- **LLaVA 1.6 7B** - Good balance

### For Production Use
- **LLaVA 1.6 13B** - Best balance of quality/speed
- **Llama 3.2 Vision 11B** - Latest from Meta

### For Best Quality
- **LLaVA 1.6 34B** - Highest quality (if you have RAM)

---

## Cost Comparison

### LM Studio (Local)
- **Setup Cost**: $0
- **Per Image**: $0
- **Monthly**: $0
- **Privacy**: 100% Private
- **Speed**: Medium (depends on hardware)

### OpenAI GPT-4 Vision (Cloud)
- **Setup Cost**: $0
- **Per Image**: ~$0.01-0.03
- **Monthly (1000 images)**: ~$10-30
- **Privacy**: Data sent to OpenAI
- **Speed**: Fast

### Azure OpenAI (Cloud)
- **Setup Cost**: $0
- **Per Image**: ~$0.01-0.03
- **Monthly (1000 images)**: ~$10-30
- **Privacy**: Data sent to Microsoft
- **Speed**: Fast

**Recommendation**: Use LM Studio for:
- Testing and development
- Privacy-sensitive projects
- High-volume processing
- When offline operation needed

---

## Advanced Configuration

### Custom Endpoint

```python
analyzer = LMStudioAnalyzer(
    base_url="http://192.168.1.100:1234/v1",  # Remote machine
    model_name="llava-v1.6-34b"
)
```

### Multiple Instances

```python
# Instance 1: Vision model for images
vision = LMStudioAnalyzer(base_url="http://localhost:1234/v1")

# Instance 2: Text model for reports (different port)
text = LMStudioAnalyzer(base_url="http://localhost:1235/v1")
```

### Temperature Control

```python
# More deterministic (lower temperature)
result = analyzer.analyze_construction_image(
    'image.jpg',
    temperature=0.3  # Less creative, more consistent
)

# More creative (higher temperature)
result = analyzer.analyze_construction_image(
    'image.jpg',
    temperature=0.9  # More varied responses
)
```

---

## Integration Examples

### Complete Pipeline

```python
from src.ocr import PaddleOCRProcessor
from src.defect_detection import YOLODefectDetector, CrackDetector
from src.llm import LMStudioAnalyzer

# Initialize all components
ocr = PaddleOCRProcessor()
yolo = YOLODefectDetector()
crack = CrackDetector()
llm = LMStudioAnalyzer()

# Process image
image_path = 'building_inspection.jpg'

# Step 1: Detect defects
yolo_results = yolo.detect(image_path)
crack_results = crack.detect_cracks(image_path)

# Step 2: Extract text (if blueprint)
ocr_text = ocr.extract_full_text(image_path)

# Step 3: Analyze with LM Studio (FREE!)
analysis = llm.analyze_defects(
    image_path,
    detected_defects=yolo_results['detections']
)

print(analysis['analysis'])
```

### Batch Processing

```python
from pathlib import Path
import json

analyzer = LMStudioAnalyzer()
images = Path('inspections/').glob('*.jpg')

results = []
for img in images:
    print(f"Processing {img.name}...")
    result = analyzer.analyze_construction_image(img)
    results.append({
        'image': str(img),
        'analysis': result['analysis']
    })

# Save results
with open('batch_results.json', 'w') as f:
    json.dump(results, f, indent=2)
```

---

## Next Steps

1. **Download LM Studio**: https://lmstudio.ai/
2. **Download a vision model** (LLaVA recommended)
3. **Test connection**: `python examples_lmstudio.py`
4. **Start analyzing**: Use `LMStudioAnalyzer` in your code

## Resources

- **LM Studio**: https://lmstudio.ai/
- **LLaVA Models**: https://huggingface.co/models?search=llava
- **Model Performance**: https://github.com/haotian-liu/LLaVA

---

**Enjoy free, private, local AI analysis! 🎉**
