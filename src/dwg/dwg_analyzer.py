"""DWG Analyzer for extracting structural information"""

from typing import Dict, List, Any
from pathlib import Path
from .dwg_parser import DWGParser
from ..utils.logger import logger


class DWGAnalyzer:
    """
    Analyzer for extracting construction-relevant information from DWG/DXF files
    """
    
    def __init__(self):
        """Initialize DWG Analyzer"""
        self.parser = DWGParser()
        logger.info("Initialized DWG Analyzer")
    
    def analyze_structural_elements(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze structural elements in the drawing
        
        Args:
            file_path: Path to DWG/DXF file
            
        Returns:
            Dictionary with structural analysis
        """
        logger.info(f"Analyzing structural elements in {file_path}")
        
        # Parse the file
        parsed_data = self.parser.parse_complete(file_path)
        
        # Identify structural layers
        structural_layers = self._identify_structural_layers(parsed_data["layers"])
        
        # Extract structural components
        walls = self._extract_walls(parsed_data["geometry"], structural_layers)
        columns = self._extract_columns(parsed_data["geometry"], structural_layers)
        beams = self._extract_beams(parsed_data["geometry"], structural_layers)
        
        result = {
            "file": Path(file_path).name,
            "structural_layers": structural_layers,
            "elements": {
                "walls": walls,
                "columns": columns,
                "beams": beams
            },
            "statistics": {
                "wall_count": len(walls),
                "column_count": len(columns),
                "beam_count": len(beams)
            }
        }
        
        logger.info(f"Structural analysis complete: {result['statistics']}")
        return result
    
    def _identify_structural_layers(self, layers: List[Dict]) -> List[str]:
        """Identify layers that likely contain structural elements"""
        structural_keywords = [
            "wall", "column", "beam", "slab", "foundation",
            "struct", "grid", "axis", "bearing"
        ]
        
        structural_layers = []
        for layer in layers:
            layer_name = layer["name"].lower()
            if any(keyword in layer_name for keyword in structural_keywords):
                structural_layers.append(layer["name"])
        
        return structural_layers
    
    def _extract_walls(self, geometry: Dict, structural_layers: List[str]) -> List[Dict]:
        """Extract wall elements"""
        walls = []
        
        # Walls are typically represented as parallel lines or thick polylines
        for line in geometry["lines"]:
            if line["layer"] in structural_layers:
                walls.append({
                    "type": "wall",
                    "geometry": line,
                    "layer": line["layer"]
                })
        
        return walls
    
    def _extract_columns(self, geometry: Dict, structural_layers: List[str]) -> List[Dict]:
        """Extract column elements"""
        columns = []
        
        # Columns might be represented as circles or small rectangles
        # This is a simplified extraction
        for polyline in geometry["polylines"]:
            if polyline["layer"] in structural_layers and polyline["closed"]:
                # Check if it's a small closed shape (potential column)
                columns.append({
                    "type": "column",
                    "geometry": polyline,
                    "layer": polyline["layer"]
                })
        
        return columns
    
    def _extract_beams(self, geometry: Dict, structural_layers: List[str]) -> List[Dict]:
        """Extract beam elements"""
        beams = []
        
        # Beams are typically horizontal lines on structural layers
        for line in geometry["lines"]:
            if line["layer"] in structural_layers:
                # Check if line is approximately horizontal
                start = line["start"]
                end = line["end"]
                if abs(start[1] - end[1]) < 10:  # Threshold for horizontal
                    beams.append({
                        "type": "beam",
                        "geometry": line,
                        "layer": line["layer"]
                    })
        
        return beams
    
    def extract_building_info(self, file_path: str) -> Dict[str, Any]:
        """
        Extract high-level building information
        
        Args:
            file_path: Path to DWG/DXF file
            
        Returns:
            Dictionary with building information
        """
        parsed_data = self.parser.parse_complete(file_path)
        
        # Extract dimensions
        dimensions = parsed_data["dimensions"]
        
        # Extract notes and annotations
        text_entities = parsed_data["text"]
        annotations = [t for t in text_entities if "note" in t.get("content", "").lower()]
        
        # Calculate building extents
        bbox = parsed_data["bounding_box"]
        
        return {
            "file": Path(file_path).name,
            "extents": bbox,
            "dimensions": dimensions,
            "annotations": annotations,
            "total_text_elements": len(text_entities)
        }
