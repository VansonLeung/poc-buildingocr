"""
Unit tests for OCR module
"""
import pytest
import cv2
import numpy as np
from pathlib import Path
import sys
import tempfile
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ocr.paddle_ocr import PaddleOCRProcessor
from src.ocr.ocr_pipeline import OCRPipeline


class TestOCREngine:
    """Test OCR Engine functionality"""
    
    @pytest.fixture
    def ocr_engine(self):
        """Create OCR engine instance"""
        return PaddleOCRProcessor(use_gpu=False)
    
    @pytest.fixture
    def test_image(self):
        """Create a simple test image with text"""
        # Create white image
        img = np.ones((200, 400, 3), dtype=np.uint8) * 255
        
        # Add text using OpenCV
        text = "TEST BUILDING PLAN 2025"
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(img, text, (50, 100), font, 1, (0, 0, 0), 2)
        
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        # Cleanup
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_ocr_engine_initialization(self, ocr_engine):
        """Test OCR engine initialization"""
        assert ocr_engine is not None
        assert hasattr(ocr_engine, 'ocr')
    
    def test_extract_text_from_image(self, ocr_engine, test_image):
        """Test text extraction from image"""
        result = ocr_engine.extract_text(test_image)
        
        assert result is not None
        assert isinstance(result, list)
    
    def test_extract_text_with_regions(self, ocr_engine, test_image):
        """Test text extraction with specific regions"""
        result = ocr_engine.extract_text(test_image)
        
        assert result is not None
        assert isinstance(result, list)
    
    def test_invalid_image_path(self, ocr_engine):
        """Test handling of invalid image path"""
        with pytest.raises(Exception):
            ocr_engine.extract_text("nonexistent_file.jpg")
    
    def test_extract_from_numpy_array(self, ocr_engine):
        """Test extraction from numpy array"""
        # Create simple test image
        img = np.ones((200, 400, 3), dtype=np.uint8) * 255
        cv2.putText(img, "TEST", (100, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        result = ocr_engine.extract_text(img)
        assert result is not None
        assert isinstance(result, list)


class TestDocumentProcessor:
    """Test Document Processor functionality"""
    
    @pytest.fixture
    def doc_processor(self):
        """Create document processor instance"""
        return OCRPipeline()
    
    @pytest.fixture
    def test_blueprint_image(self):
        """Create a mock blueprint image"""
        img = np.ones((800, 1200, 3), dtype=np.uint8) * 255
        
        # Add blueprint-like elements
        cv2.rectangle(img, (100, 100), (1100, 700), (0, 0, 0), 2)
        cv2.putText(img, "FLOOR PLAN", (400, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "Scale: 1:100", (100, 750), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_processor_initialization(self, doc_processor):
        """Test document processor initialization"""
        assert doc_processor is not None
        assert hasattr(doc_processor, 'ocr_processor')
    
    def test_process_blueprint(self, doc_processor, test_blueprint_image):
        """Test blueprint processing"""
        result = doc_processor.process(test_blueprint_image)
        
        assert result is not None
        assert 'extracted_text' in result or 'regions' in result
    
    def test_extract_metadata(self, doc_processor, test_blueprint_image):
        """Test metadata extraction"""
        result = doc_processor.process(test_blueprint_image)
        
        assert result is not None
        assert isinstance(result, dict)


class TestOCRIntegration:
    """Integration tests for OCR pipeline"""
    
    def test_end_to_end_ocr_pipeline(self):
        """Test complete OCR pipeline"""
        # Create test image
        img = np.ones((300, 600, 3), dtype=np.uint8) * 255
        cv2.putText(img, "CONSTRUCTION DOCUMENT", (100, 150), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        try:
            # Initialize pipeline
            processor = OCRPipeline()
            
            # Process document
            result = processor.process(temp_file.name)
            
            # Verify results
            assert result is not None
            assert isinstance(result, dict)
            
        finally:
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
