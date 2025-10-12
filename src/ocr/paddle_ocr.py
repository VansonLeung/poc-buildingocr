"""PaddleOCR implementation for document text extraction"""

import numpy as np
from typing import List, Dict, Tuple, Optional, Union
from pathlib import Path
from paddleocr import PaddleOCR
from ..utils.logger import logger
from ..utils.image_utils import load_image, preprocess_for_ocr


class PaddleOCRProcessor:
    """
    PaddleOCR processor for extracting text from construction documents and blueprints
    
    Features:
    - Multi-language support
    - High accuracy for technical documents
    - Layout analysis
    - Angle detection and correction
    """
    
    def __init__(
        self,
        lang: str = "en",
        use_angle_cls: bool = True,
        use_gpu: bool = False,
        det_db_thresh: float = 0.3,
        det_db_box_thresh: float = 0.5
    ):
        """
        Initialize PaddleOCR processor
        
        Args:
            lang: Language code (en, ch, fr, de, etc.)
            use_angle_cls: Enable angle classification (deprecated in v3.2+)
            use_gpu: Use GPU acceleration (deprecated in v3.2+)
            det_db_thresh: Detection threshold (deprecated in v3.2+)
            det_db_box_thresh: Bounding box threshold (deprecated in v3.2+)
            
        Note: PaddleOCR 3.2.0+ uses different parameter names.
              Old parameters are kept for backwards compatibility but ignored.
        """
        logger.info(f"Initializing PaddleOCR with language: {lang}")
        
        # PaddleOCR 3.2.0+ uses simplified API
        # Most parameters are now set via model names or kwargs
        self.ocr = PaddleOCR(
            lang=lang,
            use_textline_orientation=use_angle_cls,  # New name for angle classification
            text_det_thresh=det_db_thresh if det_db_thresh != 0.3 else None,
            text_det_box_thresh=det_db_box_thresh if det_db_box_thresh != 0.5 else None
        )
        
        logger.info("PaddleOCR initialized successfully")

    
    def extract_text(
        self,
        image: Union[str, Path, np.ndarray],
        preprocess: bool = False
    ) -> List[Dict]:
        """
        Extract text from image
        
        Args:
            image: Image path or numpy array
            preprocess: Apply preprocessing for better results
            
        Returns:
            List of dictionaries containing:
            - text: Extracted text
            - bbox: Bounding box coordinates [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
            - confidence: Confidence score
        """
        # Load image if path is provided
        if isinstance(image, (str, Path)):
            image = load_image(image)
        
        # Preprocess if requested
        if preprocess:
            image = preprocess_for_ocr(image)
        
        # Run OCR
        result = self.ocr.ocr(image, cls=True)
        
        if result is None or len(result) == 0:
            logger.warning("No text detected in image")
            return []
        
        # Parse results
        extracted_data = []
        for line in result[0]:
            bbox, (text, confidence) = line
            extracted_data.append({
                "text": text,
                "bbox": bbox,
                "confidence": float(confidence)
            })
        
        logger.info(f"Extracted {len(extracted_data)} text regions")
        return extracted_data
    
    def extract_full_text(
        self,
        image: Union[str, Path, np.ndarray],
        preprocess: bool = False,
        min_confidence: float = 0.5
    ) -> str:
        """
        Extract all text as a single string
        
        Args:
            image: Image path or numpy array
            preprocess: Apply preprocessing
            min_confidence: Minimum confidence threshold
            
        Returns:
            Concatenated text string
        """
        results = self.extract_text(image, preprocess)
        
        # Filter by confidence and concatenate
        texts = [
            r["text"] for r in results
            if r["confidence"] >= min_confidence
        ]
        
        return "\n".join(texts)
    
    def extract_structured_text(
        self,
        image: Union[str, Path, np.ndarray],
        preprocess: bool = False
    ) -> Dict[str, List[Dict]]:
        """
        Extract text with structural information (layout analysis)
        
        Args:
            image: Image path or numpy array
            preprocess: Apply preprocessing
            
        Returns:
            Dictionary with structured text information
        """
        results = self.extract_text(image, preprocess)
        
        # Sort by vertical position (top to bottom)
        results_sorted = sorted(results, key=lambda x: x["bbox"][0][1])
        
        # Group by approximate vertical position (lines)
        lines = []
        current_line = []
        current_y = None
        threshold = 10  # pixels tolerance for same line
        
        for item in results_sorted:
            y = item["bbox"][0][1]
            
            if current_y is None or abs(y - current_y) <= threshold:
                current_line.append(item)
                current_y = y if current_y is None else (current_y + y) / 2
            else:
                if current_line:
                    # Sort current line by horizontal position
                    current_line.sort(key=lambda x: x["bbox"][0][0])
                    lines.append(current_line)
                current_line = [item]
                current_y = y
        
        if current_line:
            current_line.sort(key=lambda x: x["bbox"][0][0])
            lines.append(current_line)
        
        return {
            "lines": lines,
            "total_lines": len(lines),
            "total_words": len(results)
        }
    
    def extract_from_blueprint(
        self,
        image: Union[str, Path, np.ndarray]
    ) -> Dict:
        """
        Specialized extraction for construction blueprints
        
        Args:
            image: Blueprint image
            
        Returns:
            Dictionary with extracted blueprint information
        """
        logger.info("Processing blueprint for text extraction")
        
        # Extract structured text
        structured = self.extract_structured_text(image, preprocess=True)
        
        # Extract all text elements
        all_text = self.extract_text(image, preprocess=True)
        
        # Attempt to identify key blueprint elements
        dimensions = []
        annotations = []
        labels = []
        
        for item in all_text:
            text = item["text"].strip()
            
            # Check for dimensions (contains numbers and units)
            if any(unit in text.lower() for unit in ["mm", "cm", "m", "ft", "in", "'"]):
                dimensions.append(item)
            # Check for typical annotations
            elif any(keyword in text.lower() for keyword in ["note", "detail", "section", "view"]):
                annotations.append(item)
            else:
                labels.append(item)
        
        return {
            "structured": structured,
            "dimensions": dimensions,
            "annotations": annotations,
            "labels": labels,
            "total_elements": len(all_text)
        }
    
    def batch_extract(
        self,
        image_paths: List[Union[str, Path]],
        preprocess: bool = False
    ) -> List[Dict]:
        """
        Process multiple images in batch
        
        Args:
            image_paths: List of image paths
            preprocess: Apply preprocessing
            
        Returns:
            List of results for each image
        """
        results = []
        
        for i, image_path in enumerate(image_paths):
            logger.info(f"Processing image {i+1}/{len(image_paths)}: {image_path}")
            try:
                text_data = self.extract_text(image_path, preprocess)
                results.append({
                    "image_path": str(image_path),
                    "success": True,
                    "data": text_data
                })
            except Exception as e:
                logger.error(f"Failed to process {image_path}: {e}")
                results.append({
                    "image_path": str(image_path),
                    "success": False,
                    "error": str(e)
                })
        
        return results
