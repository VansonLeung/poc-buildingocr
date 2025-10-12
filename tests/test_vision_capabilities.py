#!/usr/bin/env python3
"""
Test Vision Capabilities of Qwen2-VL 72B Model

This script tests:
1. Basic image analysis
2. Construction defect detection
3. Image + context understanding
4. Multiple image processing
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.llm.lmstudio_analyzer import LMStudioAnalyzer
import cv2
import numpy as np


def create_test_image(image_type='crack'):
    """Create a simple test image for vision testing"""
    # Create a blank white image
    img = np.ones((400, 600, 3), dtype=np.uint8) * 255
    
    if image_type == 'crack':
        # Draw a black crack-like line
        cv2.line(img, (100, 50), (150, 350), (0, 0, 0), 3)
        cv2.line(img, (150, 350), (200, 380), (0, 0, 0), 3)
        # Add some text
        cv2.putText(img, 'Wall Crack Simulation', (200, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    elif image_type == 'spalling':
        # Draw circular damage pattern
        cv2.circle(img, (300, 200), 80, (150, 150, 150), -1)
        cv2.circle(img, (300, 200), 60, (100, 100, 100), -1)
        cv2.putText(img, 'Concrete Spalling', (150, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
    
    elif image_type == 'water_damage':
        # Draw irregular stain pattern
        cv2.ellipse(img, (300, 200), (150, 100), 45, 0, 360, (180, 200, 220), -1)
        cv2.putText(img, 'Water Damage Stain', (150, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
    
    return img


def save_test_images():
    """Save test images to temp folder"""
    temp_dir = Path('temp_test_images')
    temp_dir.mkdir(exist_ok=True)
    
    images = {}
    for defect_type in ['crack', 'spalling', 'water_damage']:
        img = create_test_image(defect_type)
        img_path = temp_dir / f'test_{defect_type}.jpg'
        cv2.imwrite(str(img_path), img)
        images[defect_type] = str(img_path)
        print(f"✅ Created test image: {img_path}")
    
    return images


def test_basic_image_analysis(analyzer, image_path):
    """Test 1: Basic image analysis"""
    print("\n" + "="*70)
    print("TEST 1: Basic Image Analysis")
    print("="*70)
    
    result = analyzer.analyze_construction_image(
        image_path=image_path,
        context="This is a test image for construction defect detection"
    )
    
    if result:
        print("✅ Image analysis successful!")
        print("\n📊 Analysis Result:")
        print("-" * 70)
        print(result[:800] + "..." if len(result) > 800 else result)
        print("-" * 70)
        return True
    else:
        print("❌ Image analysis failed")
        return False


def test_defect_detection(analyzer, image_path, defect_info):
    """Test 2: Defect detection with context"""
    print("\n" + "="*70)
    print("TEST 2: Defect Detection with Context")
    print("="*70)
    
    detected_defects = [defect_info]
    
    result = analyzer.analyze_defects(
        image_path=image_path,
        detected_defects=detected_defects
    )
    
    if result:
        print("✅ Defect analysis successful!")
        print("\n📊 Defect Analysis:")
        print("-" * 70)
        print(result[:800] + "..." if len(result) > 800 else result)
        print("-" * 70)
        return True
    else:
        print("❌ Defect analysis failed")
        return False


def test_multiple_images(analyzer, images):
    """Test 3: Multiple image analysis"""
    print("\n" + "="*70)
    print("TEST 3: Multiple Image Analysis")
    print("="*70)
    
    results = {}
    for defect_type, img_path in images.items():
        print(f"\n🔍 Analyzing {defect_type}...")
        result = analyzer.analyze_construction_image(
            image_path=img_path,
            context=f"Analyze this {defect_type.replace('_', ' ')} defect"
        )
        results[defect_type] = result
        
        if result:
            print(f"  ✅ {defect_type}: {len(result)} characters generated")
        else:
            print(f"  ❌ {defect_type}: Failed")
    
    success_count = sum(1 for r in results.values() if r)
    print(f"\n📊 Summary: {success_count}/{len(images)} images analyzed successfully")
    return success_count == len(images)


def test_vision_with_text_context(analyzer, image_path):
    """Test 4: Vision + Text context understanding"""
    print("\n" + "="*70)
    print("TEST 4: Vision + Text Context Understanding")
    print("="*70)
    
    context = """
    Building: Commercial Office Building
    Location: Floor 3, Room 301
    Previous Inspection: No major issues found
    Current Concern: Possible structural damage
    Weather Conditions: Recent heavy rainfall
    """
    
    result = analyzer.analyze_construction_image(
        image_path=image_path,
        context=context
    )
    
    if result:
        print("✅ Context-aware analysis successful!")
        print("\n📊 Analysis with Context:")
        print("-" * 70)
        print(result[:800] + "..." if len(result) > 800 else result)
        print("-" * 70)
        
        # Check if context was understood
        context_keywords = ['building', 'floor', 'room', 'rainfall', 'weather']
        found_keywords = sum(1 for kw in context_keywords if kw.lower() in result.lower())
        print(f"\n📝 Context Understanding: {found_keywords}/{len(context_keywords)} keywords referenced")
        return True
    else:
        print("❌ Context-aware analysis failed")
        return False


def main():
    print("="*70)
    print("Qwen2-VL 72B Vision Capabilities Test Suite")
    print("="*70)
    
    # Initialize analyzer
    print("\n🔄 Initializing LM Studio analyzer...")
    analyzer = LMStudioAnalyzer()
    
    # Check connection
    print("🔍 Checking connection...")
    if not analyzer.check_connection():
        print("❌ Failed to connect to LM Studio")
        print("Please ensure LM Studio is running at the configured endpoint")
        return
    
    print("✅ Connected to LM Studio with Qwen2-VL 72B model")
    
    # Create test images
    print("\n📸 Creating test images...")
    images = save_test_images()
    
    # Run tests
    test_results = {}
    
    try:
        # Test 1: Basic image analysis
        test_results['basic'] = test_basic_image_analysis(
            analyzer, 
            images['crack']
        )
        
        # Test 2: Defect detection
        crack_defect = {
            'type': 'crack',
            'severity': 'high',
            'location': 'wall',
            'description': 'Vertical crack in concrete wall',
            'confidence': 0.92
        }
        test_results['defect'] = test_defect_detection(
            analyzer,
            images['crack'],
            crack_defect
        )
        
        # Test 3: Multiple images
        test_results['multiple'] = test_multiple_images(analyzer, images)
        
        # Test 4: Vision + context
        test_results['context'] = test_vision_with_text_context(
            analyzer,
            images['water_damage']
        )
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    # Summary
    print("\n" + "="*70)
    print("Test Summary")
    print("="*70)
    
    passed = sum(1 for result in test_results.values() if result)
    total = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name.upper()}")
    
    print(f"\n📊 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All vision tests passed! Qwen2-VL 72B is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
    
    print("\n💡 Note: Test images are saved in 'temp_test_images/' folder")
    print("="*70)


if __name__ == "__main__":
    main()
