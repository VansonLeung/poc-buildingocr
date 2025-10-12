# 🚀 Quick Start Guide - YOLO11 Building Defect Training

## Step-by-Step Tutorial

### ⚡ 5-Minute Setup

```bash
# 1. Navigate to training directory
cd yolo-building-training

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify installation
python -c "from ultralytics import YOLO; print('✅ Ready to train!')"
```

### 📊 Option A: Use Pre-labeled Dataset (Easiest)

#### Download CODEBRIM Dataset (Concrete Defects)

```bash
# Download from Zenodo
wget https://zenodo.org/record/2620293/files/CODEBRIM.zip

# Extract
unzip CODEBRIM.zip -d dataset/

# Organize into YOLO format
python organize_codebrim.py
```

#### Update config.yaml

```yaml
names:
  0: crack
  1: spalling
  2: exposed_bars
  3: efflorescence
  4: corrosion
  5: background
```

### 📊 Option B: Label Your Own Images (Custom)

#### Using Roboflow (Recommended - Free Tier Available)

**1. Sign up at [roboflow.com](https://roboflow.com)**

**2. Create a Project**
- Click "Create New Project"
- Select "Object Detection"
- Name: "Building Defects"

**3. Upload Images**
- Click "Upload" → Select 100+ images
- Recommended: 500-1000 images for production

**4. Label Images**
- Draw bounding boxes around defects
- Label each box:
  - `crack` - Any visible cracks
  - `spalling` - Concrete deterioration
  - `corrosion` - Rust on metal
  - `water_damage` - Stains, moisture
  - `deformation` - Structural issues

**5. Generate Dataset**
- Click "Generate" → "Add Step"
- Augmentations (recommended):
  - Flip: Horizontal
  - Rotate: ±15°
  - Brightness: ±25%
  - Noise: Up to 5%
- Split: 70% train, 20% val, 10% test
- Format: **YOLOv11**

**6. Export**
- Click "Export" → "Get Code"
- Copy API key
- Download or use API:

```bash
python import_roboflow.py \
  --api-key YOUR_API_KEY \
  --workspace YOUR_WORKSPACE \
  --project building-defects \
  --version 1
```

### 🏋️ Train Your Model

#### Basic Training (100 epochs, ~30-60 min on GPU)

```bash
python train.py --epochs 100 --batch 16 --imgsz 640
```

#### Advanced Training (Best Results)

```bash
# Larger model, more epochs
python train.py \
  --model yolo11m.pt \
  --epochs 200 \
  --batch 16 \
  --imgsz 1280 \
  --patience 50
```

#### CPU Training (Slower)

```bash
python train.py --device cpu --batch 8 --epochs 50
```

#### Apple Silicon (M1/M2/M3)

```bash
# Uses MPS acceleration
python train.py --device mps --batch 16
```

### 📈 Monitor Training

Training will create `runs/train/exp/` with:
- `weights/best.pt` - Best model checkpoint
- `weights/last.pt` - Latest checkpoint
- `results.png` - Training curves
- `confusion_matrix.png` - Class confusion
- `val_batch*.jpg` - Validation predictions

**Watch in real-time:**
```bash
# Terminal output shows:
# - Epoch progress
# - Loss metrics
# - Precision/Recall
# - mAP scores

# Or use TensorBoard:
tensorboard --logdir runs/train
```

### 🧪 Test Your Model

#### Validate Performance

```bash
python validate.py --weights runs/train/exp/weights/best.pt
```

**Look for:**
- mAP50 > 0.75 (excellent)
- Precision > 0.85 (few false positives)
- Recall > 0.80 (finds most defects)

#### Test on Images

```bash
# Single image
python predict.py \
  --weights runs/train/exp/weights/best.pt \
  --source test_image.jpg \
  --save

# Folder of images
python predict.py \
  --weights runs/train/exp/weights/best.pt \
  --source test_images/ \
  --save

# Results saved to runs/predict/exp/
```

### 🚀 Deploy to Main App

```bash
# Copy trained model
cp runs/train/exp/weights/best.pt ../models/yolo/best.pt

# Test in GUI
cd ..
python app_gui.py
# Upload image in Tab 1, YOLO will now use your custom model!
```

### 💡 Tips for Better Results

**Data Collection:**
- ✅ 500+ images per defect type
- ✅ Various lighting (sun, shade, indoor)
- ✅ Multiple angles and distances
- ✅ Include difficult cases
- ❌ Avoid blurry or low-res images

**Labeling:**
- ✅ Tight bounding boxes
- ✅ Consistent class names
- ✅ Label ALL instances in image
- ❌ Don't skip small objects

**Training:**
- ✅ Start with yolo11n (fast, good baseline)
- ✅ Use pretrained weights (faster convergence)
- ✅ Train 100-300 epochs
- ✅ Monitor validation loss (should decrease)
- ❌ Don't overfit (val loss increases)

### 🐛 Troubleshooting

**"CUDA out of memory"**
```bash
# Reduce batch size
python train.py --batch 8  # or 4, 2

# Or reduce image size
python train.py --imgsz 416
```

**"No objects detected"**
- Check label format (class_id x_center y_center width height)
- Verify paths in config.yaml
- Ensure labels match image names
- Try lowering confidence: `--conf 0.1`

**"Model not improving"**
- Collect more diverse data
- Increase epochs (try 200-300)
- Try larger model (yolo11m or yolo11l)
- Check data augmentation settings

**"Low mAP"**
- Need more training data (500+ per class)
- Fix annotation errors
- Balance dataset (equal class representation)
- Increase training epochs

### 📚 Example Datasets

**Public Datasets to Try:**

1. **CODEBRIM** - Concrete defects (6K images)
   ```bash
   wget https://zenodo.org/record/2620293/files/CODEBRIM.zip
   ```

2. **Crack500** - Pavement cracks (500 images)
   ```bash
   git clone https://github.com/fyangneil/pavement-crack-detection
   ```

3. **Roboflow Universe** - Search "building defects"
   ```
   https://universe.roboflow.com/search?q=building+defects
   ```

### 🎓 Next Steps

After successfully training:

1. **Experiment with parameters**
   - Try different model sizes (n, s, m, l, x)
   - Adjust augmentation
   - Fine-tune learning rate

2. **Improve dataset**
   - Add more images for underperforming classes
   - Fix mislabeled boxes
   - Include edge cases

3. **Production deployment**
   - Export to ONNX for faster inference
   - Benchmark performance
   - Deploy to edge devices

4. **Monitor in production**
   - Track detection accuracy
   - Collect failure cases
   - Retrain periodically

### ⚡ Common Commands Cheat Sheet

```bash
# Training
python train.py                          # Basic training
python train.py --model yolo11m.pt       # Larger model
python train.py --resume runs/train/exp/weights/last.pt  # Resume

# Validation
python validate.py --weights runs/train/exp/weights/best.pt

# Prediction
python predict.py --weights runs/train/exp/weights/best.pt --source image.jpg

# Export
python export.py --weights runs/train/exp/weights/best.pt --format onnx

# Deploy
cp runs/train/exp/weights/best.pt ../models/yolo/best.pt
```

### 🆘 Need Help?

1. Check `README.md` for full documentation
2. Review Ultralytics docs: https://docs.ultralytics.com
3. Common issues in `troubleshooting.md`
4. Community: https://github.com/ultralytics/ultralytics/discussions

---

**Happy Training! 🎉**

Start small, iterate often, and watch your model improve!
