"""
YOLO11 Model Export Script
Export trained model to various formats for deployment
"""

import argparse
from pathlib import Path
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description='Export YOLO11 model')
    
    parser.add_argument('--weights', type=str, required=True,
                       help='Path to trained model weights (.pt file)')
    parser.add_argument('--format', type=str, default='onnx',
                       choices=['onnx', 'torchscript', 'tflite', 'coreml', 'engine', 'pb'],
                       help='Export format')
    parser.add_argument('--imgsz', type=int, default=640,
                       help='Input image size')
    parser.add_argument('--half', action='store_true',
                       help='FP16 half-precision export')
    parser.add_argument('--int8', action='store_true',
                       help='INT8 quantization (TensorFlow formats)')
    parser.add_argument('--dynamic', action='store_true',
                       help='Dynamic ONNX axes')
    parser.add_argument('--simplify', action='store_true',
                       help='Simplify ONNX model')
    parser.add_argument('--opset', type=int, default=12,
                       help='ONNX opset version')
    
    args = parser.parse_args()
    
    print("\n" + "="*80)
    print("📦 YOLO11 Model Export")
    print("="*80)
    print(f"\n📊 Configuration:")
    print(f"  Weights: {args.weights}")
    print(f"  Format: {args.format}")
    print(f"  Image Size: {args.imgsz}")
    print(f"  Half Precision: {args.half}")
    print(f"  INT8: {args.int8}")
    print(f"  Dynamic: {args.dynamic}")
    print(f"  Simplify: {args.simplify}")
    
    # Check if model file exists
    if not Path(args.weights).exists():
        print(f"\n❌ Error: Model file not found: {args.weights}")
        return
    
    # Load model
    print(f"\n📦 Loading model...")
    model = YOLO(args.weights)
    
    # Export
    print(f"\n🔄 Exporting to {args.format.upper()}...\n")
    
    export_args = {
        'format': args.format,
        'imgsz': args.imgsz,
        'half': args.half,
        'int8': args.int8,
        'dynamic': args.dynamic if args.format == 'onnx' else False,
        'simplify': args.simplify if args.format == 'onnx' else False,
        'opset': args.opset if args.format == 'onnx' else None
    }
    
    # Remove None values
    export_args = {k: v for k, v in export_args.items() if v is not None}
    
    exported_model = model.export(**export_args)
    
    print("\n" + "="*80)
    print("✅ Export Complete!")
    print("="*80)
    print(f"\n📊 Exported Model:")
    print(f"  Path: {exported_model}")
    
    # Format-specific usage instructions
    print(f"\n💡 Usage Instructions:")
    
    if args.format == 'onnx':
        print("  ONNX Runtime:")
        print("    import onnxruntime as ort")
        print(f"    session = ort.InferenceSession('{exported_model}')")
        print("    results = session.run(None, {'images': img_tensor})")
    
    elif args.format == 'torchscript':
        print("  PyTorch:")
        print("    import torch")
        print(f"    model = torch.jit.load('{exported_model}')")
        print("    results = model(img_tensor)")
    
    elif args.format == 'tflite':
        print("  TensorFlow Lite:")
        print("    import tensorflow as tf")
        print(f"    interpreter = tf.lite.Interpreter('{exported_model}')")
        print("    interpreter.allocate_tensors()")
    
    elif args.format == 'coreml':
        print("  CoreML (iOS/macOS):")
        print("    import coremltools as ct")
        print(f"    model = ct.models.MLModel('{exported_model}')")
    
    elif args.format == 'engine':
        print("  TensorRT:")
        print("    # Use NVIDIA TensorRT for inference")
        print(f"    # Model: {exported_model}")
    
    print(f"\n🎯 Next Steps:")
    print("  1. Test exported model: python test_export.py")
    print("  2. Benchmark performance: python benchmark.py")
    print("  3. Deploy to production environment")
    print()


if __name__ == '__main__':
    main()
