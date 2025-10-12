"""OCR processing modules"""

from .paddle_ocr import PaddleOCRProcessor
from .ocr_pipeline import OCRPipeline

__all__ = ["PaddleOCRProcessor", "OCRPipeline"]
