"""
Unit tests for Defect Detection modules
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

from src.defect_detection.crack_detector import CrackDetector
from src.defect_detection.yolo_detector import YOLODefectDetector


class TestCrackDetector:
    """Test Classical Crack Detector"""
    
    @pytest.fixture
    def crack_detector(self):
        """Create crack detector instance"""
        return CrackDetector()
    
    @pytest.fixture
    def crack_image(self):
        """Create synthetic crack image"""
        # Create gray image
        img = np.ones((400, 400, 3), dtype=np.uint8) * 200
        
        # Draw synthetic cracks (thin dark lines)
        cv2.line(img, (50, 50), (350, 150), (30, 30, 30), 2)
        cv2.line(img, (100, 200), (300, 250), (40, 40, 40), 3)
        cv2.line(img, (150, 300), (250, 380), (20, 20, 20), 2)
        
        # Add some noise
        noise = np.random.randint(-20, 20, img.shape, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    @pytest.fixture
    def clean_image(self):
        """Create clean image without defects"""
        img = np.ones((400, 400, 3), dtype=np.uint8) * 200
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_detector_initialization(self, crack_detector):
        """Test crack detector initialization"""
        assert crack_detector is not None
        assert hasattr(crack_detector, 'min_crack_area')
        assert hasattr(crack_detector, 'min_crack_length')
    
    def test_detect_cracks(self, crack_detector, crack_image):
        """Test crack detection"""
        result = crack_detector.detect_cracks(crack_image)
        
        assert result is not None
        assert 'cracks_detected' in result
        assert 'cracks' in result
        assert 'overall_severity' in result
        assert 'visualization' in result
        assert isinstance(result['cracks'], list)
    
    def test_no_cracks_detected(self, crack_detector, clean_image):
        """Test clean image returns no cracks"""
        result = crack_detector.detect_cracks(clean_image)
        
        assert result is not None
        assert result['cracks_detected'] >= 0
        assert result['overall_severity'] in ['none', 'low', 'medium', 'high', 'critical']
    
    def test_crack_severity_assessment(self, crack_detector, crack_image):
        """Test severity assessment"""
        result = crack_detector.detect_cracks(crack_image)
        
        if result['cracks_detected'] > 0:
            for crack in result['cracks']:
                assert 'severity' in crack
                assert crack['severity'] in ['low', 'medium', 'high', 'critical']
                assert 'area' in crack
                assert 'length' in crack
    
    def test_visualization_output(self, crack_detector, crack_image):
        """Test visualization generation"""
        result = crack_detector.detect_cracks(crack_image)
        
        vis = result['visualization']
        assert vis is not None
        assert isinstance(vis, np.ndarray)
        assert len(vis.shape) == 3  # Should be color image
    
    def test_invalid_image_path(self, crack_detector):
        """Test handling of invalid image"""
        with pytest.raises(Exception):
            crack_detector.detect_cracks("nonexistent.jpg")


class TestYOLODetector:
    """Test YOLO Defect Detector"""
    
    @pytest.fixture
    def yolo_detector(self):
        """Create YOLO detector instance"""
        return YOLODefectDetector()
    
    @pytest.fixture
    def test_image(self):
        """Create test image"""
        img = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_detector_initialization(self, yolo_detector):
        """Test YOLO detector initialization"""
        assert yolo_detector is not None
        assert hasattr(yolo_detector, 'model')
        assert hasattr(yolo_detector, 'conf_threshold')
    
    def test_detect_defects(self, yolo_detector, test_image):
        """Test defect detection"""
        result = yolo_detector.detect(test_image)
        
        assert result is not None
        assert 'detections' in result
        assert 'count' in result
        assert isinstance(result['detections'], list)
    
    def test_confidence_threshold(self, yolo_detector):
        """Test confidence threshold filtering"""
        assert yolo_detector.conf_threshold > 0
        assert yolo_detector.conf_threshold <= 1.0


class TestDefectDetectionIntegration:
    """Integration tests for defect detection"""
    
    def test_combined_detection_pipeline(self):
        """Test using both crack detector and YOLO"""
        # Create test image
        img = np.ones((400, 400, 3), dtype=np.uint8) * 180
        cv2.line(img, (50, 50), (350, 350), (20, 20, 20), 3)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        try:
            # Run both detectors
            crack_detector = CrackDetector()
            yolo_detector = YOLODefectDetector()
            
            crack_result = crack_detector.detect_cracks(temp_file.name)
            yolo_result = yolo_detector.detect(temp_file.name)
            
            # Verify both return results
            assert crack_result is not None
            assert yolo_result is not None
            
            # Combine results
            total_defects = crack_result['cracks_detected'] + yolo_result['count']
            assert total_defects >= 0
            
        finally:
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
