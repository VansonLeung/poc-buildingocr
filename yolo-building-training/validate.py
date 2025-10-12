"""
YOLO11 Model Validation Script
Evaluate trained model performance on validation/test set
"""

import argparse
from pathlib import Path
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description='Validate YOLO11 model')
    
    parser.add_argument('--weights', type=str, required=True,
                       help='Path to trained model weights (.pt file)')
    parser.add_argument('--data', type=str, default='config.yaml',
                       help='Path to data configuration file')
    parser.add_argument('--batch', type=int, default=16,
                       help='Batch size')
    parser.add_argument('--imgsz', type=int, default=640,
                       help='Input image size')
    parser.add_argument('--device', type=str, default='',
                       help='Device (e.g., 0, 0,1, cpu, mps)')
    parser.add_argument('--split', type=str, default='val',
                       choices=['val', 'test'],
                       help='Dataset split to validate on')
    parser.add_argument('--save-json', action='store_true',
                       help='Save results to JSON file')
    parser.add_argument('--save-hybrid', action='store_true',
                       help='Save hybrid labels')
    parser.add_argument('--conf', type=float, default=0.001,
                       help='Confidence threshold')
    parser.add_argument('--iou', type=float, default=0.6,
                       help='IoU threshold for NMS')
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("🧪 YOLO11 Model Validation")
    print("="*80)
    print(f"\n📊 Configuration:")
    print(f"  Weights: {args.weights}")
    print(f"  Dataset: {args.data}")
    print(f"  Split: {args.split}")
    print(f"  Batch Size: {args.batch}")
    print(f"  Image Size: {args.imgsz}")
    print(f"  Confidence: {args.conf}")
    print(f"  IoU Threshold: {args.iou}")
    
    # Check if model file exists
    if not Path(args.weights).exists():
        print(f"\n❌ Error: Model file not found: {args.weights}")
        return
    
    # Load model
    print(f"\n📦 Loading model...")
    model = YOLO(args.weights)
    
    # Validate
    print(f"\n🔍 Running validation...\n")
    results = model.val(
        data=args.data,
        split=args.split,
        batch=args.batch,
        imgsz=args.imgsz,
        device=args.device,
        save_json=args.save_json,
        save_hybrid=args.save_hybrid,
        conf=args.conf,
        iou=args.iou,
        plots=True
    )
    
    print("\n" + "="*80)
    print("✅ Validation Complete!")
    print("="*80)
    print(f"\n📊 Metrics:")
    print(f"  Precision: {results.box.mp:.3f}")
    print(f"  Recall: {results.box.mr:.3f}")
    print(f"  mAP50: {results.box.map50:.3f}")
    print(f"  mAP50-95: {results.box.map:.3f}")
    
    print(f"\n📈 Per-Class Performance:")
    if hasattr(results.box, 'class_result'):
        for i, class_name in enumerate(results.names.values()):
            print(f"  {class_name}:")
            print(f"    Precision: {results.box.class_result(i)[0]:.3f}")
            print(f"    Recall: {results.box.class_result(i)[1]:.3f}")
            print(f"    mAP50: {results.box.class_result(i)[2]:.3f}")
    
    print(f"\n💡 Interpretation:")
    if results.box.map >= 0.75:
        print("  ✅ Excellent performance! Model is ready for deployment.")
    elif results.box.map >= 0.60:
        print("  ✓ Good performance. Consider fine-tuning for critical applications.")
    elif results.box.map >= 0.40:
        print("  ⚠️  Moderate performance. More training data or epochs recommended.")
    else:
        print("  ❌ Poor performance. Review dataset and training configuration.")
    
    print()


if __name__ == '__main__':
    main()
