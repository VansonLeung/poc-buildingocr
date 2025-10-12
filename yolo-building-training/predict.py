"""
YOLO11 Prediction/Inference Script
Test trained model on images, videos, or webcam
"""

import argparse
from pathlib import Path
from ultralytics import YOLO
import cv2


def main():
    parser = argparse.ArgumentParser(description='Run YOLO11 predictions')
    
    parser.add_argument('--weights', type=str, required=True,
                       help='Path to trained model weights (.pt file)')
    parser.add_argument('--source', type=str, required=True,
                       help='Source: image file, folder, video, or webcam (0)')
    parser.add_argument('--conf', type=float, default=0.25,
                       help='Confidence threshold (0.0-1.0)')
    parser.add_argument('--iou', type=float, default=0.45,
                       help='IoU threshold for NMS')
    parser.add_argument('--imgsz', type=int, default=640,
                       help='Input image size')
    parser.add_argument('--device', type=str, default='',
                       help='Device (e.g., 0, 0,1, cpu, mps)')
    parser.add_argument('--save', action='store_true',
                       help='Save results with bounding boxes')
    parser.add_argument('--save-txt', action='store_true',
                       help='Save results as text files')
    parser.add_argument('--save-conf', action='store_true',
                       help='Save confidence scores in text files')
    parser.add_argument('--show', action='store_true',
                       help='Show results in real-time')
    parser.add_argument('--project', type=str, default='runs/predict',
                       help='Project directory')
    parser.add_argument('--name', type=str, default='exp',
                       help='Experiment name')
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("🎯 YOLO11 Prediction")
    print("="*80)
    print(f"\n📊 Configuration:")
    print(f"  Weights: {args.weights}")
    print(f"  Source: {args.source}")
    print(f"  Confidence: {args.conf}")
    print(f"  IoU: {args.iou}")
    print(f"  Image Size: {args.imgsz}")
    print(f"  Save Results: {args.save}")
    
    # Check if model file exists
    if not Path(args.weights).exists():
        print(f"\n❌ Error: Model file not found: {args.weights}")
        return
    
    # Check if source exists (unless it's a webcam)
    if args.source != '0' and not Path(args.source).exists():
        print(f"\n❌ Error: Source not found: {args.source}")
        return
    
    # Load model
    print(f"\n📦 Loading model...")
    model = YOLO(args.weights)
    
    # Run prediction
    print(f"\n🔍 Running predictions...\n")
    results = model.predict(
        source=args.source,
        conf=args.conf,
        iou=args.iou,
        imgsz=args.imgsz,
        device=args.device,
        save=args.save,
        save_txt=args.save_txt,
        save_conf=args.save_conf,
        show=args.show,
        project=args.project,
        name=args.name,
        stream=False
    )
    
    # Process results
    total_detections = 0
    class_counts = {}
    
    for result in results:
        if result.boxes is not None:
            boxes = result.boxes
            total_detections += len(boxes)
            
            # Count by class
            for cls in boxes.cls:
                class_id = int(cls.item())
                class_name = model.names[class_id]
                class_counts[class_name] = class_counts.get(class_name, 0) + 1
    
    print("\n" + "="*80)
    print("✅ Prediction Complete!")
    print("="*80)
    print(f"\n📊 Results:")
    print(f"  Total detections: {total_detections}")
    
    if class_counts:
        print(f"\n📈 Detections by Class:")
        for class_name, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"  {class_name}: {count}")
    else:
        print(f"\n  No defects detected!")
    
    if args.save:
        output_path = Path(args.project) / args.name
        print(f"\n💾 Results saved to: {output_path}")
        print(f"  Images: {output_path}")
        if args.save_txt:
            print(f"  Labels: {output_path}/labels")
    
    print()


if __name__ == '__main__':
    main()
