"""
Building Defect Detection POC - Main Application
Run this to start the interactive application
"""

import sys
from pathlib import Path
import argparse

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.llm import LMStudioAnalyzer, DefectAnalyzer
from src.ocr import PaddleOCRProcessor
from src.defect_detection import CrackDetector
from src.utils.logger import logger


def print_banner():
    """Print application banner"""
    print("\n" + "="*80)
    print(" " * 20 + "🏗️  BUILDING DEFECT DETECTION POC")
    print(" " * 25 + "Construction Analysis System")
    print("="*80)


def print_menu():
    """Print main menu"""
    print("\n📋 MAIN MENU:")
    print("=" * 50)
    print("1. 🔍 Analyze Construction Image")
    print("2. 📄 Extract Text from Document/Blueprint (OCR)")
    print("3. 🔨 Detect Cracks in Concrete")
    print("4. 📊 Generate Inspection Report")
    print("5. 🏛️ Parse DWG/DXF File")
    print("6. ⚙️  Test LM Studio Connection")
    print("7. 📚 View Examples")
    print("8. ❌ Exit")
    print("=" * 50)


def test_lmstudio():
    """Test LM Studio connection"""
    print("\n🔌 Testing LM Studio Connection...")
    print("-" * 50)
    
    try:
        analyzer = LMStudioAnalyzer()
        
        if analyzer.check_connection():
            print("\n✅ LM Studio is connected!")
            print(f"   📍 Endpoint: {analyzer.base_url}")
            print(f"   🤖 Model: {analyzer.model_name}")
            print("\n✨ You can use local LLM for FREE analysis!")
            return True
        else:
            print("\n⚠️  LM Studio not connected")
            print("\n💡 To start LM Studio:")
            print("   1. Open LM Studio application")
            print("   2. Load a model")
            print("   3. Start the local server")
            return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False


def run_ocr():
    """Run OCR on image"""
    print("\n📄 OCR Text Extraction")
    print("-" * 50)
    
    image_path = input("\n📁 Enter image path: ").strip()
    
    if not Path(image_path).exists():
        print(f"❌ File not found: {image_path}")
        return
    
    try:
        print("\n⏳ Initializing OCR...")
        ocr = PaddleOCRProcessor(lang="en", use_gpu=False)
        
        print("⏳ Extracting text...")
        text = ocr.extract_full_text(image_path)
        
        print("\n✅ Text Extraction Complete!")
        print("\n" + "="*50)
        print("EXTRACTED TEXT:")
        print("="*50)
        print(text)
        print("="*50)
        
        # Save result
        output_file = Path('data/outputs/ocr_result.txt')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(text)
        print(f"\n💾 Saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def run_crack_detection():
    """Run crack detection"""
    print("\n🔨 Crack Detection")
    print("-" * 50)
    
    image_path = input("\n📁 Enter image path: ").strip()
    
    if not Path(image_path).exists():
        print(f"❌ File not found: {image_path}")
        return
    
    try:
        print("\n⏳ Initializing crack detector...")
        detector = CrackDetector()
        
        print("⏳ Detecting cracks...")
        result = detector.detect_cracks(image_path)
        
        print("\n✅ Crack Detection Complete!")
        print(f"\n📊 Results:")
        print(f"   Cracks detected: {result['cracks_detected']}")
        print(f"   Overall severity: {result['overall_severity']}")
        
        if result['cracks_detected'] > 0:
            print(f"\n   Crack details:")
            for i, crack in enumerate(result['cracks'], 1):
                print(f"   {i}. Length: {crack['length']:.1f}px, "
                      f"Width: {crack['width']:.1f}px, "
                      f"Severity: {crack['severity']}")
        
        # Save visualization
        import cv2
        output_file = Path('data/outputs/crack_detection_result.jpg')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_file), result['visualization'])
        print(f"\n💾 Visualization saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def run_complete_analysis():
    """Run complete defect analysis"""
    print("\n🔍 Complete Defect Analysis")
    print("-" * 50)
    
    image_path = input("\n📁 Enter image path: ").strip()
    
    if not Path(image_path).exists():
        print(f"❌ File not found: {image_path}")
        return
    
    use_llm = input("\n🤖 Use LM Studio for AI analysis? (y/n): ").strip().lower() == 'y'
    
    try:
        print("\n⏳ Initializing analyzer...")
        analyzer = DefectAnalyzer(
            use_llm=use_llm,
            llm_provider='lmstudio' if use_llm else None
        )
        
        print("⏳ Analyzing image...")
        print("   - Running crack detection...")
        print("   - Running defect detection...")
        if use_llm:
            print("   - Running LLM analysis...")
        
        result = analyzer.analyze_complete(
            image_path,
            use_crack_detection=True,
            use_yolo=False  # Set to True when YOLO model is available
        )
        
        print("\n✅ Analysis Complete!")
        print("\n📊 Summary:")
        print(f"   Total defects: {result['summary']['total_defects']}")
        print(f"   Risk level: {result['summary']['risk_level']}")
        
        if use_llm and 'llm_analysis' in result:
            print("\n🤖 LLM Analysis:")
            print("-" * 50)
            print(result['llm_analysis']['analysis'][:500] + "...")
        
        # Save results
        import json
        output_file = Path('data/outputs/complete_analysis.json')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Make result JSON serializable
        save_result = {
            'summary': result['summary'],
            'crack_detection': result.get('crack_detection', {}),
            'llm_analysis': result.get('llm_analysis', {})
        }
        
        output_file.write_text(json.dumps(save_result, indent=2, default=str))
        print(f"\n💾 Full results saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


def generate_inspection_report():
    """Generate inspection report using LLM"""
    print("\n📊 Generate Inspection Report")
    print("-" * 50)
    
    try:
        analyzer = LMStudioAnalyzer()
        
        if not analyzer.check_connection():
            print("\n⚠️  LM Studio not connected. Cannot generate report.")
            return
        
        print("\n📝 Enter inspection findings (or press Enter to use sample data):")
        use_sample = input("Use sample data? (y/n): ").strip().lower() == 'y'
        
        if use_sample:
            findings = [
                {
                    'type': 'crack',
                    'description': 'Vertical crack in load-bearing wall',
                    'severity': 'high',
                    'location': 'North wall, 2nd floor'
                },
                {
                    'type': 'water_damage',
                    'description': 'Water stains with mold growth',
                    'severity': 'critical',
                    'location': 'Ceiling, master bedroom'
                }
            ]
            
            building_info = {
                'address': '123 Main Street',
                'type': 'Residential Building',
                'year_built': '1995',
                'floors': '3'
            }
        else:
            # Manual input
            findings = []
            building_info = {}
            print("\n(Simplified input - using sample data for demo)")
            findings = [{'type': 'sample', 'description': 'Sample finding', 'severity': 'medium'}]
            building_info = {'address': 'Sample Address'}
        
        print("\n⏳ Generating report with LM Studio...")
        report = analyzer.generate_inspection_report(findings, building_info)
        
        print("\n✅ Report Generated!")
        print("\n" + "="*70)
        print(report)
        print("="*70)
        
        # Save report
        output_file = Path('data/outputs/inspection_report.txt')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(report)
        print(f"\n💾 Report saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def parse_dwg():
    """Parse DWG/DXF file with structural integrity analysis"""
    print("\n🏛️  DWG/DXF Parser & Structural Analysis")
    print("-" * 50)
    
    file_path = input("\n📁 Enter DXF file path: ").strip()
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        return
    
    try:
        from src.dwg import DWGParser, DWGAnalyzer, StructuralIntegrityAnalyzer
        
        print("\n⏳ Parsing DXF file...")
        parser = DWGParser()
        result = parser.parse_complete(file_path)
        
        print("\n✅ Parsing Complete!")
        print(f"\n📊 Metadata:")
        print(f"   Layers: {result['metadata']['layer_count']}")
        print(f"   Total entities: {result['metadata']['entity_count']}")
        
        print(f"\n📐 Entities:")
        for entity_type, count in result['entities'].items():
            if count > 0:
                print(f"   {entity_type}: {count}")
        
        if result['text']:
            print(f"\n📝 Text found: {len(result['text'])} items")
            for i, text in enumerate(result['text'][:5], 1):
                print(f"   {i}. {text['text']}")
        
        # Analyze structural elements
        print("\n⏳ Analyzing structural elements...")
        analyzer = DWGAnalyzer()
        structural_analysis = analyzer.analyze_structural_elements(file_path)
        
        stats = structural_analysis['statistics']
        print(f"\n🏗️ Structural Elements:")
        print(f"   Walls: {stats['wall_count']}")
        print(f"   Columns: {stats['column_count']}")
        print(f"   Beams: {stats['beam_count']}")
        
        # Analyze structural integrity
        print("\n⏳ Analyzing structural integrity and defects...")
        integrity_analyzer = StructuralIntegrityAnalyzer()
        integrity_analysis = integrity_analyzer.analyze_structural_integrity(
            result,
            structural_analysis
        )
        
        # Display integrity results
        print("\n" + "="*50)
        print("🏗️  STRUCTURAL INTEGRITY ANALYSIS")
        print("="*50)
        
        status = integrity_analysis['overall_status']
        status_emoji = {
            'CRITICAL': '🔴',
            'HIGH RISK': '🟠',
            'MODERATE': '🟡',
            'ACCEPTABLE': '🟢'
        }.get(status, '⚪')
        
        print(f"\nOverall Status: {status_emoji} {status}")
        
        # Defect summary
        defect_counts = integrity_analysis['defect_summary']
        print(f"\n📊 Defect Summary:")
        print(f"   🔴 Critical: {defect_counts['critical']}")
        print(f"   🟠 High: {defect_counts['high']}")
        print(f"   🟡 Medium: {defect_counts['medium']}")
        print(f"   ⚪ Low: {defect_counts['low']}")
        
        # Show critical and high defects
        critical_high = [d for d in integrity_analysis['defects'] 
                        if d['severity'] in ['critical', 'high']]
        
        if critical_high:
            print(f"\n⚠️  Critical & High Priority Defects:")
            for i, defect in enumerate(critical_high[:10], 1):
                severity_badge = "🔴" if defect['severity'] == 'critical' else "🟠"
                print(f"\n   {i}. {severity_badge} {defect['type']}")
                print(f"      {defect.get('message', defect.get('description', 'No description'))}")
                if defect.get('location'):
                    print(f"      Location: {defect['location']}")
        
        # Show recommendations
        if integrity_analysis['recommendations']:
            print(f"\n💡 Top Recommendations:")
            for i, rec in enumerate(integrity_analysis['recommendations'][:3], 1):
                print(f"   {i}. {rec}")
        
        # Structural metrics
        metrics = integrity_analysis.get('structural_metrics', {})
        if metrics:
            print(f"\n📊 Structural Metrics:")
            if metrics.get('average_column_spacing'):
                print(f"   Average Column Spacing: {metrics['average_column_spacing']:.2f}m")
            if metrics.get('max_beam_span'):
                print(f"   Maximum Beam Span: {metrics['max_beam_span']:.2f}m")
            if metrics.get('wall_continuity_score'):
                print(f"   Wall Continuity: {metrics['wall_continuity_score']:.1f}%")
            if metrics.get('geometry_quality_score'):
                print(f"   Geometry Quality: {metrics['geometry_quality_score']:.1f}%")
        
        # Save results
        import json
        output_file = Path('data/outputs/dwg_complete_analysis.json')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        full_result = {
            'parsed_data': result,
            'structural_analysis': structural_analysis,
            'integrity_analysis': integrity_analysis
        }
        
        output_file.write_text(json.dumps(full_result, indent=2, default=str))
        print(f"\n💾 Full analysis saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


def show_examples():
    """Show example usage"""
    print("\n📚 Examples")
    print("-" * 50)
    print("""
Available example scripts:

1. examples.py - Basic usage examples
   Run: python3 examples.py

2. examples_lmstudio.py - LM Studio integration examples
   Run: python3 examples_lmstudio.py

3. test_lmstudio_live.py - Live LM Studio tests
   Run: python3 test_lmstudio_live.py

Documentation:
- docs/SETUP_GUIDE.md - Setup instructions
- docs/OCR_IMPLEMENTATION.md - OCR usage
- docs/DEFECT_DETECTION.md - Defect detection guide
- docs/LLM_INTEGRATION.md - LLM integration
- docs/LMSTUDIO_SETUP.md - LM Studio setup

Sample data needed:
- Place images in data/raw/
- Place DXF files in data/raw/
- Results saved to data/outputs/
""")


def main():
    """Main application loop"""
    print_banner()
    
    parser = argparse.ArgumentParser(description='Building Defect Detection POC')
    parser.add_argument('--test', action='store_true', help='Run quick test')
    parser.add_argument('--image', type=str, help='Analyze specific image')
    args = parser.parse_args()
    
    # Quick test mode
    if args.test:
        print("\n🧪 Running quick test...")
        test_lmstudio()
        return
    
    # Direct image analysis
    if args.image:
        if Path(args.image).exists():
            print(f"\n🔍 Analyzing: {args.image}")
            analyzer = DefectAnalyzer(use_llm=True, llm_provider='lmstudio')
            result = analyzer.analyze_complete(args.image, use_crack_detection=True)
            print(f"\n✅ Analysis complete!")
            print(f"   Risk level: {result['summary']['risk_level']}")
            print(f"   Defects: {result['summary']['total_defects']}")
        else:
            print(f"❌ File not found: {args.image}")
        return
    
    # Interactive mode
    logger.info("Starting Building Defect Detection POC")
    
    while True:
        print_menu()
        choice = input("\n👉 Enter your choice (1-8): ").strip()
        
        if choice == '1':
            run_complete_analysis()
        elif choice == '2':
            run_ocr()
        elif choice == '3':
            run_crack_detection()
        elif choice == '4':
            generate_inspection_report()
        elif choice == '5':
            parse_dwg()
        elif choice == '6':
            test_lmstudio()
        elif choice == '7':
            show_examples()
        elif choice == '8':
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")
        
        input("\n⏎  Press Enter to continue...")
    
    logger.info("Application closed")


if __name__ == "__main__":
    main()
