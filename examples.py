"""Example usage of the Building Defect Detection POC"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.ocr import PaddleOCRProcessor, OCRPipeline
from src.defect_detection import YOLODefectDetector, CrackDetector
from src.utils.logger import logger


def example_ocr():
    """Example: OCR text extraction"""
    print("\n" + "="*50)
    print("EXAMPLE 1: OCR Text Extraction")
    print("="*50)
    
    # Initialize OCR
    ocr = PaddleOCRProcessor(lang="en", use_gpu=False)
    
    # Example usage (replace with actual image path)
    print("\nOCR processor initialized successfully!")
    print("Usage:")
    print("  results = ocr.extract_text('path/to/image.jpg')")
    print("  text = ocr.extract_full_text('path/to/blueprint.jpg')")
    print("  blueprint = ocr.extract_from_blueprint('path/to/blueprint.jpg')")


def example_crack_detection():
    """Example: Crack detection"""
    print("\n" + "="*50)
    print("EXAMPLE 2: Crack Detection")
    print("="*50)
    
    # Initialize detector
    detector = CrackDetector(
        min_crack_length=50,
        max_crack_width=20
    )
    
    print("\nCrack detector initialized successfully!")
    print("Usage:")
    print("  result = detector.detect_cracks('path/to/concrete.jpg')")
    print("  print(f\"Found {result['cracks_detected']} cracks\")")
    print("  cv2.imwrite('output.jpg', result['visualization'])")


def example_yolo_detection():
    """Example: YOLO defect detection"""
    print("\n" + "="*50)
    print("EXAMPLE 3: YOLO Defect Detection")
    print("="*50)
    
    print("\nYOLO detector initialization:")
    print("  detector = YOLODefectDetector(")
    print("      model_path='models/yolo/best.pt',")
    print("      confidence_threshold=0.5")
    print("  )")
    print("\nUsage:")
    print("  result = detector.detect('path/to/image.jpg')")
    print("  print(f\"Detected {result['detection_count']} defects\")")


def example_complete_pipeline():
    """Example: Complete analysis pipeline"""
    print("\n" + "="*50)
    print("EXAMPLE 4: Complete Analysis Pipeline")
    print("="*50)
    
    print("\nComplete pipeline combines:")
    print("  1. OCR for text extraction")
    print("  2. Classical CV for crack detection")
    print("  3. YOLO for general defect detection")
    print("  4. LLM for intelligent analysis")
    print("\nCode example:")
    print("""
from src.llm import DefectAnalyzer

# Initialize analyzer
analyzer = DefectAnalyzer(
    yolo_model_path='models/yolo/best.pt',
    use_llm=True
)

# Complete analysis
result = analyzer.analyze_complete(
    'building_facade.jpg',
    use_crack_detection=True,
    use_yolo=True
)

# Access results
print(f"Total defects: {result['summary']['total_defects']}")
print(f"Risk level: {result['summary']['risk_level']}")
""")


def example_dwg_processing():
    """Example: DWG/DXF processing"""
    print("\n" + "="*50)
    print("EXAMPLE 5: DWG/DXF Processing")
    print("="*50)
    
    print("\nDWG/DXF parser usage:")
    print("""
from src.dwg import DWGParser, DWGAnalyzer

# Parse DXF file
parser = DWGParser()
result = parser.parse_complete('path/to/drawing.dxf')

# Analyze structure
analyzer = DWGAnalyzer()
structural = analyzer.analyze_structural_elements('drawing.dxf')

print(f"Walls: {structural['statistics']['wall_count']}")
print(f"Columns: {structural['statistics']['column_count']}")
""")


def show_project_structure():
    """Show project structure"""
    print("\n" + "="*50)
    print("PROJECT STRUCTURE")
    print("="*50)
    
    print("""
poc_buildingocr/
├── src/
│   ├── ocr/                 # OCR processing
│   │   ├── paddle_ocr.py
│   │   └── ocr_pipeline.py
│   ├── dwg/                 # DWG/CAD processing
│   │   ├── dwg_parser.py
│   │   └── dwg_analyzer.py
│   ├── defect_detection/    # Defect detection
│   │   ├── yolo_detector.py
│   │   └── crack_detector.py
│   ├── llm/                 # LLM integration
│   │   ├── openai_analyzer.py
│   │   └── defect_analyzer.py
│   └── utils/               # Utilities
├── models/                  # Trained models
├── data/                    # Data directories
├── docs/                    # Documentation
│   ├── SETUP_GUIDE.md
│   ├── OCR_IMPLEMENTATION.md
│   ├── DWG_IMPLEMENTATION.md
│   ├── DEFECT_DETECTION.md
│   └── LLM_INTEGRATION.md
└── requirements.txt
""")


def main():
    """Run all examples"""
    print("\n" + "="*80)
    print(" " * 20 + "BUILDING DEFECT DETECTION POC")
    print(" " * 25 + "Usage Examples")
    print("="*80)
    
    logger.info("Running example demonstrations")
    
    show_project_structure()
    example_ocr()
    example_crack_detection()
    example_yolo_detection()
    example_dwg_processing()
    example_complete_pipeline()
    
    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("""
1. Install dependencies:
   pip install -r requirements.txt

2. Configure API keys in .env file:
   OPENAI_API_KEY=your-key-here

3. Read the documentation:
   - docs/SETUP_GUIDE.md
   - docs/OCR_IMPLEMENTATION.md
   - docs/DEFECT_DETECTION.md
   - docs/LLM_INTEGRATION.md

4. Try with your own data:
   - Place images in data/raw/
   - Run analysis scripts
   - Check outputs in data/outputs/

5. Train custom models:
   - Prepare dataset in YOLO format
   - Update training configuration
   - Run training scripts

For detailed guides, see the docs/ directory!
""")
    
    print("="*80)
    logger.info("Example demonstrations complete")


if __name__ == "__main__":
    main()
