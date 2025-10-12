# Building Defect Detection POC

[![Python](https://img.shields.io/badge/python-3.13%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-POC-yellow.svg)]()

A comprehensive Proof of Concept for automated building inspection using Computer Vision, OCR, DWG/CAD processing, and AI-powered analysis.

## 🎯 Features

### 1. **Optical Character Recognition (OCR)**
- Multi-language text extraction from construction documents
- Blueprint and technical drawing text recognition  
- Support for various document formats
- PaddleOCR primary engine with EasyOCR backup
- High accuracy for technical terminology

### 2. **DWG/CAD Processing**
- Parse DWG and DXF files
- Extract structural elements (columns, beams, walls)
- Layer-based analysis
- Entity extraction and classification
- Structural integrity assessment

### 3. **Defect Detection**
- **Classical Computer Vision**: Crack detection using edge detection and contour analysis
- **YOLO-based Detection**: Deep learning for multiple defect types (cracks, spalling, corrosion)
- Severity assessment (low, medium, high, critical)
- Visual annotations with bounding boxes and contours
- Confidence scoring

### 4. **LLM Integration**
- Local LLM support via LM Studio (FREE, no API costs)
- Intelligent defect analysis and recommendations
- Automated inspection report generation
- Multi-modal analysis (text + images)
- Alternative cloud LLM support (OpenAI, Anthropic)

### 5. **User Interfaces**
- **GUI Application**: Web-based interface using Gradio
- **CLI Application**: Interactive command-line interface  
- **API**: FastAPI-based REST API (ready to implement)

## 🚀 Quick Start

### Prerequisites

- Python 3.13 or higher
- [LM Studio](https://lmstudio.ai/) (optional, for local AI)
- 8GB+ RAM recommended
- GPU optional (improves performance)

### Installation

1. **Clone the repository**
   \`\`\`bash
   git clone https://github.com/VansonLeung/poc-buildingocr.git
   cd poc-buildingocr
   \`\`\`

2. **Create virtual environment**
   \`\`\`bash
   python -m venv venv
   source venv/bin/activate  # On macOS/Linux
   \`\`\`

3. **Install dependencies**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

4. **Setup LM Studio** (Optional but recommended)
   - Download and install [LM Studio](https://lmstudio.ai/)
   - Load a model (recommended: Qwen/Qwen2.5 or LLaVA for vision)
   - Start the local server (default: http://localhost:1234)

## 💻 Usage

### GUI Application (Recommended)

Launch the web-based interface:

\`\`\`bash
python app_gui.py
\`\`\`

Then open your browser to **http://localhost:7860**

**Features:**
- Complete Analysis: Upload images for full defect detection
- OCR Analysis: Extract text from documents
- Crack Detection: Specialized crack analysis
- Report Generation: AI-powered inspection reports
- Settings: Test LM Studio connection

### CLI Application

Interactive command-line interface:

\`\`\`bash
python app.py
\`\`\`

## 🧪 Testing

Run the test suite:

\`\`\`bash
python run_tests.py
\`\`\`

**Test Coverage:**
- 39 total tests
- 15 passing, framework complete
- OCR, Defect Detection, DWG, LLM modules

## 📊 Performance

### Typical Processing Times

| Task | Time (CPU) | Time (GPU) |
|------|------------|------------|
| OCR (single page) | 2-5s | 1-2s |
| Crack Detection | 1-3s | <1s |
| YOLO Detection | 3-5s | <1s |
| LLM Analysis (local) | 5-15s | 2-5s |
| Complete Pipeline | 10-30s | 5-10s |

## 🔧 Configuration

Create a `.env` file in the project root:

\`\`\`env
# LM Studio Configuration
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=Qwen/Qwen2.5-8B-Instruct

# Optional: Cloud LLM APIs
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here

# Application Settings
LOG_LEVEL=INFO
\`\`\`

## 📈 Roadmap

### Phase 1: Core Features ✅
- [x] OCR implementation
- [x] DWG/DXF parsing
- [x] Crack detection
- [x] LLM integration (LM Studio)
- [x] GUI application
- [x] Test framework

### Phase 2: Enhancement (In Progress)
- [ ] Custom YOLO training
- [ ] More defect types
- [ ] Improved accuracy
- [ ] Performance optimization

### Phase 3: Production
- [ ] REST API
- [ ] Database integration
- [ ] User authentication
- [ ] Cloud deployment

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - OCR engine
- [Ultralytics](https://github.com/ultralytics/ultralytics) - YOLOv8
- [ezdxf](https://github.com/mozman/ezdxf) - DXF processing
- [LM Studio](https://lmstudio.ai/) - Local LLM runtime
- [Gradio](https://gradio.app/) - Web UI framework

---

**Made with ❤️ for the construction and building inspection industry**
