"""
YOLO11 Training Script for Building Defect Detection
"""

import argparse
from pathlib import Path
from ultralytics import YOLO
import yaml
import torch


def main():
    parser = argparse.ArgumentParser(description='Train YOLO11 model for building defect detection')
    
    # Model parameters
    parser.add_argument('--model', type=str, default='yolo11n.pt',
                       choices=['yolo11n.pt', 'yolo11s.pt', 'yolo11m.pt', 'yolo11l.pt', 'yolo11x.pt'],
                       help='YOLO model size (n=nano, s=small, m=medium, l=large, x=xlarge)')
    
    # Dataset parameters
    parser.add_argument('--data', type=str, default='config.yaml',
                       help='Path to data configuration file')
    
    # Training parameters
    parser.add_argument('--epochs', type=int, default=100,
                       help='Number of training epochs')
    parser.add_argument('--batch', type=int, default=16,
                       help='Batch size (adjust based on GPU memory)')
    parser.add_argument('--imgsz', type=int, default=640,
                       help='Input image size (640, 1280, or 1920)')
    
    # Learning rate
    parser.add_argument('--lr0', type=float, default=0.01,
                       help='Initial learning rate')
    parser.add_argument('--lrf', type=float, default=0.01,
                       help='Final learning rate (as fraction of lr0)')
    
    # Augmentation
    parser.add_argument('--hsv_h', type=float, default=0.015,
                       help='Hue augmentation (0.0-1.0)')
    parser.add_argument('--hsv_s', type=float, default=0.7,
                       help='Saturation augmentation (0.0-1.0)')
    parser.add_argument('--hsv_v', type=float, default=0.4,
                       help='Value augmentation (0.0-1.0)')
    parser.add_argument('--degrees', type=float, default=0.0,
                       help='Rotation augmentation (+/- degrees)')
    parser.add_argument('--translate', type=float, default=0.1,
                       help='Translation augmentation (+/- fraction)')
    parser.add_argument('--scale', type=float, default=0.5,
                       help='Scaling augmentation (+/- gain)')
    parser.add_argument('--flipud', type=float, default=0.0,
                       help='Vertical flip probability (0.0-1.0)')
    parser.add_argument('--fliplr', type=float, default=0.5,
                       help='Horizontal flip probability (0.0-1.0)')
    parser.add_argument('--mosaic', type=float, default=1.0,
                       help='Mosaic augmentation probability (0.0-1.0)')
    
    # Hardware
    parser.add_argument('--device', type=str, default='',
                       help='Device to train on (e.g., 0, 0,1, cpu, mps)')
    parser.add_argument('--workers', type=int, default=8,
                       help='Number of dataloader workers')
    
    # Output
    parser.add_argument('--project', type=str, default='runs/train',
                       help='Project directory')
    parser.add_argument('--name', type=str, default='exp',
                       help='Experiment name')
    parser.add_argument('--exist_ok', action='store_true',
                       help='Allow overwriting existing experiment')
    
    # Resume training
    parser.add_argument('--resume', type=str, default='',
                       help='Resume training from checkpoint (path to last.pt)')
    
    # Advanced
    parser.add_argument('--patience', type=int, default=50,
                       help='Early stopping patience (epochs without improvement)')
    parser.add_argument('--save_period', type=int, default=10,
                       help='Save checkpoint every N epochs')
    parser.add_argument('--pretrained', action='store_true',
                       help='Use pretrained weights (recommended)')
    
    args = parser.parse_args()
    
    # Print configuration
    print("\n" + "="*80)
    print("🏗️  YOLO11 Building Defect Training")
    print("="*80)
    print(f"\n📊 Configuration:")
    print(f"  Model: {args.model}")
    print(f"  Dataset: {args.data}")
    print(f"  Epochs: {args.epochs}")
    print(f"  Batch Size: {args.batch}")
    print(f"  Image Size: {args.imgsz}")
    print(f"  Device: {args.device if args.device else 'auto-detect'}")
    print(f"  Workers: {args.workers}")
    
    # Check if dataset config exists
    if not Path(args.data).exists():
        print(f"\n❌ Error: Dataset configuration file not found: {args.data}")
        print("Please create a config.yaml file or specify --data path")
        return
    
    # Load dataset config to verify
    with open(args.data, 'r') as f:
        data_config = yaml.safe_load(f)
        print(f"\n📁 Dataset Info:")
        print(f"  Path: {data_config.get('path', 'Not specified')}")
        print(f"  Classes: {len(data_config.get('names', []))}")
        if 'names' in data_config:
            print(f"  Labels: {', '.join(str(v) for v in data_config['names'].values())}")
    
    # Check GPU availability
    if torch.cuda.is_available():
        print(f"\n🚀 GPU Available: {torch.cuda.get_device_name(0)}")
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    elif torch.backends.mps.is_available():
        print(f"\n🚀 Apple Silicon (MPS) Available")
    else:
        print(f"\n⚠️  No GPU detected, training will use CPU (slower)")
    
    print("\n" + "-"*80)
    print("Starting training...\n")
    
    # Initialize model
    if args.resume:
        print(f"📂 Resuming from checkpoint: {args.resume}")
        model = YOLO(args.resume)
    else:
        print(f"📦 Loading model: {args.model}")
        model = YOLO(args.model)
    
    # Train the model
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        lr0=args.lr0,
        lrf=args.lrf,
        hsv_h=args.hsv_h,
        hsv_s=args.hsv_s,
        hsv_v=args.hsv_v,
        degrees=args.degrees,
        translate=args.translate,
        scale=args.scale,
        flipud=args.flipud,
        fliplr=args.fliplr,
        mosaic=args.mosaic,
        device=args.device,
        workers=args.workers,
        project=args.project,
        name=args.name,
        exist_ok=args.exist_ok,
        pretrained=args.pretrained if not args.resume else False,
        patience=args.patience,
        save_period=args.save_period,
        verbose=True,
        plots=True
    )
    
    print("\n" + "="*80)
    print("✅ Training Complete!")
    print("="*80)
    print(f"\n📊 Results:")
    print(f"  Best model: {Path(args.project) / args.name / 'weights' / 'best.pt'}")
    print(f"  Last checkpoint: {Path(args.project) / args.name / 'weights' / 'last.pt'}")
    print(f"  Training curves: {Path(args.project) / args.name / 'results.png'}")
    print(f"  Confusion matrix: {Path(args.project) / args.name / 'confusion_matrix.png'}")
    
    print(f"\n🎯 Next Steps:")
    print(f"  1. Validate: python validate.py --weights {Path(args.project) / args.name / 'weights' / 'best.pt'}")
    print(f"  2. Test: python predict.py --weights {Path(args.project) / args.name / 'weights' / 'best.pt'} --source test_images/")
    print(f"  3. Export: python export.py --weights {Path(args.project) / args.name / 'weights' / 'best.pt'}")
    print(f"  4. Deploy: cp {Path(args.project) / args.name / 'weights' / 'best.pt'} ../models/yolo/best.pt")
    print()


if __name__ == '__main__':
    main()
