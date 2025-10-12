"""DWG/DXF file parser using ezdxf"""

import ezdxf
from ezdxf.document import Drawing
from ezdxf.entities import DXFEntity
from typing import Dict, List, Tuple, Optional, Any, Union
from pathlib import Path
from ..utils.logger import logger


class DWGParser:
    """
    Parser for DWG and DXF files using ezdxf
    
    Capabilities:
    - Read DXF and DWG files (requires additional setup for DWG)
    - Extract entities (lines, circles, text, dimensions, etc.)
    - Layer information
    - Block definitions
    - Metadata extraction
    """
    
    def __init__(self):
        """Initialize DWG parser"""
        logger.info("Initializing DWG Parser")
    
    def load_file(self, file_path: Union[str, Path]) -> Drawing:
        """
        Load DXF/DWG file
        
        Args:
            file_path: Path to the DXF/DWG file
            
        Returns:
            ezdxf Drawing object
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Loading CAD file: {file_path}")
        
        try:
            # Load DXF file
            doc = ezdxf.readfile(str(file_path))
            logger.info(f"Successfully loaded DXF file: {file_path.name}")
            return doc
        except Exception as e:
            logger.error(f"Failed to load file: {e}")
            raise
    
    def get_metadata(self, doc: Drawing) -> Dict[str, Any]:
        """
        Extract metadata from drawing
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            Dictionary with metadata
        """
        metadata = {
            "dxf_version": doc.dxfversion,
            "encoding": doc.encoding,
            "units": doc.units,
            "layer_count": len(doc.layers),
            "block_count": len(doc.blocks),
            "modelspace_entity_count": len(doc.modelspace()),
        }
        
        # Extract header variables
        if doc.header:
            metadata["header"] = {
                "$ACADVER": doc.header.get("$ACADVER", "Unknown"),
                "$DWGCODEPAGE": doc.header.get("$DWGCODEPAGE", "Unknown"),
                "$INSBASE": doc.header.get("$INSBASE", (0, 0, 0)),
                "$EXTMIN": doc.header.get("$EXTMIN", (0, 0, 0)),
                "$EXTMAX": doc.header.get("$EXTMAX", (0, 0, 0)),
            }
        
        logger.info(f"Extracted metadata: {metadata['layer_count']} layers, "
                   f"{metadata['modelspace_entity_count']} entities")
        
        return metadata
    
    def get_layers(self, doc: Drawing) -> List[Dict]:
        """
        Extract layer information
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            List of layer information dictionaries
        """
        layers = []
        
        for layer in doc.layers:
            layer_info = {
                "name": layer.dxf.name,
                "color": layer.dxf.color,
                "linetype": layer.dxf.linetype,
                "on": layer.is_on(),
                "frozen": layer.is_frozen(),
                "locked": layer.is_locked(),
            }
            layers.append(layer_info)
        
        logger.info(f"Extracted {len(layers)} layers")
        return layers
    
    def get_entities_by_type(
        self,
        doc: Drawing,
        entity_type: Optional[str] = None,
        layer: Optional[str] = None
    ) -> List[DXFEntity]:
        """
        Get entities from modelspace, optionally filtered by type and layer
        
        Args:
            doc: ezdxf Drawing object
            entity_type: Entity type (LINE, CIRCLE, TEXT, etc.)
            layer: Layer name filter
            
        Returns:
            List of entities
        """
        msp = doc.modelspace()
        entities = list(msp)
        
        # Filter by type
        if entity_type:
            entities = [e for e in entities if e.dxftype() == entity_type.upper()]
        
        # Filter by layer
        if layer:
            entities = [e for e in entities if e.dxf.layer == layer]
        
        logger.info(f"Found {len(entities)} entities" +
                   (f" of type {entity_type}" if entity_type else "") +
                   (f" on layer {layer}" if layer else ""))
        
        return entities
    
    def extract_text(self, doc: Drawing) -> List[Dict]:
        """
        Extract all text entities from drawing
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            List of text information dictionaries
        """
        text_entities = []
        msp = doc.modelspace()
        
        # Extract TEXT entities
        for entity in msp.query("TEXT"):
            text_entities.append({
                "type": "TEXT",
                "content": entity.dxf.text,
                "position": (entity.dxf.insert.x, entity.dxf.insert.y),
                "height": entity.dxf.height,
                "rotation": entity.dxf.rotation,
                "layer": entity.dxf.layer,
            })
        
        # Extract MTEXT entities (multiline text)
        for entity in msp.query("MTEXT"):
            text_entities.append({
                "type": "MTEXT",
                "content": entity.text,
                "position": (entity.dxf.insert.x, entity.dxf.insert.y),
                "height": entity.dxf.char_height,
                "width": entity.dxf.width if hasattr(entity.dxf, 'width') else None,
                "layer": entity.dxf.layer,
            })
        
        logger.info(f"Extracted {len(text_entities)} text entities")
        return text_entities
    
    def extract_dimensions(self, doc: Drawing) -> List[Dict]:
        """
        Extract dimension entities
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            List of dimension information
        """
        dimensions = []
        msp = doc.modelspace()
        
        for entity in msp.query("DIMENSION"):
            dim_info = {
                "type": entity.dxftype(),
                "measurement": entity.get_measurement() if hasattr(entity, 'get_measurement') else None,
                "layer": entity.dxf.layer,
            }
            dimensions.append(dim_info)
        
        logger.info(f"Extracted {len(dimensions)} dimension entities")
        return dimensions
    
    def extract_lines_and_polylines(self, doc: Drawing) -> Dict[str, List]:
        """
        Extract line and polyline entities
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            Dictionary with lines and polylines
        """
        msp = doc.modelspace()
        
        lines = []
        for entity in msp.query("LINE"):
            lines.append({
                "start": (entity.dxf.start.x, entity.dxf.start.y),
                "end": (entity.dxf.end.x, entity.dxf.end.y),
                "layer": entity.dxf.layer,
            })
        
        polylines = []
        for entity in msp.query("LWPOLYLINE POLYLINE"):
            points = [(p[0], p[1]) for p in entity.get_points()]
            polylines.append({
                "points": points,
                "closed": entity.is_closed,
                "layer": entity.dxf.layer,
            })
        
        logger.info(f"Extracted {len(lines)} lines and {len(polylines)} polylines")
        
        return {
            "lines": lines,
            "polylines": polylines
        }
    
    def get_bounding_box(self, doc: Drawing) -> Dict[str, Tuple[float, float]]:
        """
        Calculate bounding box of all entities
        
        Args:
            doc: ezdxf Drawing object
            
        Returns:
            Dictionary with min and max coordinates
        """
        try:
            bbox = ezdxf.bbox.extents(doc.modelspace())
            return {
                "min": (bbox.extmin.x, bbox.extmin.y),
                "max": (bbox.extmax.x, bbox.extmax.y),
                "width": bbox.size.x,
                "height": bbox.size.y
            }
        except Exception as e:
            logger.warning(f"Failed to calculate bounding box: {e}")
            return {
                "min": (0, 0),
                "max": (0, 0),
                "width": 0,
                "height": 0
            }
    
    def parse_complete(self, file_path: Union[str, Path]) -> Dict:
        """
        Complete parsing of DXF/DWG file
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary with all extracted information
        """
        doc = self.load_file(file_path)
        
        result = {
            "file_path": str(file_path),
            "metadata": self.get_metadata(doc),
            "layers": self.get_layers(doc),
            "text": self.extract_text(doc),
            "dimensions": self.extract_dimensions(doc),
            "geometry": self.extract_lines_and_polylines(doc),
            "bounding_box": self.get_bounding_box(doc),
        }
        
        logger.info(f"Complete parsing finished for {Path(file_path).name}")
        return result
