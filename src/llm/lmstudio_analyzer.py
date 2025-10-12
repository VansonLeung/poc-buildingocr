"""LM Studio local LLM analyzer"""

import base64
from typing import Dict, List, Optional, Union
from pathlib import Path
import requests
from ..utils.logger import logger
from ..config import settings


class LMStudioAnalyzer:
    """
    LM Studio local LLM analyzer for construction defect interpretation
    
    LM Studio provides an OpenAI-compatible API for local models.
    This allows you to run models like:
    - LLaVA (vision models)
    - Llama 3.2 Vision
    - Qwen2-VL
    - Other multimodal models
    
    Default endpoint: http://localhost:1234/v1
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: int = 120
    ):
        """
        Initialize LM Studio analyzer
        
        Args:
            base_url: LM Studio server URL (default: http://localhost:1234/v1)
            model_name: Model name to use (auto-detected if None)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url or settings.lm_studio_base_url or "http://localhost:1234/v1"
        self.model_name = model_name or settings.lm_studio_model or None
        self.timeout = timeout
        
        logger.info(f"Initialized LM Studio Analyzer at {self.base_url}")
        
        # Auto-detect available model if not specified
        if not self.model_name:
            self.model_name = self._get_available_model()
    
    def _get_available_model(self) -> str:
        """Get the currently loaded model from LM Studio"""
        try:
            response = requests.get(
                f"{self.base_url}/models",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("data") and len(data["data"]) > 0:
                    model_id = data["data"][0]["id"]
                    logger.info(f"Auto-detected model: {model_id}")
                    return model_id
            
            logger.warning("No model loaded in LM Studio, using default")
            return "local-model"
            
        except Exception as e:
            logger.warning(f"Could not auto-detect model: {e}")
            return "local-model"
    
    def _encode_image(self, image_path: Union[str, Path]) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def analyze_construction_image(
        self,
        image_path: Union[str, Path],
        context: Optional[str] = None,
        max_tokens: int = 1500
    ) -> Dict:
        """
        Analyze construction/defect image using local LLM
        
        Args:
            image_path: Path to the image
            context: Additional context about the image
            max_tokens: Maximum tokens in response
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing image with LM Studio: {image_path}")
        
        # Encode image to base64
        image_base64 = self._encode_image(image_path)
        
        # Create prompt
        prompt = self._create_analysis_prompt(context)
        
        # Prepare request payload (OpenAI-compatible)
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        
        try:
            # Call LM Studio API
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            data = response.json()
            
            # Extract analysis
            analysis = data["choices"][0]["message"]["content"]
            
            result = {
                "image_path": str(image_path),
                "analysis": analysis,
                "model": self.model_name,
                "usage": data.get("usage", {})
            }
            
            logger.info("Analysis complete")
            return result
            
        except requests.exceptions.ConnectionError:
            error_msg = (
                f"Could not connect to LM Studio at {self.base_url}. "
                "Make sure LM Studio is running with a model loaded."
            )
            logger.error(error_msg)
            raise ConnectionError(error_msg)
            
        except requests.exceptions.Timeout:
            error_msg = f"Request timed out after {self.timeout} seconds"
            logger.error(error_msg)
            raise TimeoutError(error_msg)
            
        except Exception as e:
            logger.error(f"LM Studio API error: {e}")
            raise
    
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

Format your response as structured text with clear sections."""
        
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
            # Limit OCR text length
            ocr_preview = ocr_text[:500] + "..." if len(ocr_text) > 500 else ocr_text
            context += f"\n\nExtracted text from drawing:\n{ocr_preview}"
        
        context += """

Please provide:
1. Type of drawing (floor plan, elevation, section, detail, etc.)
2. Key structural elements identified
3. Important dimensions and measurements
4. Notable annotations or notes
5. Construction specifications
6. Potential issues or concerns

Format your response with clear sections."""
        
        return self.analyze_construction_image(image_path, context)
    
    def generate_inspection_report(
        self,
        findings: List[Dict],
        building_info: Optional[Dict] = None
    ) -> str:
        """
        Generate comprehensive inspection report (text-only)
        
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
            info_text = "\n".join([f"{k}: {v}" for k, v in building_info.items()])
            prompt += f"\n\nBuilding Information:\n{info_text}"
        
        prompt += """

The report should include:
1. Executive Summary
2. Inspection Details
3. Findings and Observations
4. Risk Assessment
5. Recommendations
6. Conclusion

Use professional language suitable for construction industry stakeholders."""
        
        # Text-only request (no image)
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert construction engineer and building inspector."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            data = response.json()
            
            report = data["choices"][0]["message"]["content"]
            logger.info("Report generated")
            
            return report
            
        except Exception as e:
            logger.error(f"Failed to generate report: {e}")
            raise
    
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
    
    def check_connection(self) -> bool:
        """
        Check if LM Studio is running and accessible
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = requests.get(
                f"{self.base_url}/models",
                timeout=5
            )
            
            if response.status_code == 200:
                logger.info("✓ LM Studio connection successful")
                return True
            else:
                logger.warning(f"LM Studio returned status {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.error("✗ Cannot connect to LM Studio. Is it running?")
            return False
        except Exception as e:
            logger.error(f"Connection check failed: {e}")
            return False
