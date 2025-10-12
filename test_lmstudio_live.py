"""Live Working Example: Using LM Studio for Construction Defect Analysis"""

import sys
from pathlib import Path
import json
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.llm import LMStudioAnalyzer, DefectAnalyzer
from src.ocr import PaddleOCRProcessor
from src.defect_detection import CrackDetector
from src.utils.logger import logger


def test_connection():
    """Test 1: Check if LM Studio is running"""
    print("\n" + "="*80)
    print("TEST 1: LM Studio Connection Check")
    print("="*80)
    
    try:
        analyzer = LMStudioAnalyzer()
        
        print(f"\n📡 Connecting to: {analyzer.base_url}")
        print("⏳ Testing connection...")
        
        if analyzer.check_connection():
            print("\n✅ SUCCESS: LM Studio is running!")
            print(f"   📍 Endpoint: {analyzer.base_url}")
            print(f"   🤖 Model: {analyzer.model_name}")
            return analyzer
        else:
            print("\n❌ FAILED: Cannot connect to LM Studio")
            print("\n💡 To fix this:")
            print("   1. Open LM Studio application")
            print("   2. Load a model (text or vision model)")
            print("   3. Go to 'Local Server' tab")
            print("   4. Click 'Start Server'")
            print("   5. Run this script again")
            return None
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return None


def test_text_generation(analyzer):
    """Test 2: Generate text (inspection report)"""
    print("\n" + "="*80)
    print("TEST 2: Text Generation (Inspection Report)")
    print("="*80)
    
    if analyzer is None:
        print("⚠️  Skipping: No connection to LM Studio")
        return
    
    try:
        print("\n⏳ Generating inspection report...")
        
        # Sample findings
        findings = [
            {
                'type': 'crack',
                'description': 'Vertical crack in concrete wall, approximately 2mm wide',
                'severity': 'high',
                'location': 'North wall, 2nd floor'
            },
            {
                'type': 'water_damage',
                'description': 'Water stains on ceiling with visible mold growth',
                'severity': 'critical',
                'location': 'Bathroom ceiling'
            },
            {
                'type': 'spalling',
                'description': 'Concrete spalling with exposed rebar',
                'severity': 'critical',
                'location': 'Exterior column base'
            }
        ]
        
        building_info = {
            'address': '123 Main Street',
            'type': 'Residential Building',
            'year_built': '1995',
            'floors': '3',
            'inspection_date': datetime.now().strftime('%Y-%m-%d')
        }
        
        # Generate report
        report = analyzer.generate_inspection_report(
            findings=findings,
            building_info=building_info
        )
        
        print("\n✅ SUCCESS: Report generated!")
        print("\n" + "="*80)
        print("GENERATED INSPECTION REPORT")
        print("="*80)
        print(report)
        print("="*80)
        
        # Save report
        output_file = Path('data/outputs/lmstudio_test_report.txt')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(report)
        print(f"\n💾 Report saved to: {output_file}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def test_defect_analysis_text(analyzer):
    """Test 3: Analyze defects (text-based context)"""
    print("\n" + "="*80)
    print("TEST 3: Defect Analysis (Text Context)")
    print("="*80)
    
    if analyzer is None:
        print("⚠️  Skipping: No connection to LM Studio")
        return
    
    try:
        print("\n⏳ Analyzing construction defects...")
        
        # Simulate detected defects (from CV models)
        detected_defects = [
            {'class': 'crack', 'confidence': 0.92, 'bbox': [100, 200, 150, 300]},
            {'class': 'spalling', 'confidence': 0.87, 'bbox': [300, 400, 350, 500]},
            {'class': 'corrosion', 'confidence': 0.78, 'bbox': [500, 100, 600, 200]}
        ]
        
        # Create a prompt for analysis (without image)
        prompt = f"""You are a construction engineer analyzing a building inspection.

Detected Defects:
- Crack (confidence: 92%)
- Concrete spalling (confidence: 87%)
- Metal corrosion (confidence: 78%)

Building Context:
- Type: Concrete structure
- Age: 28 years
- Location: Coastal area (high humidity)
- Previous maintenance: Unknown

Please provide:
1. Risk assessment for each defect
2. Potential causes
3. Recommended immediate actions
4. Long-term maintenance suggestions
5. Estimated repair urgency (1-10 scale)

Be specific and professional."""
        
        # Use text generation for analysis
        payload = {
            "model": analyzer.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert structural engineer specializing in building defect analysis."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 1500,
            "temperature": 0.7
        }
        
        import requests
        response = requests.post(
            f"{analyzer.base_url}/chat/completions",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            analysis = data["choices"][0]["message"]["content"]
            
            print("\n✅ SUCCESS: Analysis complete!")
            print("\n" + "="*80)
            print("DEFECT ANALYSIS")
            print("="*80)
            print(analysis)
            print("="*80)
            
            # Save analysis
            result = {
                'timestamp': datetime.now().isoformat(),
                'detected_defects': detected_defects,
                'analysis': analysis,
                'model': analyzer.model_name
            }
            
            output_file = Path('data/outputs/lmstudio_defect_analysis.json')
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(json.dumps(result, indent=2))
            print(f"\n💾 Analysis saved to: {output_file}")
            
            return True
        else:
            print(f"\n❌ ERROR: API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def test_blueprint_interpretation(analyzer):
    """Test 4: Blueprint interpretation (text-based)"""
    print("\n" + "="*80)
    print("TEST 4: Blueprint Interpretation")
    print("="*80)
    
    if analyzer is None:
        print("⚠️  Skipping: No connection to LM Studio")
        return
    
    try:
        print("\n⏳ Interpreting blueprint specifications...")
        
        # Simulate OCR text extracted from a blueprint
        ocr_text = """
FLOOR PLAN - SECOND FLOOR
SCALE: 1:100
DATE: 2024-10-08

ROOM DIMENSIONS:
- Living Room: 6.5m x 4.8m
- Kitchen: 4.2m x 3.6m
- Bedroom 1: 3.8m x 3.2m
- Bedroom 2: 3.5m x 3.0m
- Bathroom: 2.4m x 2.1m

STRUCTURAL NOTES:
- Concrete columns: 400mm x 400mm
- Wall thickness: 200mm (load-bearing), 100mm (partition)
- Ceiling height: 2.8m
- Floor slab: 150mm reinforced concrete

MATERIALS:
- Walls: Concrete block with cement plaster
- Floor: Ceramic tiles
- Ceiling: Gypsum board

ANNOTATIONS:
- Column spacing: 6m center-to-center
- Load capacity: 5 kN/m²
- Fire rating: 2 hours
"""
        
        prompt = f"""You are a construction engineer reviewing a building blueprint.

Extracted Text from Blueprint:
{ocr_text}

Please analyze and provide:
1. Type of drawing (floor plan, elevation, etc.)
2. Key structural elements identified
3. Important dimensions and specifications
4. Compliance considerations (building codes)
5. Potential design concerns or recommendations
6. Construction cost estimation guidance

Be specific and technical."""
        
        payload = {
            "model": analyzer.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert structural engineer and construction consultant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 1500,
            "temperature": 0.7
        }
        
        import requests
        response = requests.post(
            f"{analyzer.base_url}/chat/completions",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            interpretation = data["choices"][0]["message"]["content"]
            
            print("\n✅ SUCCESS: Blueprint interpreted!")
            print("\n" + "="*80)
            print("BLUEPRINT INTERPRETATION")
            print("="*80)
            print(interpretation)
            print("="*80)
            
            # Save interpretation
            result = {
                'timestamp': datetime.now().isoformat(),
                'ocr_text': ocr_text,
                'interpretation': interpretation,
                'model': analyzer.model_name
            }
            
            output_file = Path('data/outputs/lmstudio_blueprint_analysis.json')
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(json.dumps(result, indent=2))
            print(f"\n💾 Interpretation saved to: {output_file}")
            
            return True
        else:
            print(f"\n❌ ERROR: API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def test_safety_assessment(analyzer):
    """Test 5: Safety assessment and recommendations"""
    print("\n" + "="*80)
    print("TEST 5: Safety Assessment & Recommendations")
    print("="*80)
    
    if analyzer is None:
        print("⚠️  Skipping: No connection to LM Studio")
        return
    
    try:
        print("\n⏳ Performing safety assessment...")
        
        scenario = """
Building Inspection Scenario:
- Building Type: 30-year-old reinforced concrete residential building
- Location: Coastal area with high humidity and salt exposure
- Recent Event: Heavy rainfall and flooding in basement

Observations:
1. Multiple vertical cracks in load-bearing walls (2-5mm wide)
2. Visible rust stains on concrete surface indicating rebar corrosion
3. Water seepage through basement walls
4. Spalling concrete on exterior columns (3 locations)
5. Sagging ceiling in ground floor corridor
6. Mold growth on interior walls (basement and ground floor)

Current Status:
- Building is occupied (20 residential units)
- No immediate evacuation ordered
- Residents complaining of ceiling leaks and cracks

Required:
As a structural engineer, provide:
1. Immediate safety risk assessment (1-10 scale)
2. Urgent actions required within 24 hours
3. Short-term remedial measures (1-2 weeks)
4. Long-term repair strategy
5. Estimated repair costs (rough range)
6. Recommendations for temporary occupancy restrictions
"""
        
        payload = {
            "model": analyzer.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a senior structural engineer with 25+ years of experience in building safety assessment and structural rehabilitation."
                },
                {
                    "role": "user",
                    "content": scenario
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }
        
        import requests
        response = requests.post(
            f"{analyzer.base_url}/chat/completions",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            assessment = data["choices"][0]["message"]["content"]
            
            print("\n✅ SUCCESS: Safety assessment complete!")
            print("\n" + "="*80)
            print("SAFETY ASSESSMENT & RECOMMENDATIONS")
            print("="*80)
            print(assessment)
            print("="*80)
            
            # Save assessment
            result = {
                'timestamp': datetime.now().isoformat(),
                'scenario': scenario,
                'assessment': assessment,
                'model': analyzer.model_name
            }
            
            output_file = Path('data/outputs/lmstudio_safety_assessment.json')
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(json.dumps(result, indent=2))
            print(f"\n💾 Assessment saved to: {output_file}")
            
            return True
        else:
            print(f"\n❌ ERROR: API returned status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


def generate_summary(results):
    """Generate test summary"""
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    total_tests = len(results)
    passed_tests = sum(1 for r in results.values() if r)
    failed_tests = total_tests - passed_tests
    
    print(f"\n📊 Results:")
    print(f"   Total Tests: {total_tests}")
    print(f"   ✅ Passed: {passed_tests}")
    print(f"   ❌ Failed: {failed_tests}")
    print(f"   Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\n📋 Details:")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status} - {test_name}")
    
    print("\n📁 Output Files:")
    output_dir = Path('data/outputs')
    if output_dir.exists():
        files = list(output_dir.glob('lmstudio_*.{txt,json}'))
        if files:
            for file in files:
                print(f"   📄 {file}")
        else:
            print("   (No output files generated)")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed! LM Studio integration is working perfectly.")
        print("\n💡 Next Steps:")
        print("   1. Use these examples in your own code")
        print("   2. Test with real construction images")
        print("   3. Integrate with OCR and defect detection")
        print("   4. Build complete analysis pipelines")
    else:
        print("\n⚠️  Some tests failed. Check the errors above.")


def main():
    """Run all working tests"""
    print("\n" + "="*80)
    print(" " * 15 + "LM STUDIO LIVE WORKING EXAMPLE")
    print(" " * 20 + "Construction Defect Analysis")
    print("="*80)
    print("\n🎯 This script tests LM Studio with REAL functionality")
    print("📝 All outputs will be saved to data/outputs/")
    
    logger.info("Starting LM Studio live tests")
    
    results = {}
    
    # Test 1: Connection
    analyzer = test_connection()
    results['Connection Test'] = analyzer is not None
    
    if analyzer:
        # Test 2: Text Generation
        results['Text Generation (Report)'] = test_text_generation(analyzer)
        
        # Test 3: Defect Analysis
        results['Defect Analysis'] = test_defect_analysis_text(analyzer)
        
        # Test 4: Blueprint Interpretation
        results['Blueprint Interpretation'] = test_blueprint_interpretation(analyzer)
        
        # Test 5: Safety Assessment
        results['Safety Assessment'] = test_safety_assessment(analyzer)
    else:
        print("\n⚠️  Cannot proceed without LM Studio connection")
        print("   Make sure LM Studio is running and try again")
        results['Text Generation (Report)'] = False
        results['Defect Analysis'] = False
        results['Blueprint Interpretation'] = False
        results['Safety Assessment'] = False
    
    # Summary
    generate_summary(results)
    
    print("\n" + "="*80)
    logger.info("LM Studio live tests complete")


if __name__ == "__main__":
    main()
