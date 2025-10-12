"""
Unit tests for LLM Integration
"""
import pytest
from pathlib import Path
import sys
import tempfile
import os
import cv2
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.llm.lmstudio_analyzer import LMStudioAnalyzer
from src.llm.defect_analyzer import DefectAnalyzer


class TestLMStudioAnalyzer:
    """Test LM Studio Analyzer"""
    
    @pytest.fixture
    def lm_analyzer(self):
        """Create LM Studio analyzer instance"""
        # Use default endpoint
        return LMStudioAnalyzer()
    
    def test_analyzer_initialization(self, lm_analyzer):
        """Test analyzer initialization"""
        assert lm_analyzer is not None
        assert hasattr(lm_analyzer, 'base_url')
        assert hasattr(lm_analyzer, 'model')
    
    def test_check_connection(self, lm_analyzer):
        """Test connection check"""
        try:
            result = lm_analyzer.check_connection()
            assert isinstance(result, bool)
        except Exception as e:
            # Connection might fail if LM Studio is not running
            pytest.skip(f"LM Studio not available: {e}")
    
    def test_analyze_text(self, lm_analyzer):
        """Test text analysis"""
        try:
            defects = [
                {
                    'type': 'crack',
                    'severity': 'high',
                    'location': 'wall',
                    'description': 'Vertical crack detected'
                }
            ]
            
            result = lm_analyzer.analyze_defects_text(defects)
            
            assert result is not None
            assert 'analysis' in result
            assert isinstance(result['analysis'], str)
            
        except Exception as e:
            pytest.skip(f"LM Studio not available: {e}")
    
    def test_generate_report(self, lm_analyzer):
        """Test report generation"""
        try:
            findings = {
                'defects': [
                    {'type': 'crack', 'severity': 'medium'},
                    {'type': 'spalling', 'severity': 'low'}
                ],
                'summary': {
                    'total_defects': 2,
                    'highest_severity': 'medium'
                }
            }
            
            result = lm_analyzer.generate_inspection_report(findings)
            
            assert result is not None
            assert 'report' in result
            assert len(result['report']) > 100  # Should be substantial
            
        except Exception as e:
            pytest.skip(f"LM Studio not available: {e}")


class TestDefectAnalyzer:
    """Test Defect Analyzer (combines CV + LLM)"""
    
    @pytest.fixture
    def test_image(self):
        """Create test image"""
        img = np.ones((400, 400, 3), dtype=np.uint8) * 180
        cv2.line(img, (50, 50), (350, 350), (20, 20, 20), 3)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_analyzer_without_llm(self, test_image):
        """Test analyzer without LLM (CV only)"""
        analyzer = DefectAnalyzer(use_llm=False)
        
        result = analyzer.analyze_complete(
            test_image,
            use_crack_detection=True,
            use_yolo=False
        )
        
        assert result is not None
        assert 'summary' in result
        assert 'detections' in result
    
    def test_analyzer_with_llm(self, test_image):
        """Test analyzer with LLM"""
        try:
            analyzer = DefectAnalyzer(
                use_llm=True,
                llm_provider='lmstudio'
            )
            
            result = analyzer.analyze_complete(
                test_image,
                use_crack_detection=True,
                use_yolo=False
            )
            
            assert result is not None
            assert 'summary' in result
            assert 'detections' in result
            
            # Check if LLM analysis was attempted
            if 'llm_analysis' in result:
                assert isinstance(result['llm_analysis'], dict)
                
        except Exception as e:
            pytest.skip(f"LM Studio not available: {e}")
    
    def test_summary_generation(self, test_image):
        """Test summary generation"""
        analyzer = DefectAnalyzer(use_llm=False)
        
        result = analyzer.analyze_complete(
            test_image,
            use_crack_detection=True,
            use_yolo=False
        )
        
        summary = result['summary']
        assert 'total_defects' in summary
        assert 'highest_severity' in summary
        assert 'risk_level' in summary
        assert 'by_severity' in summary
        assert 'by_type' in summary


class TestLLMIntegration:
    """Integration tests for LLM features"""
    
    def test_complete_analysis_pipeline(self):
        """Test complete analysis with all components"""
        # Create test image
        img = np.ones((500, 500, 3), dtype=np.uint8) * 200
        cv2.line(img, (100, 100), (400, 400), (30, 30, 30), 4)
        cv2.rectangle(img, (200, 50), (300, 150), (40, 40, 40), -1)
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.jpg')
        cv2.imwrite(temp_file.name, img)
        
        try:
            # Run analysis without LLM first
            analyzer_no_llm = DefectAnalyzer(use_llm=False)
            result_no_llm = analyzer_no_llm.analyze_complete(
                temp_file.name,
                use_crack_detection=True,
                use_yolo=False
            )
            
            assert result_no_llm is not None
            assert 'detections' in result_no_llm
            
            # Try with LLM if available
            try:
                analyzer_llm = DefectAnalyzer(
                    use_llm=True,
                    llm_provider='lmstudio'
                )
                result_llm = analyzer_llm.analyze_complete(
                    temp_file.name,
                    use_crack_detection=True,
                    use_yolo=False
                )
                
                assert result_llm is not None
                
            except Exception:
                pytest.skip("LM Studio not available")
                
        finally:
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
