# LLM Integration Guide

## Overview

This guide explains how to integrate Large Language Models (LLMs) for intelligent analysis of construction defects, blueprints, and inspection reports.

## Supported LLMs

- **OpenAI GPT-4o / GPT-4 Vision**: Best for image analysis
- **Anthropic Claude 3.5 Sonnet**: Excellent reasoning capabilities
- **Azure OpenAI**: Enterprise-grade deployment

## Implementation

### 1. Basic Image Analysis

```python
from src.llm import OpenAIAnalyzer

# Initialize analyzer
analyzer = OpenAIAnalyzer(api_key="your-api-key")

# Analyze construction image
result = analyzer.analyze_construction_image(
    "construction_site.jpg",
    context="Analyze for safety hazards and defects"
)

print(result['analysis'])
print(f"Tokens used: {result['usage']['total_tokens']}")
```

### 2. Defect Analysis

```python
from src.llm import OpenAIAnalyzer

analyzer = OpenAIAnalyzer()

# Analyze with pre-detected defects
detected_defects = [
    {'class': 'crack', 'confidence': 0.85, 'bbox': [100, 200, 150, 250]},
    {'class': 'spalling', 'confidence': 0.75, 'bbox': [300, 400, 350, 450]}
]

result = analyzer.analyze_defects(
    "concrete_wall.jpg",
    detected_defects=detected_defects
)

print(result['analysis'])
```

### 3. Blueprint Interpretation

```python
from src.llm import OpenAIAnalyzer
from src.ocr import PaddleOCRProcessor

# Extract text from blueprint
ocr = PaddleOCRProcessor()
ocr_text = ocr.extract_full_text("floor_plan.jpg")

# Interpret with LLM
analyzer = OpenAIAnalyzer()
result = analyzer.interpret_blueprint(
    "floor_plan.jpg",
    ocr_text=ocr_text
)

print(result['analysis'])
```

### 4. Generate Inspection Report

```python
from src.llm import OpenAIAnalyzer

analyzer = OpenAIAnalyzer()

# Inspection findings
findings = [
    {
        'type': 'crack',
        'description': 'Vertical crack in load-bearing wall',
        'severity': 'critical',
        'location': 'North wall, 2nd floor'
    },
    {
        'type': 'water damage',
        'description': 'Water stains on ceiling',
        'severity': 'medium',
        'location': 'Room 201'
    }
]

building_info = {
    'address': '123 Main St',
    'type': 'Residential',
    'year_built': '1995'
}

# Generate report
report = analyzer.generate_inspection_report(
    findings=findings,
    building_info=building_info
)

print(report)

# Save report
with open('inspection_report.md', 'w') as f:
    f.write(report)
```

### 5. Complete Defect Analysis Pipeline

```python
from src.llm import DefectAnalyzer

# Initialize with all components
analyzer = DefectAnalyzer(
    yolo_model_path="models/yolo/best.pt",
    use_llm=True,
    llm_api_key="your-api-key"
)

# Complete analysis
result = analyzer.analyze_complete(
    "building_facade.jpg",
    use_crack_detection=True,
    use_yolo=True
)

# Access results
print(f"Total defects: {result['summary']['total_defects']}")
print(f"Risk level: {result['summary']['risk_level']}")

# LLM analysis
if 'llm_analysis' in result:
    print("\nLLM Analysis:")
    print(result['llm_analysis']['analysis'])

# Combined detections
for defect in result['combined_defects']:
    print(f"  {defect['type']} ({defect['source']}): {defect['severity']}")
```

## Best Practices

### 1. API Key Management

```python
# Use environment variables
import os
from dotenv import load_dotenv

load_dotenv()

analyzer = OpenAIAnalyzer(
    api_key=os.getenv('OPENAI_API_KEY')
)
```

### 2. Cost Optimization

```python
# Use GPT-4o-mini for simpler tasks
from openai import OpenAI

client = OpenAI()

# Cheaper model for simple classification
response = client.chat.completions.create(
    model="gpt-4o-mini",  # More cost-effective
    messages=[
        {"role": "user", "content": "Classify defect severity: minor crack"}
    ],
    max_tokens=50
)
```

### 3. Structured Outputs

```python
import json

def analyze_with_json_output(analyzer, image_path):
    """Get structured JSON response"""
    context = """
Analyze this construction image and respond in JSON format:
{
  "defects": [
    {
      "type": "string",
      "severity": "low|medium|high|critical",
      "description": "string",
      "location": "string"
    }
  ],
  "overall_risk": "string",
  "recommendations": ["string"]
}
"""
    result = analyzer.analyze_construction_image(image_path, context)
    
    # Extract JSON from response
    try:
        # Parse JSON from response
        analysis_text = result['analysis']
        # Extract JSON (assuming LLM returns JSON code block)
        json_str = analysis_text.split('```json')[1].split('```')[0]
        return json.loads(json_str)
    except:
        return {"error": "Failed to parse JSON", "raw": result['analysis']}
```

### 4. Error Handling

```python
from src.llm import OpenAIAnalyzer

def safe_analysis(image_path, max_retries=3):
    analyzer = OpenAIAnalyzer()
    
    for attempt in range(max_retries):
        try:
            result = analyzer.analyze_construction_image(image_path)
            return result
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt == max_retries - 1:
                return {"error": str(e)}
            time.sleep(2 ** attempt)  # Exponential backoff
```

## Use Cases

### Use Case 1: Automated Inspection Reporting

```python
from src.llm import DefectAnalyzer
from pathlib import Path
import json
from datetime import datetime

class AutomatedInspector:
    def __init__(self):
        self.analyzer = DefectAnalyzer(use_llm=True)
    
    def inspect_building(self, image_directory):
        """Inspect all images in directory"""
        images = list(Path(image_directory).glob("*.jpg"))
        
        all_results = []
        for img in images:
            result = self.analyzer.analyze_complete(img)
            all_results.append({
                'image': str(img),
                'analysis': result
            })
        
        # Generate comprehensive report
        report = self._generate_report(all_results)
        return report
    
    def _generate_report(self, results):
        total_defects = sum(
            r['analysis']['summary']['total_defects']
            for r in results
        )
        
        critical_images = [
            r for r in results
            if r['analysis']['summary']['risk_level'] == 'critical'
        ]
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_images': len(results),
            'total_defects': total_defects,
            'critical_images': len(critical_images),
            'details': results
        }

# Use
inspector = AutomatedInspector()
report = inspector.inspect_building("inspections/building_001")

# Save report
with open('building_inspection_report.json', 'w') as f:
    json.dump(report, f, indent=2)
```

### Use Case 2: Blueprint Understanding

```python
from src.llm import OpenAIAnalyzer
from src.ocr import PaddleOCRProcessor
from src.dwg import DWGParser

def analyze_blueprint(blueprint_path, dwg_path=None):
    """Comprehensive blueprint analysis"""
    
    # Extract text with OCR
    ocr = PaddleOCRProcessor()
    ocr_data = ocr.extract_from_blueprint(blueprint_path)
    ocr_text = "\n".join([
        item['text'] for item in ocr_data.get('labels', [])
    ])
    
    # Parse DWG if available
    dwg_info = None
    if dwg_path:
        parser = DWGParser()
        dwg_info = parser.parse_complete(dwg_path)
    
    # LLM interpretation
    analyzer = OpenAIAnalyzer()
    llm_result = analyzer.interpret_blueprint(
        blueprint_path,
        ocr_text=ocr_text
    )
    
    # Combine all information
    return {
        'ocr_extraction': ocr_data,
        'dwg_data': dwg_info,
        'llm_interpretation': llm_result['analysis']
    }

# Use
result = analyze_blueprint(
    "floor_plan.jpg",
    dwg_path="floor_plan.dxf"
)
```

### Use Case 3: Interactive Defect Q&A

```python
from openai import OpenAI

class DefectQA:
    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)
        self.conversation_history = []
    
    def analyze_image_first(self, image_path):
        """Initial analysis of image"""
        import base64
        
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode()
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Analyze this construction/defect image in detail."
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_data}"
                            }
                        }
                    ]
                }
            ]
        )
        
        analysis = response.choices[0].message.content
        self.conversation_history.append({
            "role": "assistant",
            "content": analysis
        })
        
        return analysis
    
    def ask_question(self, question):
        """Ask follow-up questions"""
        self.conversation_history.append({
            "role": "user",
            "content": question
        })
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a construction engineer expert."}
            ] + self.conversation_history
        )
        
        answer = response.choices[0].message.content
        self.conversation_history.append({
            "role": "assistant",
            "content": answer
        })
        
        return answer

# Use
qa = DefectQA(api_key="your-key")

# Initial analysis
analysis = qa.analyze_image_first("crack.jpg")
print(analysis)

# Ask questions
q1 = qa.ask_question("What is the likely cause of this crack?")
print(f"\nQ: What is the likely cause of this crack?")
print(f"A: {q1}")

q2 = qa.ask_question("What repair method would you recommend?")
print(f"\nQ: What repair method would you recommend?")
print(f"A: {q2}")
```

## Advanced Topics

### 1. Custom Prompts

```python
CUSTOM_PROMPTS = {
    'safety_assessment': """
Analyze this construction site image for safety compliance:
1. PPE (Personal Protective Equipment) usage
2. Fall protection measures
3. Scaffolding safety
4. Equipment operation safety
5. Housekeeping and site organization

Provide a safety score (1-10) and detailed observations.
""",
    
    'structural_integrity': """
Evaluate structural integrity based on visual inspection:
1. Visible cracks and their patterns
2. Spalling or concrete degradation
3. Exposed reinforcement
4. Settlement or displacement
5. Overall structural condition

Rate urgency: Low/Medium/High/Critical
"""
}

def custom_analysis(analyzer, image_path, analysis_type):
    prompt = CUSTOM_PROMPTS.get(analysis_type, "Analyze this image.")
    return analyzer.analyze_construction_image(image_path, prompt)
```

### 2. Multi-modal Analysis

```python
from src.llm import OpenAIAnalyzer

def comprehensive_building_analysis(
    photos,
    blueprints,
    previous_reports
):
    """Analyze building using multiple data sources"""
    analyzer = OpenAIAnalyzer()
    
    results = {
        'photo_analyses': [],
        'blueprint_analyses': [],
        'synthesis': None
    }
    
    # Analyze all photos
    for photo in photos:
        result = analyzer.analyze_construction_image(photo)
        results['photo_analyses'].append(result)
    
    # Analyze blueprints
    for blueprint in blueprints:
        result = analyzer.interpret_blueprint(blueprint)
        results['blueprint_analyses'].append(result)
    
    # Synthesize findings
    summary = "\n\n".join([
        r['analysis'] for r in results['photo_analyses']
    ])
    
    # Generate comprehensive report
    synthesis_prompt = f"""
Based on the following inspection findings and historical data:

CURRENT INSPECTION:
{summary}

PREVIOUS REPORTS:
{previous_reports}

Provide:
1. Comprehensive assessment
2. Trend analysis
3. Priority recommendations
4. Long-term maintenance plan
"""
    
    # Note: This is a text-only call
    # For actual implementation, you'd call the API directly
    
    return results
```

### 3. Cost Estimation

```python
def estimate_api_cost(
    num_images,
    avg_resolution=(1920, 1080),
    detail_level="high"
):
    """Estimate OpenAI API costs"""
    
    # GPT-4o Vision pricing (as of 2024)
    # high detail: $0.01 per image (varies by size)
    # low detail: $0.0025 per image
    
    cost_per_image = 0.01 if detail_level == "high" else 0.0025
    image_cost = num_images * cost_per_image
    
    # Text tokens (estimated)
    avg_output_tokens = 500
    cost_per_1k_tokens = 0.03  # Output tokens
    text_cost = (num_images * avg_output_tokens / 1000) * cost_per_1k_tokens
    
    total_cost = image_cost + text_cost
    
    return {
        'num_images': num_images,
        'image_analysis_cost': image_cost,
        'text_generation_cost': text_cost,
        'total_estimated_cost': total_cost
    }

# Example
cost = estimate_api_cost(num_images=100)
print(f"Estimated cost for 100 images: ${cost['total_estimated_cost']:.2f}")
```

## Troubleshooting

### API Rate Limits

```python
import time
from openai import RateLimitError

def analyze_with_rate_limiting(analyzer, images, delay=1.0):
    """Process images with rate limiting"""
    results = []
    
    for i, image in enumerate(images):
        try:
            result = analyzer.analyze_construction_image(image)
            results.append(result)
            
            # Delay between requests
            if i < len(images) - 1:
                time.sleep(delay)
                
        except RateLimitError:
            print(f"Rate limit hit, waiting 60 seconds...")
            time.sleep(60)
            # Retry
            result = analyzer.analyze_construction_image(image)
            results.append(result)
    
    return results
```

### Token Limits

```python
def chunk_text(text, max_length=4000):
    """Split long text into chunks"""
    words = text.split()
    chunks = []
    current_chunk = []
    current_length = 0
    
    for word in words:
        word_length = len(word) + 1
        if current_length + word_length > max_length:
            chunks.append(' '.join(current_chunk))
            current_chunk = [word]
            current_length = word_length
        else:
            current_chunk.append(word)
            current_length += word_length
    
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks
```

## Next Steps

- Experiment with different prompts
- Test on your specific use cases
- Monitor API costs
- Read [API Documentation](API_DOCS.md)
