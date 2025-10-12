"""OCR Pipeline with fallback mechanisms"""

import numpy as np
from typing import Union, List, Dict, Optional
from pathlib import Path
from .paddle_ocr import PaddleOCRProcessor
from ..utils.logger import logger


class OCRPipeline:
    """
    Robust OCR pipeline with multiple engines and fallback
    """
    
    def __init__(
        self,
        primary_lang: str = "en",
        use_gpu: bool = False
    ):
        """
        Initialize OCR pipeline
        
        Args:
            primary_lang: Primary language for OCR
            use_gpu: Use GPU acceleration
        """
        logger.info("Initializing OCR Pipeline")
        
        # Initialize primary OCR (PaddleOCR)
        self.primary_ocr = PaddleOCRProcessor(
            lang=primary_lang,
            use_gpu=use_gpu
        )
        
        # Placeholder for backup OCR engines
        self.backup_ocr = None  # Can add EasyOCR or Tesseract here
        
        logger.info("OCR Pipeline initialized")
    
    def process(
        self,
        image: Union[str, Path, np.ndarray],
        document_type: str = "general",
        min_confidence: float = 0.5
    ) -> Dict:
        """
        Process image through OCR pipeline
        
        Args:
            image: Input image
            document_type: Type of document (general, blueprint, report, form)
            min_confidence: Minimum confidence threshold
            
        Returns:
            Dictionary with OCR results
        """
        logger.info(f"Processing document type: {document_type}")
        
        # Choose processing strategy based on document type
        if document_type == "blueprint":
            result = self.primary_ocr.extract_from_blueprint(image)
        elif document_type == "form":
            result = self._process_form(image)
        else:
            result = {
                "text": self.primary_ocr.extract_full_text(
                    image,
                    preprocess=True,
                    min_confidence=min_confidence
                ),
                "detailed": self.primary_ocr.extract_text(image, preprocess=True)
            }
        
        return result
    
    def _process_form(self, image: Union[str, Path, np.ndarray]) -> Dict:
        """
        Process form documents with field extraction
        
        Args:
            image: Form image
            
        Returns:
            Extracted form data
        """
        # Get structured text
        structured = self.primary_ocr.extract_structured_text(image, preprocess=True)
        
        # Extract all text
        all_text = self.primary_ocr.extract_text(image, preprocess=True)
        
        # Attempt to identify form fields (key-value pairs)
        fields = self._extract_form_fields(all_text)
        
        return {
            "structured": structured,
            "fields": fields,
            "raw_text": all_text
        }
    
    def _extract_form_fields(self, text_data: List[Dict]) -> List[Dict]:
        """
        Extract form fields from OCR results
        
        Args:
            text_data: OCR text data
            
        Returns:
            List of identified fields
        """
        fields = []
        
        for item in text_data:
            text = item["text"]
            
            # Check for key-value patterns (text containing ":" or "=")
            if ":" in text or "=" in text:
                parts = text.split(":" if ":" in text else "=")
                if len(parts) == 2:
                    fields.append({
                        "key": parts[0].strip(),
                        "value": parts[1].strip(),
                        "bbox": item["bbox"],
                        "confidence": item["confidence"]
                    })
        
        return fields
    
    def process_batch(
        self,
        image_paths: List[Union[str, Path]],
        document_type: str = "general"
    ) -> List[Dict]:
        """
        Process multiple documents
        
        Args:
            image_paths: List of image paths
            document_type: Document type
            
        Returns:
            List of results
        """
        results = []
        
        for image_path in image_paths:
            try:
                result = self.process(image_path, document_type)
                results.append({
                    "path": str(image_path),
                    "success": True,
                    "data": result
                })
            except Exception as e:
                logger.error(f"Failed to process {image_path}: {e}")
                results.append({
                    "path": str(image_path),
                    "success": False,
                    "error": str(e)
                })
        
        return results
