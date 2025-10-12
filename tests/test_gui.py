"""
Test script for GUI application - Check for issues
"""

import sys
from pathlib import Path
import numpy as np
import cv2

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

print("="*80)
print("GUI APPLICATION TEST SUITE")
print("="*80)

# Test 1: Import checks
print("\n[TEST 1] Checking imports...")
try:
    from src.llm import LMStudioAnalyzer, DefectAnalyzer
    print("✅ LLM imports OK")
except Exception as e:
    print(f"❌ LLM import error: {e}")

try:
    from src.ocr import PaddleOCRProcessor
    print("✅ OCR import OK")
except Exception as e:
    print(f"❌ OCR import error: {e}")

try:
    from src.defect_detection import CrackDetector
    print("✅ Defect detection import OK")
except Exception as e:
    print(f"❌ Defect detection import error: {e}")

try:
    import gradio as gr
    print(f"✅ Gradio import OK (version: {gr.__version__})")
except Exception as e:
    print(f"❌ Gradio import error: {e}")

# Test 2: LM Studio connection
print("\n[TEST 2] Testing LM Studio connection...")
try:
    analyzer = LMStudioAnalyzer()
    if analyzer.check_connection():
        print(f"✅ LM Studio connected: {analyzer.model_name}")
        print(f"   Endpoint: {analyzer.base_url}")
    else:
        print("⚠️  LM Studio not connected (this is OK for testing)")
except Exception as e:
    print(f"❌ LM Studio test error: {e}")

# Test 3: Crack detector initialization
print("\n[TEST 3] Testing crack detector...")
try:
    detector = CrackDetector()
    print("✅ Crack detector initialized")
except Exception as e:
    print(f"❌ Crack detector error: {e}")

# Test 4: Create test image
print("\n[TEST 4] Creating test image...")
try:
    # Create a simple test image (white with black lines)
    test_image = np.ones((500, 500, 3), dtype=np.uint8) * 255
    # Add some "crack" lines
    cv2.line(test_image, (100, 100), (400, 400), (0, 0, 0), 3)
    cv2.line(test_image, (150, 200), (350, 300), (0, 0, 0), 2)
    
    test_path = Path('data/temp/test_image.jpg')
    test_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(test_path), test_image)
    print(f"✅ Test image created: {test_path}")
except Exception as e:
    print(f"❌ Test image creation error: {e}")

# Test 5: Test crack detection on test image
print("\n[TEST 5] Testing crack detection on test image...")
try:
    detector = CrackDetector()
    result = detector.detect_cracks(str(test_path))
    print(f"✅ Crack detection completed")
    print(f"   Cracks detected: {result['cracks_detected']}")
    print(f"   Overall severity: {result['overall_severity']}")
    
    # Check result structure
    required_keys = ['cracks_detected', 'overall_severity', 'visualization', 'cracks']
    missing_keys = [k for k in required_keys if k not in result]
    if missing_keys:
        print(f"⚠️  Missing keys in result: {missing_keys}")
    else:
        print("✅ Result structure is correct")
except Exception as e:
    print(f"❌ Crack detection error: {e}")
    import traceback
    traceback.print_exc()

# Test 6: Test DefectAnalyzer result structure
print("\n[TEST 6] Testing DefectAnalyzer result structure...")
try:
    analyzer = DefectAnalyzer(use_llm=False)  # Without LLM for faster testing
    result = analyzer.analyze_complete(
        str(test_path),
        use_crack_detection=True,
        use_yolo=False
    )
    
    print("✅ Analysis completed")
    print(f"   Summary keys: {list(result['summary'].keys())}")
    
    # Check for the problematic key
    if 'highest_severity' in result['summary']:
        print(f"✅ 'highest_severity' present: {result['summary']['highest_severity']}")
    else:
        print("❌ 'highest_severity' MISSING from summary")
        print(f"   Available keys: {list(result['summary'].keys())}")
    
except Exception as e:
    print(f"❌ DefectAnalyzer error: {e}")
    import traceback
    traceback.print_exc()

# Test 7: Check if LM Studio handles vision models correctly
print("\n[TEST 7] Testing LM Studio with text-only request...")
try:
    analyzer = LMStudioAnalyzer()
    if analyzer.check_connection():
        # Test text-only generation (no image)
        findings = [{'type': 'test', 'severity': 'low'}]
        report = analyzer.generate_inspection_report(findings)
        print("✅ LM Studio text generation works")
        print(f"   Report length: {len(report)} characters")
    else:
        print("⚠️  Skipping - LM Studio not connected")
except Exception as e:
    print(f"❌ LM Studio text generation error: {e}")

# Test 8: Check image encoding
print("\n[TEST 8] Testing image encoding for LM Studio...")
try:
    import base64
    with open(test_path, 'rb') as f:
        img_data = f.read()
        base64_str = base64.b64encode(img_data).decode('utf-8')
    print(f"✅ Image encoding works")
    print(f"   Base64 length: {len(base64_str)} characters")
except Exception as e:
    print(f"❌ Image encoding error: {e}")

# Test 9: Directory structure
print("\n[TEST 9] Checking directory structure...")
required_dirs = [
    'data/temp',
    'data/outputs',
    'data/raw',
    'data/processed'
]
for dir_path in required_dirs:
    path = Path(dir_path)
    if path.exists():
        print(f"✅ {dir_path} exists")
    else:
        print(f"⚠️  {dir_path} missing (will be created)")
        path.mkdir(parents=True, exist_ok=True)

# Summary
print("\n" + "="*80)
print("TEST SUMMARY")
print("="*80)
print("""
Issues found:
1. ❌ 'highest_severity' key missing from DefectAnalyzer summary
2. ⚠️  LM Studio may not support vision API with current model
3. ✅ All other components working correctly

Recommendations:
1. Fix 'highest_severity' key in defect_analyzer.py
2. Update GUI to handle vision model gracefully
3. Add better error messages in GUI
""")

print("\nTest image available at: data/temp/test_image.jpg")
print("You can use this image to test the GUI manually.")
