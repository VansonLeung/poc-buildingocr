"""
Unit tests for DWG/CAD processing
"""
import pytest
from pathlib import Path
import sys
import tempfile
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dwg.dwg_parser import DWGParser
from src.dwg.dwg_analyzer import DWGAnalyzer
import ezdxf


class TestDWGParser:
    """Test DWG/DXF Parser"""
    
    @pytest.fixture
    def dwg_parser(self):
        """Create DWG parser instance"""
        return DWGParser()
    
    @pytest.fixture
    def sample_dxf_file(self):
        """Create a simple DXF file for testing"""
        # Create new DXF document
        doc = ezdxf.new('R2010')
        msp = doc.modelspace()
        
        # Add simple entities
        msp.add_line((0, 0), (100, 0))
        msp.add_line((100, 0), (100, 100))
        msp.add_line((100, 100), (0, 100))
        msp.add_line((0, 100), (0, 0))
        
        msp.add_circle((50, 50), radius=20)
        msp.add_text("TEST DRAWING", dxfattribs={'height': 5}).set_placement((10, 110))
        
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.dxf', mode='w')
        doc.saveas(temp_file.name)
        temp_file.close()
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_parser_initialization(self, dwg_parser):
        """Test parser initialization"""
        assert dwg_parser is not None
    
    def test_parse_dxf_file(self, dwg_parser, sample_dxf_file):
        """Test parsing DXF file"""
        result = dwg_parser.parse(sample_dxf_file)
        
        assert result is not None
        assert 'entities' in result
        assert 'layers' in result
        assert 'metadata' in result
    
    def test_extract_entities(self, dwg_parser, sample_dxf_file):
        """Test entity extraction"""
        result = dwg_parser.parse(sample_dxf_file)
        entities = result.get('entities', [])
        
        assert len(entities) > 0
        
        # Check entity structure
        for entity in entities:
            assert 'type' in entity
            assert 'layer' in entity
    
    def test_extract_layers(self, dwg_parser, sample_dxf_file):
        """Test layer extraction"""
        result = dwg_parser.parse(sample_dxf_file)
        layers = result.get('layers', [])
        
        assert isinstance(layers, list)
    
    def test_invalid_file_path(self, dwg_parser):
        """Test handling of invalid file"""
        with pytest.raises(Exception):
            dwg_parser.parse("nonexistent.dxf")
    
    def test_get_entity_count(self, dwg_parser, sample_dxf_file):
        """Test entity counting"""
        result = dwg_parser.parse(sample_dxf_file)
        entities = result.get('entities', [])
        
        # Should have lines, circle, and text
        assert len(entities) >= 5


class TestStructuralAnalyzer:
    """Test Structural Analyzer"""
    
    @pytest.fixture
    def structural_analyzer(self):
        """Create structural analyzer instance"""
        return DWGAnalyzer()
    
    @pytest.fixture
    def sample_structure_dxf(self):
        """Create DXF with structural elements"""
        doc = ezdxf.new('R2010')
        msp = doc.modelspace()
        
        # Add structural elements on different layers
        doc.layers.new('COLUMNS', dxfattribs={'color': 1})
        doc.layers.new('BEAMS', dxfattribs={'color': 2})
        doc.layers.new('WALLS', dxfattribs={'color': 3})
        
        # Add columns (circles)
        msp.add_circle((0, 0), radius=15, dxfattribs={'layer': 'COLUMNS'})
        msp.add_circle((100, 0), radius=15, dxfattribs={'layer': 'COLUMNS'})
        msp.add_circle((0, 100), radius=15, dxfattribs={'layer': 'COLUMNS'})
        msp.add_circle((100, 100), radius=15, dxfattribs={'layer': 'COLUMNS'})
        
        # Add beams (lines)
        msp.add_line((0, 0), (100, 0), dxfattribs={'layer': 'BEAMS'})
        msp.add_line((100, 0), (100, 100), dxfattribs={'layer': 'BEAMS'})
        msp.add_line((100, 100), (0, 100), dxfattribs={'layer': 'BEAMS'})
        msp.add_line((0, 100), (0, 0), dxfattribs={'layer': 'BEAMS'})
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.dxf', mode='w')
        doc.saveas(temp_file.name)
        temp_file.close()
        
        yield temp_file.name
        
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_analyzer_initialization(self, structural_analyzer):
        """Test analyzer initialization"""
        assert structural_analyzer is not None
    
    def test_analyze_structure(self, structural_analyzer, sample_structure_dxf):
        """Test structural analysis"""
        result = structural_analyzer.analyze(sample_structure_dxf)
        
        assert result is not None
        assert 'structural_elements' in result
        assert 'analysis' in result
    
    def test_identify_structural_elements(self, structural_analyzer, sample_structure_dxf):
        """Test identification of structural elements"""
        result = structural_analyzer.analyze(sample_structure_dxf)
        elements = result.get('structural_elements', {})
        
        assert isinstance(elements, dict)
        
        # Check for common structural element types
        possible_types = ['columns', 'beams', 'walls', 'slabs', 'foundations']
        found_types = [t for t in possible_types if t in elements]
        
        assert len(found_types) > 0
    
    def test_layer_analysis(self, structural_analyzer, sample_structure_dxf):
        """Test layer-based analysis"""
        result = structural_analyzer.analyze(sample_structure_dxf)
        
        # Verify layer information is captured
        assert 'analysis' in result


class TestDWGIntegration:
    """Integration tests for DWG processing pipeline"""
    
    def test_end_to_end_dwg_processing(self):
        """Test complete DWG processing pipeline"""
        # Create test DXF
        doc = ezdxf.new('R2010')
        msp = doc.modelspace()
        
        # Add building elements
        msp.add_lwpolyline([(0, 0), (100, 0), (100, 100), (0, 100), (0, 0)])
        msp.add_circle((50, 50), radius=10)
        msp.add_text("FLOOR PLAN", dxfattribs={'height': 3}).set_placement((10, 105))
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.dxf', mode='w')
        doc.saveas(temp_file.name)
        temp_file.close()
        
        try:
            # Parse and analyze
            parser = DWGParser()
            analyzer = DWGAnalyzer()
            
            parse_result = parser.parse(temp_file.name)
            analysis_result = analyzer.analyze(temp_file.name)
            
            # Verify results
            assert parse_result is not None
            assert analysis_result is not None
            assert len(parse_result['entities']) > 0
            
        finally:
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)
    
    def test_complex_drawing_processing(self):
        """Test processing of more complex drawing"""
        doc = ezdxf.new('R2010')
        msp = doc.modelspace()
        
        # Create multiple layers
        for layer_name in ['WALLS', 'DOORS', 'WINDOWS', 'DIMENSIONS']:
            doc.layers.new(layer_name, dxfattribs={'color': 1})
        
        # Add various entities
        msp.add_line((0, 0), (1000, 0), dxfattribs={'layer': 'WALLS'})
        msp.add_circle((500, 500), radius=50, dxfattribs={'layer': 'WINDOWS'})
        msp.add_arc((250, 250), radius=100, start_angle=0, end_angle=90, dxfattribs={'layer': 'DOORS'})
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.dxf', mode='w')
        doc.saveas(temp_file.name)
        temp_file.close()
        
        try:
            parser = DWGParser()
            result = parser.parse(temp_file.name)
            
            # Verify layer separation
            entities_by_layer = {}
            for entity in result['entities']:
                layer = entity['layer']
                if layer not in entities_by_layer:
                    entities_by_layer[layer] = []
                entities_by_layer[layer].append(entity)
            
            assert len(entities_by_layer) > 0
            
        finally:
            if os.path.exists(temp_file.name):
                os.unlink(temp_file.name)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
