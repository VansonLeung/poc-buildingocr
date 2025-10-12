"""
Building Defect Detection POC - GUI Application (Gradio)
Run this to start the web-based interface
"""

import sys
from pathlib import Path
import json
from datetime import datetime
import cv2
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr
from src.llm import LMStudioAnalyzer, DefectAnalyzer
from src.ocr import PaddleOCRProcessor
from src.defect_detection import CrackDetector
from src.dwg import DWGParser, DWGAnalyzer, StructuralIntegrityAnalyzer
from src.utils.logger import logger


# Global instances
ocr_processor = None
crack_detector = None
defect_analyzer = None
lmstudio_analyzer = None
dwg_parser = None
dwg_analyzer = None
structural_analyzer = None
defect_analyzer = None
lmstudio_analyzer = None


def initialize_models():
    """Initialize models on startup"""
    global crack_detector, lmstudio_analyzer
    
    logger.info("Initializing models...")
    
    try:
        # Initialize crack detector
        crack_detector = CrackDetector()
        logger.info("✓ Crack detector initialized")
    except Exception as e:
        logger.error(f"Failed to initialize crack detector: {e}")
    
    try:
        # Initialize LM Studio analyzer
        lmstudio_analyzer = LMStudioAnalyzer()
        if lmstudio_analyzer.check_connection():
            logger.info(f"✓ LM Studio connected: {lmstudio_analyzer.model_name}")
        else:
            logger.warning("⚠ LM Studio not connected")
            lmstudio_analyzer = None
    except Exception as e:
        logger.error(f"Failed to initialize LM Studio: {e}")
        lmstudio_analyzer = None


def test_lmstudio_connection():
    """Test LM Studio connection"""
    try:
        analyzer = LMStudioAnalyzer()
        if analyzer.check_connection():
            return f"""✅ **Connected Successfully!**

**Endpoint:** {analyzer.base_url}
**Model:** {analyzer.model_name}

LM Studio is ready for FREE local AI analysis!
"""
        else:
            return """⚠️ **Cannot Connect to LM Studio**

**To fix this:**
1. Open LM Studio application
2. Load a model (text or vision model)
3. Go to 'Local Server' tab
4. Click 'Start Server'
5. Try again

Default endpoint: http://localhost:1234/v1
"""
    except Exception as e:
        return f"❌ **Error:** {str(e)}"


def run_ocr_analysis(image):
    """Run OCR on uploaded image"""
    if image is None:
        return "⚠️ Please upload an image first"
    
    try:
        global ocr_processor
        
        # Initialize OCR if needed
        if ocr_processor is None:
            logger.info("Initializing OCR processor...")
            ocr_processor = PaddleOCRProcessor(lang="en", use_gpu=False)
        
        # Save uploaded image temporarily
        temp_path = Path('data/temp/uploaded_image.jpg')
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(temp_path), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
        
        # Extract text
        logger.info("Extracting text...")
        text = ocr_processor.extract_full_text(str(temp_path))
        
        if not text or text.strip() == "":
            text = "No text detected in the image"
        
        # Save result
        output_file = Path('data/outputs/ocr_result.txt')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(text)
        
        return f"""✅ **Text Extraction Complete**

**Extracted Text:**
{text}

---
*Saved to: {output_file}*
"""
    
    except Exception as e:
        logger.error(f"OCR error: {e}")
        return f"❌ **Error:** {str(e)}"


def run_crack_detection_analysis(image):
    """Run crack detection on uploaded image"""
    if image is None:
        return None, "⚠️ Please upload an image first"
    
    try:
        global crack_detector
        
        # Initialize if needed
        if crack_detector is None:
            crack_detector = CrackDetector()
        
        # Save uploaded image temporarily
        temp_path = Path('data/temp/uploaded_image.jpg')
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(temp_path), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
        
        # Detect cracks
        logger.info("Detecting cracks...")
        result = crack_detector.detect_cracks(str(temp_path))
        
        # Convert visualization to RGB
        vis_rgb = cv2.cvtColor(result['visualization'], cv2.COLOR_BGR2RGB)
        
        # Save visualization
        output_file = Path('data/outputs/crack_detection.jpg')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_file), result['visualization'])
        
        # Create report
        report = f"""✅ **Crack Detection Complete**

**Summary:**
- Cracks detected: {result['cracks_detected']}
- Overall severity: {result['overall_severity']}

"""
        
        if result['cracks_detected'] > 0:
            report += "**Crack Details:**\n"
            for i, crack in enumerate(result['cracks'], 1):
                report += f"{i}. Length: {crack['length']:.1f}px, Width: {crack['width']:.1f}px, Severity: {crack['severity']}\n"
        
        report += f"\n---\n*Visualization saved to: {output_file}*"
        
        return vis_rgb, report
    
    except Exception as e:
        logger.error(f"Crack detection error: {e}")
        return None, f"❌ **Error:** {str(e)}"


def run_complete_defect_analysis(image, use_llm):
    """Run complete defect analysis"""
    if image is None:
        return None, "⚠️ Please upload an image first"
    
    try:
        # Initialize analyzer
        logger.info("Initializing defect analyzer...")
        analyzer = DefectAnalyzer(
            use_llm=use_llm,
            llm_provider='lmstudio' if use_llm else None
        )
        
        # Save uploaded image temporarily
        temp_path = Path('data/temp/uploaded_image.jpg')
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(temp_path), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
        
        # Run analysis
        logger.info("Running complete analysis...")
        result = analyzer.analyze_complete(
            str(temp_path),
            use_crack_detection=True,
            use_yolo=True  # YOLO11n enabled (pretrained on COCO, or custom model if trained)
        )
        
        # Get visualization if available
        output_image = None
        if 'detections' in result and 'cracks' in result['detections']:
            crack_result = result['detections']['cracks']
            if crack_result.get('visualization') is not None:
                vis = crack_result['visualization']
                output_image = cv2.cvtColor(vis, cv2.COLOR_BGR2RGB)
            else:
                output_image = image
        else:
            output_image = image
        
        # Create report
        report = f"""✅ **Analysis Complete**

**Summary:**
- Total defects: {result['summary']['total_defects']}
- Risk level: {result['summary']['risk_level']}
- Highest severity: {result['summary'].get('highest_severity', 'none')}

"""
        
        # Add crack detection results
        if 'detections' in result and 'cracks' in result['detections']:
            cd = result['detections']['cracks']
            report += f"""**Crack Detection:**
- Cracks found: {cd.get('cracks_detected', 0)}
- Overall severity: {cd.get('overall_severity', 'unknown')}

"""
        
        # Add YOLO detection results
        if 'detections' in result and 'yolo' in result['detections']:
            yolo = result['detections']['yolo']
            detections = yolo.get('detections', [])
            report += f"""**🎯 YOLO11 Object Detection:**
- Objects detected: {len(detections)}

"""
            if detections:
                report += "**Detected Objects:**\n"
                for i, det in enumerate(detections[:10], 1):  # Show first 10
                    conf = det.get('confidence', 0) * 100
                    report += f"{i}. {det.get('class', 'unknown')} (confidence: {conf:.1f}%)\n"
                
                if len(detections) > 10:
                    report += f"\n*...and {len(detections) - 10} more objects*\n"
                report += "\n"
        
        # Add LLM analysis
        if use_llm and 'llm_analysis' in result and result['llm_analysis']:
            analysis_text = result['llm_analysis'].get('analysis', 'No analysis available')
            if analysis_text and len(analysis_text) > 50:
                report += f"""**🤖 AI Analysis (LM Studio):**

{analysis_text}

"""
            else:
                report += """**⚠️ AI Analysis:**
LM Studio model may not support vision analysis. 
Consider using a vision-capable model like LLaVA or Llama 3.2 Vision.

"""
        elif use_llm:
            report += """**⚠️ AI Analysis:**
LM Studio analysis failed. This may be because:
1. The loaded model doesn't support vision/image analysis
2. Network connection issue
3. Model is still warming up

**Recommendation:** Load a vision model in LM Studio (e.g., LLaVA 1.6)

"""
        
        # Save results
        output_file = Path('data/outputs/complete_analysis.json')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        save_result = {
            'timestamp': datetime.now().isoformat(),
            'summary': result['summary'],
            'crack_detection': result.get('crack_detection', {}),
            'llm_analysis': result.get('llm_analysis', {})
        }
        
        output_file.write_text(json.dumps(save_result, indent=2, default=str))
        
        report += f"\n---\n*Full results saved to: {output_file}*"
        
        return output_image, report
    
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        import traceback
        traceback.print_exc()
        return None, f"❌ **Error:** {str(e)}\n\nCheck console for details."


def generate_inspection_report_gui(findings_text, use_sample_data):
    """Generate inspection report"""
    try:
        global lmstudio_analyzer
        
        if lmstudio_analyzer is None:
            lmstudio_analyzer = LMStudioAnalyzer()
            if not lmstudio_analyzer.check_connection():
                return "⚠️ **LM Studio not connected**\n\nPlease start LM Studio and try again."
        
        # Use sample data or parse input
        if use_sample_data:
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
        else:
            # Simple parsing
            findings = [
                {'type': 'custom', 'description': findings_text, 'severity': 'medium'}
            ]
            building_info = {'inspection_date': datetime.now().strftime('%Y-%m-%d')}
        
        # Generate report
        logger.info("Generating inspection report...")
        report = lmstudio_analyzer.generate_inspection_report(findings, building_info)
        
        # Save report
        output_file = Path('data/outputs/inspection_report.txt')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(report)
        
        return f"""{report}

---
*Report saved to: {output_file}*
"""
    
    except Exception as e:
        logger.error(f"Report generation error: {e}")
        return f"❌ **Error:** {str(e)}"


def run_dwg_analysis(file):
    """Run DWG/DXF file analysis with structural integrity check"""
    if file is None:
        return "⚠️ Please upload a DWG or DXF file first"
    
    try:
        global dwg_parser, dwg_analyzer, structural_analyzer
        
        # Initialize DWG processors if needed
        if dwg_parser is None:
            logger.info("Initializing DWG parser...")
            dwg_parser = DWGParser()
        
        if dwg_analyzer is None:
            logger.info("Initializing DWG analyzer...")
            dwg_analyzer = DWGAnalyzer()
        
        if structural_analyzer is None:
            logger.info("Initializing Structural Integrity Analyzer...")
            structural_analyzer = StructuralIntegrityAnalyzer()
        
        # Save uploaded file temporarily
        temp_path = Path('data/temp/uploaded_drawing.dxf')
        temp_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy uploaded file
        import shutil
        shutil.copy(file.name, temp_path)
        
        logger.info(f"Processing DWG/DXF file: {Path(file.name).name}")
        
        # Get original filename
        original_filename = Path(file.name).name
        
        # Parse the file
        parsed_data = dwg_parser.parse_complete(str(temp_path))
        
        # Analyze structural elements
        structural_analysis = dwg_analyzer.analyze_structural_elements(str(temp_path))
        
        # NEW: Analyze structural integrity and defects
        logger.info("Analyzing structural integrity...")
        integrity_analysis = structural_analyzer.analyze_structural_integrity(
            parsed_data,
            structural_analysis
        )
        
        # Format results
        result = f"""## 📐 DWG/DXF Analysis Results

### File Information
- **Filename**: {original_filename}
- **DXF Version**: {parsed_data['metadata']['dxf_version']}
- **Units**: {parsed_data['metadata'].get('units', 'Unknown')}
- **Layers**: {parsed_data['metadata']['layer_count']}
- **Total Entities**: {parsed_data['metadata']['modelspace_entity_count']}

### Layer Information
"""
        
        # Add layer details
        for i, layer in enumerate(parsed_data['layers'][:10], 1):  # Show first 10 layers
            result += f"\n{i}. **{layer['name']}** - Color: {layer['color']}, "
            result += f"On: {'✅' if not layer.get('off', False) else '❌'}"
        
        if len(parsed_data['layers']) > 10:
            result += f"\n\n*...and {len(parsed_data['layers']) - 10} more layers*"
        
        # Add geometry summary (handle the actual structure)
        geometry = parsed_data['geometry']
        result += f"""

### Geometry Summary
- **Lines**: {len(geometry.get('lines', []))}
- **Polylines**: {len(geometry.get('polylines', []))}
- **Text Entities**: {len(parsed_data['text'])}

### Structural Elements
"""
        
        # Add structural analysis
        stats = structural_analysis['statistics']
        result += f"""
- **Walls**: {stats['wall_count']}
- **Columns**: {stats['column_count']}
- **Beams**: {stats['beam_count']}

### Structural Layers Identified
"""
        
        if structural_analysis['structural_layers']:
            for layer in structural_analysis['structural_layers']:
                result += f"- {layer}\n"
        else:
            result += "*No structural layers identified*\n"
        
        # Add structural integrity analysis
        result += "\n---\n\n"
        result += "## 🏗️ Structural Integrity Analysis\n\n"
        
        # Overall status with color coding
        status = integrity_analysis['overall_status']
        status_emoji = {
            'CRITICAL': '🔴',
            'HIGH RISK': '🟠',
            'MODERATE': '🟡',
            'ACCEPTABLE': '🟢'
        }.get(status, '⚪')
        
        result += f"### Overall Status: {status_emoji} **{status}**\n\n"
        
        # Defect summary
        defect_counts = integrity_analysis['defect_summary']
        result += "### Defect Summary\n"
        result += f"- 🔴 **Critical**: {defect_counts['critical']} defect(s)\n"
        result += f"- 🟠 **High**: {defect_counts['high']} defect(s)\n"
        result += f"- 🟡 **Medium**: {defect_counts['medium']} defect(s)\n"
        result += f"- ⚪ **Low**: {defect_counts['low']} defect(s)\n\n"
        
        # Detailed defects
        if integrity_analysis['defects']:
            result += "### Detected Defects\n\n"
            for i, defect in enumerate(integrity_analysis['defects'][:10], 1):  # Show first 10
                severity_badge = {
                    'critical': '🔴 CRITICAL',
                    'high': '🟠 HIGH',
                    'medium': '🟡 MEDIUM',
                    'low': '⚪ LOW'
                }.get(defect['severity'], '⚪ LOW')
                
                result += f"{i}. **{severity_badge}** - {defect['type']}\n"
                result += f"   - {defect.get('message', defect.get('description', 'No description'))}\n"
                if defect.get('location'):
                    result += f"   - Location: {defect['location']}\n"
                result += "\n"
            
            if len(integrity_analysis['defects']) > 10:
                result += f"*...and {len(integrity_analysis['defects']) - 10} more defects*\n\n"
        else:
            result += "### ✅ No structural defects detected\n\n"
        
        # Warnings
        if integrity_analysis['warnings']:
            result += "### ⚠️ Warnings\n\n"
            for i, warning in enumerate(integrity_analysis['warnings'][:5], 1):
                result += f"{i}. {warning}\n"
            if len(integrity_analysis['warnings']) > 5:
                result += f"\n*...and {len(integrity_analysis['warnings']) - 5} more warnings*\n"
            result += "\n"
        
        # Recommendations
        if integrity_analysis['recommendations']:
            result += "### 💡 Recommendations\n\n"
            for i, rec in enumerate(integrity_analysis['recommendations'][:5], 1):
                result += f"{i}. {rec}\n"
            if len(integrity_analysis['recommendations']) > 5:
                result += f"\n*...and {len(integrity_analysis['recommendations']) - 5} more recommendations*\n"
            result += "\n"
        
        # Structural metrics
        metrics = integrity_analysis.get('structural_metrics', {})
        if metrics:
            result += "### 📊 Structural Metrics\n\n"
            if metrics.get('average_column_spacing'):
                result += f"- **Average Column Spacing**: {metrics['average_column_spacing']:.2f}m\n"
            if metrics.get('max_beam_span'):
                result += f"- **Maximum Beam Span**: {metrics['max_beam_span']:.2f}m\n"
            if metrics.get('wall_continuity_score'):
                result += f"- **Wall Continuity Score**: {metrics['wall_continuity_score']:.1f}%\n"
            if metrics.get('geometry_quality_score'):
                result += f"- **Geometry Quality Score**: {metrics['geometry_quality_score']:.1f}%\n"
            result += "\n"
        
        # Add dimensions info
        if parsed_data.get('dimensions'):
            result += f"""### Dimensions
- **Total Dimensions**: {len(parsed_data['dimensions'])}

"""
        
        # Add bounding box
        bbox = parsed_data.get('bounding_box', {})
        if bbox:
            result += f"""### Drawing Extents
- **Min**: ({bbox['min'][0]:.2f}, {bbox['min'][1]:.2f})
- **Max**: ({bbox['max'][0]:.2f}, {bbox['max'][1]:.2f})
- **Width**: {bbox['width']:.2f}
- **Height**: {bbox['height']:.2f}

"""
        
        # Save analysis to JSON (include integrity analysis)
        output_file = Path('data/outputs/dwg_analysis.json')
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump({
                'parsed_data': parsed_data,
                'structural_analysis': structural_analysis,
                'integrity_analysis': integrity_analysis
            }, f, indent=2, default=str)
        
        result += f"""---
✅ **Analysis complete!**

Detailed data saved to: `{output_file}`
"""
        
        logger.info("DWG analysis complete")
        return result
    
    except Exception as e:
        logger.error(f"DWG analysis error: {e}")
        import traceback
        return f"""❌ **Error processing DWG/DXF file**

**Error**: {str(e)}

**Details**:
```
{traceback.format_exc()}
```

**Tips**:
- Ensure the file is a valid DXF or DWG format
- Check if the file is corrupted
- Try exporting as DXF R12 or DXF 2018 format
"""


def create_ui():
    """Create Gradio UI"""
    
    # Custom CSS for full-width desktop layout
    css = """
    .gradio-container {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        max-width: 100% !important;
        padding: 20px !important;
    }
    
    /* Full width on desktop (>768px) */
    @media (min-width: 768px) {
        .gradio-container {
            max-width: 100% !important;
        }
        .contain {
            max-width: 100% !important;
        }
    }
    
    /* Centered layout on mobile */
    @media (max-width: 767px) {
        .gradio-container {
            max-width: 100%;
        }
    }
    
    footer {visibility: hidden}
    
    /* Better image preview */
    .image-container img {
        max-height: 600px;
        object-fit: contain;
    }
    """
    
    with gr.Blocks(css=css, theme=gr.themes.Soft(), title="Building Defect Detection POC") as demo:
        
        gr.Markdown("""
        # 🏗️ Building Defect Detection POC
        ### Construction Analysis System with AI
        
        **Features:** OCR, DWG/DXF Analysis, Crack Detection, Defect Analysis, LM Studio Integration (FREE Local AI)
        """)
        
        with gr.Tabs():
            
            # Tab 1: Complete Analysis
            with gr.Tab("🔍 Complete Analysis"):
                gr.Markdown("""
                ### Comprehensive Defect Detection
                Upload a construction image for complete analysis including crack detection and AI interpretation.
                """)
                
                with gr.Row():
                    with gr.Column():
                        input_image_analysis = gr.Image(label="Upload Construction Image", type="numpy")
                        use_llm_checkbox = gr.Checkbox(label="Use LM Studio for AI Analysis (FREE)", value=True)
                        analyze_btn = gr.Button("🔍 Run Complete Analysis", variant="primary", size="lg")
                    
                    with gr.Column():
                        output_image_analysis = gr.Image(label="Analysis Result")
                        output_text_analysis = gr.Markdown(label="Analysis Report")
                
                analyze_btn.click(
                    fn=run_complete_defect_analysis,
                    inputs=[input_image_analysis, use_llm_checkbox],
                    outputs=[output_image_analysis, output_text_analysis]
                )
                
                gr.Examples(
                    examples=[],
                    inputs=input_image_analysis,
                    label="Example Images (add your own to data/raw/)"
                )
            
            # Tab 2: OCR
            with gr.Tab("📄 OCR Text Extraction"):
                gr.Markdown("""
                ### Extract Text from Blueprints & Documents
                Upload blueprints, technical drawings, or documents to extract text.
                """)
                
                with gr.Row():
                    with gr.Column():
                        input_image_ocr = gr.Image(label="Upload Document/Blueprint", type="numpy")
                        ocr_btn = gr.Button("📄 Extract Text", variant="primary", size="lg")
                    
                    with gr.Column():
                        output_text_ocr = gr.Markdown(label="Extracted Text")
                
                ocr_btn.click(
                    fn=run_ocr_analysis,
                    inputs=input_image_ocr,
                    outputs=output_text_ocr
                )
            
            # Tab 3: DWG/DXF Analysis
            with gr.Tab("📐 DWG/DXF Analysis"):
                gr.Markdown("""
                ### Analyze CAD Drawings
                Upload DWG or DXF files to extract structural elements, layers, and geometry information.
                
                **Supported Formats:**
                - DXF (all versions)
                - DWG (requires conversion to DXF)
                
                **Extracted Information:**
                - Layer structure and properties
                - Structural elements (walls, columns, beams)
                - Geometry entities (lines, circles, arcs, polylines)
                - Text annotations and dimensions
                - Drawing metadata and extents
                """)
                
                with gr.Row():
                    with gr.Column():
                        input_dwg_file = gr.File(
                            label="Upload DWG/DXF File",
                            file_types=[".dxf", ".dwg"],
                            type="filepath"
                        )
                        dwg_btn = gr.Button("📐 Analyze Drawing", variant="primary", size="lg")
                    
                    with gr.Column():
                        output_dwg_analysis = gr.Markdown(label="Analysis Results")
                
                dwg_btn.click(
                    fn=run_dwg_analysis,
                    inputs=input_dwg_file,
                    outputs=output_dwg_analysis
                )
                
                gr.Markdown("""
                ### 💡 Tips for Best Results
                
                **File Preparation:**
                - Export as DXF format for maximum compatibility
                - Use DXF R12 or DXF 2018 for best results
                - Ensure layers are properly named (e.g., "WALLS", "COLUMNS", "STRUCT")
                
                **Structural Layer Naming:**
                - Include keywords: wall, column, beam, slab, foundation, struct
                - Example good names: "A-WALL", "S-COLUMN", "STRUCT-BEAM"
                
                **Common Issues:**
                - DWG files may require conversion to DXF
                - Very large files may take longer to process
                - Corrupted files will show error messages
                """)
            
            # Tab 4: Crack Detection
            with gr.Tab("🔨 Crack Detection"):
                gr.Markdown("""
                ### Detect Cracks in Concrete
                Upload concrete/wall images to detect and analyze cracks.
                """)
                
                with gr.Row():
                    with gr.Column():
                        input_image_crack = gr.Image(label="Upload Concrete Image", type="numpy")
                        crack_btn = gr.Button("🔨 Detect Cracks", variant="primary", size="lg")
                    
                    with gr.Column():
                        output_image_crack = gr.Image(label="Crack Detection Result")
                        output_text_crack = gr.Markdown(label="Detection Report")
                
                crack_btn.click(
                    fn=run_crack_detection_analysis,
                    inputs=input_image_crack,
                    outputs=[output_image_crack, output_text_crack]
                )
            
            # Tab 5: Report Generation
            with gr.Tab("📊 Inspection Report"):
                gr.Markdown("""
                ### Generate Professional Inspection Report
                Use LM Studio (FREE local AI) to generate comprehensive inspection reports.
                """)
                
                with gr.Row():
                    with gr.Column():
                        findings_input = gr.Textbox(
                            label="Inspection Findings",
                            placeholder="Enter findings or use sample data...",
                            lines=5
                        )
                        use_sample_checkbox = gr.Checkbox(label="Use Sample Data", value=True)
                        report_btn = gr.Button("📊 Generate Report", variant="primary", size="lg")
                    
                    with gr.Column():
                        output_report = gr.Markdown(label="Generated Report")
                
                report_btn.click(
                    fn=generate_inspection_report_gui,
                    inputs=[findings_input, use_sample_checkbox],
                    outputs=output_report
                )
            
            # Tab 6: LM Studio Test
            with gr.Tab("⚙️ Settings & Test"):
                gr.Markdown("""
                ### LM Studio Connection Test
                Test your LM Studio connection for FREE local AI analysis.
                """)
                
                test_btn = gr.Button("🔌 Test LM Studio Connection", variant="primary")
                output_test = gr.Markdown()
                
                test_btn.click(
                    fn=test_lmstudio_connection,
                    outputs=output_test
                )
                
                gr.Markdown("""
                ---
                ### 💡 Quick Start Guide
                
                **1. LM Studio Setup (FREE Local AI):**
                - Download: https://lmstudio.ai/
                - Load a model (text or vision model)
                - Start local server
                - Default: http://localhost:1234/v1
                
                **2. Upload Files:**
                - Construction photos (JPG, PNG)
                - DWG/DXF CAD drawings
                - Blueprints/documents
                - Concrete/wall images
                
                **3. Features:**
                - ✅ OCR text extraction
                - ✅ DWG/DXF analysis (structural elements, layers)
                - ✅ Crack detection
                - ✅ AI defect analysis (with LM Studio)
                - ✅ Professional report generation
                
                **4. Output:**
                - All results saved to `data/outputs/`
                - Visualizations and reports
                - JSON data for further processing
                
                ---
                ### 📚 Documentation
                - [Setup Guide](docs/SETUP_GUIDE.md)
                - [LM Studio Setup](docs/LMSTUDIO_SETUP.md)
                - [OCR Guide](docs/OCR_IMPLEMENTATION.md)
                - [Defect Detection](docs/DEFECT_DETECTION.md)
                """)
        
        gr.Markdown("""
        ---
        **Building Defect Detection POC** | Powered by PaddleOCR, OpenCV, YOLO11, and LM Studio (Qwen2-VL 72B)
        """)
    
    return demo


def main():
    """Main entry point"""
    logger.info("Starting Building Defect Detection GUI")
    
    # Initialize models
    initialize_models()
    
    # Create and launch UI
    demo = create_ui()
    
    logger.info("Launching web interface...")
    demo.launch(
        server_name="0.0.0.0",  # Allow external connections
        server_port=7860,
        share=False,  # Set to True to create public link
        inbrowser=True  # Auto-open browser
    )


if __name__ == "__main__":
    main()
