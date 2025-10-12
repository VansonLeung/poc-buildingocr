"""Example: Using LM Studio for local LLM inference"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.llm import LMStudioAnalyzer, DefectAnalyzer
from src.utils.logger import logger


def example_lm_studio_connection():
    """Example: Check LM Studio connection"""
    print("\n" + "="*50)
    print("EXAMPLE 1: Check LM Studio Connection")
    print("="*50)
    
    analyzer = LMStudioAnalyzer()
    
    if analyzer.check_connection():
        print("\n✓ LM Studio is running and accessible!")
        print(f"  Endpoint: {analyzer.base_url}")
        print(f"  Model: {analyzer.model_name}")
    else:
        print("\n✗ Cannot connect to LM Studio")
        print("\nTo start LM Studio:")
        print("1. Open LM Studio application")
        print("2. Load a vision model (e.g., LLaVA, Llama 3.2 Vision)")
        print("3. Go to 'Local Server' tab")
        print("4. Click 'Start Server'")
        print("5. Default endpoint: http://localhost:1234/v1")


def example_analyze_image():
    """Example: Analyze construction image with LM Studio"""
    print("\n" + "="*50)
    print("EXAMPLE 2: Analyze Construction Image")
    print("="*50)
    
    print("\nUsage:")
    print("""
from src.llm import LMStudioAnalyzer

# Initialize analyzer
analyzer = LMStudioAnalyzer()

# Check connection first
if not analyzer.check_connection():
    print("LM Studio not running!")
    exit(1)

# Analyze image
result = analyzer.analyze_construction_image(
    'path/to/construction_photo.jpg',
    context='Analyze for defects and safety issues'
)

print(result['analysis'])
""")


def example_defect_analysis():
    """Example: Complete defect analysis with LM Studio"""
    print("\n" + "="*50)
    print("EXAMPLE 3: Complete Defect Analysis Pipeline")
    print("="*50)
    
    print("\nUsage with LM Studio:")
    print("""
from src.llm import DefectAnalyzer

# Initialize with LM Studio (default)
analyzer = DefectAnalyzer(
    yolo_model_path='models/yolo/best.pt',
    use_llm=True,
    llm_provider='lmstudio'  # Use local LLM
)

# Complete analysis
result = analyzer.analyze_complete(
    'building_inspection.jpg',
    use_crack_detection=True,
    use_yolo=True
)

# Results
print(f"Risk Level: {result['summary']['risk_level']}")
print(f"Total Defects: {result['summary']['total_defects']}")

# LM Studio analysis (free, local, private!)
if 'llm_analysis' in result:
    print(f"\\nLocal LLM Analysis:\\n{result['llm_analysis']['analysis']}")
""")


def example_compare_providers():
    """Example: Compare different LLM providers"""
    print("\n" + "="*50)
    print("EXAMPLE 4: LLM Provider Comparison")
    print("="*50)
    
    print("\n| Provider | Cost | Privacy | Speed | Quality |")
    print("|----------|------|---------|-------|---------|")
    print("| **LM Studio** | FREE | 100% Private | Medium | Good |")
    print("| OpenAI GPT-4 | ~$0.01-0.03/img | Cloud | Fast | Excellent |")
    print("| Anthropic Claude | ~$0.01-0.03/img | Cloud | Fast | Excellent |")
    
    print("\n**Recommended LM Studio Models:**")
    print("- LLaVA 1.6 (7B/13B/34B) - Best balance")
    print("- Llama 3.2 Vision (11B/90B) - Latest from Meta")
    print("- Qwen2-VL (2B/7B) - Fast, efficient")
    print("- BakLLaVA - Good for general vision tasks")


def example_setup_lm_studio():
    """Example: Setup instructions"""
    print("\n" + "="*50)
    print("EXAMPLE 5: LM Studio Setup Guide")
    print("="*50)
    
    print("""
📦 **Step-by-Step Setup:**

1. **Download LM Studio**
   - Visit: https://lmstudio.ai/
   - Download for macOS/Windows/Linux
   - Install the application

2. **Download a Vision Model**
   - Open LM Studio
   - Click "Search" tab
   - Search for "llava" or "vision"
   - Recommended: "llava-v1.6-vicuna-13b" or "llava-v1.6-34b"
   - Click download

3. **Load the Model**
   - Go to "Chat" tab
   - Select your downloaded model
   - Wait for it to load (may take 1-2 minutes)

4. **Start Local Server**
   - Click "Local Server" tab (left sidebar)
   - Click "Start Server"
   - Default: http://localhost:1234/v1
   - Leave this running while using the POC

5. **Test Connection**
   Run: python examples_lmstudio.py
   
6. **Use in Your Code**
   from src.llm import LMStudioAnalyzer
   analyzer = LMStudioAnalyzer()
   analyzer.check_connection()

✅ **Benefits:**
- ✓ 100% Free
- ✓ No API keys needed
- ✓ Complete privacy (data stays local)
- ✓ No internet required
- ✓ Unlimited usage

⚠️  **Requirements:**
- RAM: 16GB+ recommended
- Storage: 5-20GB per model
- GPU: Optional but faster (CUDA/Metal)
""")


def example_troubleshooting():
    """Example: Common issues and solutions"""
    print("\n" + "="*50)
    print("EXAMPLE 6: Troubleshooting")
    print("="*50)
    
    print("""
🔧 **Common Issues:**

❌ "Cannot connect to LM Studio"
   → Solution: Make sure LM Studio app is running
   → Solution: Check "Local Server" tab shows "Server Running"
   → Solution: Verify endpoint is http://localhost:1234/v1

❌ "Model not found"
   → Solution: Load a model in LM Studio first
   → Solution: Go to Chat tab and select a model
   → Solution: Wait for model to fully load

❌ "Request timed out"
   → Solution: First inference is slow (model warmup)
   → Solution: Reduce max_tokens parameter
   → Solution: Use smaller model (7B instead of 34B)

❌ "Out of memory"
   → Solution: Use smaller model (e.g., LLaVA 7B)
   → Solution: Close other applications
   → Solution: Enable GPU offloading in LM Studio settings

❌ "Poor analysis quality"
   → Solution: Try different vision models
   → Solution: Provide more detailed prompts
   → Solution: Use larger models if RAM permits

🎯 **Testing:**

from src.llm import LMStudioAnalyzer

analyzer = LMStudioAnalyzer()

# Test 1: Check connection
print("Testing connection...")
if analyzer.check_connection():
    print("✓ Connection OK")
else:
    print("✗ Connection failed")
    exit(1)

# Test 2: Check model
print(f"Loaded model: {analyzer.model_name}")

# Test 3: Simple analysis (without image)
print("Testing text generation...")
report = analyzer.generate_inspection_report(
    findings=[{'type': 'crack', 'severity': 'medium'}]
)
print("✓ Text generation works")
""")


def main():
    """Run all examples"""
    print("\n" + "="*80)
    print(" " * 20 + "LM STUDIO INTEGRATION EXAMPLES")
    print(" " * 25 + "Local LLM Usage")
    print("="*80)
    
    logger.info("Running LM Studio examples")
    
    example_lm_studio_connection()
    example_analyze_image()
    example_defect_analysis()
    example_compare_providers()
    example_setup_lm_studio()
    example_troubleshooting()
    
    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("""
1. Download LM Studio: https://lmstudio.ai/
2. Install and download a vision model
3. Start the local server
4. Run: python examples_lmstudio.py to test
5. Use in your code with LMStudioAnalyzer

**Advantages of LM Studio:**
- ✓ FREE - No API costs
- ✓ PRIVATE - Data never leaves your machine
- ✓ OFFLINE - No internet needed after model download
- ✓ FAST - Once loaded, inference is quick
- ✓ UNLIMITED - No rate limits or usage caps

For detailed documentation, see: docs/LMSTUDIO_SETUP.md
""")
    
    print("="*80)
    logger.info("Examples complete")


if __name__ == "__main__":
    main()
