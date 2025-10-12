"""Integrated defect analyzer combining CV and LLM"""

from typing import Dict, List, Optional, Union
from pathlib import Path
import numpy as np
from ..defect_detection import YOLODefectDetector, CrackDetector
from .openai_analyzer import OpenAIAnalyzer
from .lmstudio_analyzer import LMStudioAnalyzer
from ..utils.logger import logger


class DefectAnalyzer:
    """
    Complete defect analysis pipeline combining:
    - Computer vision detection
    - LLM-based interpretation
    - Comprehensive reporting
    """
    
    def __init__(
        self,
        yolo_model_path: Optional[str] = None,
        use_llm: bool = True,
        llm_api_key: Optional[str] = None,
        llm_provider: str = "lmstudio"
    ):
        """
        Initialize defect analyzer
        
        Args:
            yolo_model_path: Path to trained YOLO model
            use_llm: Whether to use LLM for analysis
            llm_api_key: API key for LLM service (not needed for LM Studio)
            llm_provider: LLM provider ('lmstudio', 'openai', 'claude')
        """
        logger.info("Initializing Defect Analyzer")
        
        # Initialize detectors
        self.yolo_detector = YOLODefectDetector(model_path=yolo_model_path)
        self.crack_detector = CrackDetector()
        
        # Initialize LLM analyzer if enabled
        self.use_llm = use_llm
        self.llm_analyzer = None
        self.llm_provider = llm_provider.lower()
        
        if use_llm:
            try:
                if self.llm_provider == "lmstudio":
                    logger.info("Using LM Studio (local LLM)")
                    self.llm_analyzer = LMStudioAnalyzer()
                    # Test connection
                    if not self.llm_analyzer.check_connection():
                        logger.warning("LM Studio not accessible. Make sure it's running.")
                elif self.llm_provider == "openai":
                    logger.info("Using OpenAI")
                    self.llm_analyzer = OpenAIAnalyzer(api_key=llm_api_key)
                else:
                    logger.warning(f"Unknown LLM provider: {self.llm_provider}")
                    self.use_llm = False
            except Exception as e:
                logger.warning(f"Failed to initialize LLM analyzer: {e}")
                self.use_llm = False
        
        logger.info(f"Defect Analyzer initialized with {self.llm_provider if self.use_llm else 'no'} LLM")
    
    def analyze_complete(
        self,
        image_path: Union[str, Path],
        use_crack_detection: bool = True,
        use_yolo: bool = True
    ) -> Dict:
        """
        Complete defect analysis
        
        Args:
            image_path: Path to image
            use_crack_detection: Use classical crack detection
            use_yolo: Use YOLO detection
            
        Returns:
            Complete analysis results
        """
        logger.info(f"Starting complete analysis for {image_path}")
        
        results = {
            "image_path": str(image_path),
            "detections": {}
        }
        
        # YOLO detection
        if use_yolo:
            logger.info("Running YOLO detection...")
            yolo_results = self.yolo_detector.detect(image_path)
            results["detections"]["yolo"] = yolo_results
        
        # Crack detection
        if use_crack_detection:
            logger.info("Running crack detection...")
            crack_results = self.crack_detector.detect_cracks(image_path)
            results["detections"]["cracks"] = crack_results
        
        # Combine detections
        all_defects = self._combine_detections(results["detections"])
        results["combined_defects"] = all_defects
        
        # LLM analysis
        if self.use_llm and self.llm_analyzer:
            logger.info("Running LLM analysis...")
            try:
                llm_analysis = self.llm_analyzer.analyze_defects(
                    image_path,
                    detected_defects=all_defects
                )
                results["llm_analysis"] = llm_analysis
            except Exception as e:
                logger.error(f"LLM analysis failed: {e}")
                results["llm_analysis"] = {"error": str(e)}
        
        # Generate summary
        results["summary"] = self._generate_summary(results)
        
        logger.info("Complete analysis finished")
        return results
    
    def _combine_detections(self, detections: Dict) -> List[Dict]:
        """Combine detections from different methods"""
        combined = []
        
        # Add YOLO detections
        if "yolo" in detections:
            yolo_dets = detections["yolo"].get("detections", [])
            for det in yolo_dets:
                combined.append({
                    "source": "yolo",
                    "type": det["class"],
                    "confidence": det["confidence"],
                    "bbox": det["bbox"],
                    "severity": det["severity"]
                })
        
        # Add crack detections
        if "cracks" in detections:
            cracks = detections["cracks"].get("cracks", [])
            for crack in cracks:
                combined.append({
                    "source": "classical_cv",
                    "type": "crack",
                    "confidence": 0.8,  # Estimated confidence
                    "bbox": crack["bbox"],
                    "severity": crack["severity"],
                    "length": crack["length"],
                    "width": crack["width"]
                })
        
        return combined
    
    def _generate_summary(self, results: Dict) -> Dict:
        """Generate analysis summary"""
        combined_defects = results.get("combined_defects", [])
        
        summary = {
            "total_defects": len(combined_defects),
            "by_severity": {
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            },
            "by_type": {},
            "risk_level": "unknown",
            "highest_severity": "none"  # Add missing key
        }
        
        # Track highest severity found
        severity_priority = {"critical": 4, "high": 3, "medium": 2, "low": 1, "unknown": 0, "none": 0}
        max_severity_level = 0
        
        for defect in combined_defects:
            severity = defect.get("severity", "unknown")
            if severity in summary["by_severity"]:
                summary["by_severity"][severity] += 1
            
            # Track highest severity
            severity_level = severity_priority.get(severity, 0)
            if severity_level > max_severity_level:
                max_severity_level = severity_level
                summary["highest_severity"] = severity
            
            defect_type = defect.get("type", "unknown")
            summary["by_type"][defect_type] = summary["by_type"].get(defect_type, 0) + 1
        
        # Assess overall risk
        if summary["by_severity"]["critical"] > 0:
            summary["risk_level"] = "critical"
        elif summary["by_severity"]["high"] > 2:
            summary["risk_level"] = "high"
        elif summary["by_severity"]["high"] > 0 or summary["by_severity"]["medium"] > 3:
            summary["risk_level"] = "medium"
        elif len(combined_defects) > 0:
            summary["risk_level"] = "low"
        else:
            summary["risk_level"] = "none"
        
        return summary
