"""Classical computer vision crack detection"""

import cv2
import numpy as np
from typing import List, Dict, Union, Tuple
from pathlib import Path
from ..utils.logger import logger
from ..utils.image_utils import load_image, save_image


class CrackDetector:
    """
    Classical CV-based crack detection for concrete and walls
    
    Uses edge detection, morphological operations, and contour analysis
    """
    
    def __init__(
        self,
        min_crack_length: int = 50,
        max_crack_width: int = 20
    ):
        """
        Initialize crack detector
        
        Args:
            min_crack_length: Minimum length to be considered a crack (pixels)
            max_crack_width: Maximum width for crack detection (pixels)
        """
        self.min_crack_length = min_crack_length
        self.max_crack_width = max_crack_width
        logger.info("Initialized Classical Crack Detector")
    
    def detect_cracks(
        self,
        image: Union[str, Path, np.ndarray]
    ) -> Dict:
        """
        Detect cracks using classical computer vision
        
        Args:
            image: Input image
            
        Returns:
            Dictionary with crack detection results
        """
        # Load image
        if isinstance(image, (str, Path)):
            img = load_image(image)
            image_path = str(image)
        else:
            img = image
            image_path = "array"
        
        logger.info(f"Detecting cracks in {image_path}")
        
        # Preprocessing
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(gray, h=10)
        
        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        # Edge detection
        edges = self._detect_edges(enhanced)
        
        # Morphological operations to connect crack segments
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(
            closed,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Filter and analyze cracks
        cracks = self._analyze_contours(contours, img.shape)
        
        # Determine overall severity
        overall_severity = "none"
        if cracks:
            severities = [c["severity"] for c in cracks]
            if "critical" in severities:
                overall_severity = "critical"
            elif "high" in severities:
                overall_severity = "high"
            elif "medium" in severities:
                overall_severity = "medium"
            elif "low" in severities:
                overall_severity = "low"
        
        # Generate result
        result = {
            "image_path": image_path,
            "cracks_detected": len(cracks),
            "overall_severity": overall_severity,
            "cracks": cracks,
            "summary": self._generate_crack_summary(cracks)
        }
        
        # Create visualization
        result["visualization"] = self._visualize_cracks(img, cracks)
        
        logger.info(f"Detected {len(cracks)} cracks")
        return result
    
    def _detect_edges(self, image: np.ndarray) -> np.ndarray:
        """
        Detect edges using Canny algorithm
        
        Args:
            image: Grayscale image
            
        Returns:
            Edge map
        """
        # Automatic threshold calculation
        median = np.median(image)
        lower = int(max(0, 0.7 * median))
        upper = int(min(255, 1.3 * median))
        
        edges = cv2.Canny(image, lower, upper)
        return edges
    
    def _analyze_contours(
        self,
        contours: List,
        image_shape: Tuple
    ) -> List[Dict]:
        """
        Analyze contours to identify cracks
        
        Args:
            contours: List of contours
            image_shape: Shape of input image
            
        Returns:
            List of crack information dictionaries
        """
        cracks = []
        
        for contour in contours:
            # Calculate contour properties
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, False)
            
            if perimeter < self.min_crack_length:
                continue
            
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter by width (cracks are thin)
            if min(w, h) > self.max_crack_width:
                continue
            
            # Calculate crack metrics
            length = max(w, h)
            width = min(w, h)
            
            # Fit line to estimate orientation
            if len(contour) >= 5:
                [vx, vy, x0, y0] = cv2.fitLine(
                    contour,
                    cv2.DIST_L2,
                    0,
                    0.01,
                    0.01
                )
                angle = np.arctan2(vy, vx) * 180 / np.pi
            else:
                angle = 0
            
            # Assess severity based on length and width
            severity = self._assess_crack_severity(length, width, area)
            
            crack_info = {
                "contour": contour.tolist(),
                "bbox": [int(x), int(y), int(w), int(h)],
                "length": float(length),
                "width": float(width),
                "area": float(area),
                "angle": float(angle[0]) if isinstance(angle, np.ndarray) else float(angle),
                "severity": severity
            }
            
            cracks.append(crack_info)
        
        return cracks
    
    def _assess_crack_severity(
        self,
        length: float,
        width: float,
        area: float
    ) -> str:
        """
        Assess crack severity
        
        Args:
            length: Crack length in pixels
            width: Crack width in pixels
            area: Crack area in pixels
            
        Returns:
            Severity level
        """
        # Simple heuristic based on size
        if width > 15 or length > 300:
            return "critical"
        elif width > 10 or length > 200:
            return "high"
        elif width > 5 or length > 100:
            return "medium"
        else:
            return "low"
    
    def _generate_crack_summary(self, cracks: List[Dict]) -> Dict:
        """Generate summary statistics for detected cracks"""
        if not cracks:
            return {
                "total_cracks": 0,
                "by_severity": {},
                "max_length": 0,
                "max_width": 0,
                "total_area": 0
            }
        
        summary = {
            "total_cracks": len(cracks),
            "by_severity": {
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            },
            "max_length": max(c["length"] for c in cracks),
            "max_width": max(c["width"] for c in cracks),
            "total_area": sum(c["area"] for c in cracks),
            "avg_length": np.mean([c["length"] for c in cracks]),
            "avg_width": np.mean([c["width"] for c in cracks])
        }
        
        for crack in cracks:
            summary["by_severity"][crack["severity"]] += 1
        
        return summary
    
    def _visualize_cracks(
        self,
        image: np.ndarray,
        cracks: List[Dict]
    ) -> np.ndarray:
        """
        Create visualization of detected cracks
        
        Args:
            image: Original image
            cracks: List of crack data
            
        Returns:
            Annotated image
        """
        result = image.copy()
        
        # Color map for severity
        severity_colors = {
            "critical": (0, 0, 255),
            "high": (0, 165, 255),
            "medium": (0, 255, 255),
            "low": (0, 255, 0)
        }
        
        for crack in cracks:
            color = severity_colors.get(crack["severity"], (255, 255, 255))
            
            # Draw contour
            contour_array = np.array(crack["contour"], dtype=np.int32)
            cv2.drawContours(result, [contour_array], -1, color, 2)
            
            # Draw bounding box
            x, y, w, h = crack["bbox"]
            cv2.rectangle(result, (x, y), (x+w, y+h), color, 1)
            
            # Add label
            label = f"{crack['severity'][:1].upper()}"
            cv2.putText(
                result,
                label,
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2
            )
        
        return result
