"""OpenAI GPT-4 Vision integration for defect analysis"""

import base64
from typing import Dict, List, Optional, Union
from pathlib import Path
import numpy as np
import cv2
from openai import OpenAI
from ..utils.logger import logger
from ..config import settings


class OpenAIAnalyzer:
    """
    OpenAI GPT-4 Vision analyzer for construction defect interpretation
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI analyzer
        
        Args:
            api_key: OpenAI API key (uses environment variable if not provided)
        """
        api_key = api_key or settings.openai_api_key
        if not api_key:
            raise ValueError("OpenAI API key not provided")
        
        self.client = OpenAI(api_key=api_key)
        logger.info("Initialized OpenAI Analyzer")
    
    def analyze_construction_image(
        self,
        image_path: Union[str, Path],
        context: Optional[str] = None
    ) -> Dict:
        """
        Analyze construction/defect image using GPT-4 Vision
        
        Args:
            image_path: Path to the image
            context: Additional context about the image
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing image with GPT-4 Vision: {image_path}")
        
        # Encode image to base64
        image_base64 = self._encode_image(image_path)
        
        # Create prompt
        prompt = self._create_analysis_prompt(context)
        
        # Call GPT-4 Vision
        response = self.client.chat.completions.create(
            model="gpt-4o",  # or gpt-4-vision-preview
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1500
        )
        
        analysis = response.choices[0].message.content
        
        result = {
            "image_path": str(image_path),
            "analysis": analysis,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }
        
        logger.info("Analysis complete")
        return result
    
    def analyze_defects(
        self,
        image_path: Union[str, Path],
        detected_defects: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Detailed defect analysis
        
        Args:
            image_path: Path to image
            detected_defects: Pre-detected defects from CV models
            
        Returns:
            Detailed defect analysis
        """
        context = "Analyze this construction/building image for defects."
        
        if detected_defects:
            defect_types = [d.get("class", "unknown") for d in detected_defects]
            context += f"\n\nPre-detected defects: {', '.join(set(defect_types))}"
        
        context += """

Please provide:
1. Detailed description of visible defects
2. Severity assessment (low, medium, high, critical)
3. Potential causes
4. Recommended actions
5. Safety concerns
6. Estimated repair urgency

Format your response as structured JSON."""
        
        return self.analyze_construction_image(image_path, context)
    
    def interpret_blueprint(
        self,
        image_path: Union[str, Path],
        ocr_text: Optional[str] = None
    ) -> Dict:
        """
        Interpret construction blueprint/drawing
        
        Args:
            image_path: Path to blueprint image
            ocr_text: OCR extracted text (if available)
            
        Returns:
            Blueprint interpretation
        """
        context = "Analyze this construction blueprint/technical drawing."
        
        if ocr_text:
            context += f"\n\nExtracted text from drawing:\n{ocr_text[:500]}"
        
        context += """

Please provide:
1. Type of drawing (floor plan, elevation, section, detail, etc.)
2. Key structural elements identified
3. Important dimensions and measurements
4. Notable annotations or notes
5. Construction specifications
6. Potential issues or concerns

Format your response as structured JSON."""
        
        return self.analyze_construction_image(image_path, context)
    
    def generate_inspection_report(
        self,
        findings: List[Dict],
        building_info: Optional[Dict] = None
    ) -> str:
        """
        Generate comprehensive inspection report
        
        Args:
            findings: List of inspection findings
            building_info: Building/project information
            
        Returns:
            Generated report text
        """
        logger.info("Generating inspection report")
        
        # Create summary of findings
        findings_summary = "\n".join([
            f"- {f.get('type', 'defect')}: {f.get('description', 'N/A')} "
            f"(Severity: {f.get('severity', 'unknown')})"
            for f in findings
        ])
        
        prompt = f"""Generate a professional construction inspection report based on the following findings:

{findings_summary}
"""
        
        if building_info:
            prompt += f"\n\nBuilding Information:\n{building_info}"
        
        prompt += """

The report should include:
1. Executive Summary
2. Inspection Details
3. Findings and Observations
4. Risk Assessment
5. Recommendations
6. Conclusion

Use professional language suitable for construction industry stakeholders."""
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert construction engineer and building inspector."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=2000
        )
        
        report = response.choices[0].message.content
        logger.info("Report generated")
        
        return report
    
    def _encode_image(self, image_path: Union[str, Path]) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def _create_analysis_prompt(self, context: Optional[str] = None) -> str:
        """Create analysis prompt"""
        base_prompt = """You are an expert construction engineer and building inspector with extensive experience in:
- Structural analysis and defect identification
- Building materials and construction methods
- Safety assessment and risk evaluation
- Building codes and standards

Analyze this image carefully and provide detailed professional insights."""
        
        if context:
            base_prompt += f"\n\n{context}"
        
        return base_prompt
