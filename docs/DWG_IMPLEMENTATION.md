# DWG/CAD Processing Implementation Guide

## Overview

This guide explains how to process DWG and DXF files to extract structural information, dimensions, and other construction-relevant data using ezdxf.

## Architecture

```
DWG/DXF File → Parser → Entity Extraction → Analysis → Structured Data
```

## Implementation

### 1. Basic DWG Parsing

```python
from src.dwg import DWGParser

# Initialize parser
parser = DWGParser()

# Load file
doc = parser.load_file("path/to/drawing.dxf")

# Get metadata
metadata = parser.get_metadata(doc)
print(f"DXF Version: {metadata['dxf_version']}")
print(f"Layers: {metadata['layer_count']}")
print(f"Entities: {metadata['modelspace_entity_count']}")

# Get layers
layers = parser.get_layers(doc)
for layer in layers:
    print(f"Layer: {layer['name']}, Color: {layer['color']}")
```

### 2. Complete File Analysis

```python
from src.dwg import DWGParser

parser = DWGParser()

# Parse complete file
result = parser.parse_complete("path/to/drawing.dxf")

# Access parsed data
print(f"File: {result['file_path']}")
print(f"Bounding Box: {result['bounding_box']}")
print(f"Text Elements: {len(result['text'])}")
print(f"Dimensions: {len(result['dimensions'])}")
print(f"Lines: {len(result['geometry']['lines'])}")
print(f"Polylines: {len(result['geometry']['polylines'])}")
```

### 3. Structural Analysis

```python
from src.dwg import DWGAnalyzer

# Initialize analyzer
analyzer = DWGAnalyzer()

# Analyze structural elements
structural_info = analyzer.analyze_structural_elements("floor_plan.dxf")

print(f"Structural Layers: {structural_info['structural_layers']}")
print(f"Walls: {structural_info['statistics']['wall_count']}")
print(f"Columns: {structural_info['statistics']['column_count']}")
print(f"Beams: {structural_info['statistics']['beam_count']}")

# Access individual elements
for wall in structural_info['elements']['walls']:
    print(f"Wall on layer {wall['layer']}: {wall['geometry']}")
```

### 4. Extract Specific Entity Types

```python
from src.dwg import DWGParser

parser = DWGParser()
doc = parser.load_file("drawing.dxf")

# Get only lines from specific layer
lines = parser.get_entities_by_type(
    doc,
    entity_type="LINE",
    layer="WALLS"
)

print(f"Found {len(lines)} lines on WALLS layer")

# Get all text entities
texts = parser.extract_text(doc)
for text in texts:
    print(f"Text: {text['content']} at {text['position']}")

# Get dimensions
dimensions = parser.extract_dimensions(doc)
for dim in dimensions:
    print(f"Dimension: {dim['measurement']} on layer {dim['layer']}")
```

### 5. Extract Building Information

```python
from src.dwg import DWGAnalyzer

analyzer = DWGAnalyzer()

# Get high-level building info
building_info = analyzer.extract_building_info("building_plan.dxf")

print(f"Building Extents: {building_info['extents']}")
print(f"Width: {building_info['extents']['width']}")
print(f"Height: {building_info['extents']['height']}")

# Print annotations
for annotation in building_info['annotations']:
    print(f"Note: {annotation['content']}")
```

## Best Practices

### 1. File Format Support

ezdxf natively supports DXF files. For DWG files:

```python
# Option 1: Convert DWG to DXF first (recommended)
# Use AutoCAD, LibreCAD, or online converters

# Option 2: Use ODA File Converter
# Download from: https://www.opendesign.com/guestfiles/oda_file_converter

# Then load the DXF file
from src.dwg import DWGParser
parser = DWGParser()
doc = parser.load_file("converted_file.dxf")
```

### 2. Layer Management

Identify important layers:

```python
parser = DWGParser()
doc = parser.load_file("drawing.dxf")
layers = parser.get_layers(doc)

# Find structural layers
structural_keywords = ["wall", "column", "beam", "struct"]
structural_layers = [
    layer['name'] for layer in layers
    if any(kw in layer['name'].lower() for kw in structural_keywords)
]

print(f"Structural layers: {structural_layers}")

# Process only structural layers
for layer_name in structural_layers:
    entities = parser.get_entities_by_type(doc, layer=layer_name)
    print(f"{layer_name}: {len(entities)} entities")
```

### 3. Coordinate System

```python
# Get bounding box to understand coordinate system
bbox = parser.get_bounding_box(doc)

print(f"Drawing extends from {bbox['min']} to {bbox['max']}")
print(f"Dimensions: {bbox['width']} x {bbox['height']}")

# Use this to scale or normalize coordinates
```

### 4. Error Handling

```python
from src.dwg import DWGParser

parser = DWGParser()

try:
    doc = parser.load_file("drawing.dxf")
    result = parser.parse_complete("drawing.dxf")
except FileNotFoundError:
    print("File not found")
except Exception as e:
    print(f"Error parsing file: {e}")
```

## Use Cases

### Use Case 1: Extract Room Dimensions

```python
from src.dwg import DWGParser
import re

parser = DWGParser()
result = parser.parse_complete("floor_plan.dxf")

# Find room dimensions from text
rooms = {}
for text_item in result['text']:
    content = text_item['content']
    # Look for room labels and dimensions
    if 'ROOM' in content.upper():
        rooms[content] = text_item['position']

# Find associated dimensions
for dim in result['dimensions']:
    measurement = dim.get('measurement')
    if measurement:
        print(f"Dimension: {measurement}")
```

### Use Case 2: Wall Detection and Analysis

```python
from src.dwg import DWGAnalyzer
import numpy as np

analyzer = DWGAnalyzer()
structural = analyzer.analyze_structural_elements("plan.dxf")

# Analyze walls
walls = structural['elements']['walls']

# Calculate total wall length
total_length = 0
for wall in walls:
    geom = wall['geometry']
    start = np.array(geom['start'])
    end = np.array(geom['end'])
    length = np.linalg.norm(end - start)
    total_length += length

print(f"Total wall length: {total_length:.2f} units")
```

### Use Case 3: Layer-based Export

```python
from src.dwg import DWGParser
import json

parser = DWGParser()
result = parser.parse_complete("drawing.dxf")

# Export data by layer
layer_data = {}

for layer_info in result['layers']:
    layer_name = layer_info['name']
    
    # Get geometry for this layer
    layer_geometry = {
        'lines': [
            line for line in result['geometry']['lines']
            if line['layer'] == layer_name
        ],
        'polylines': [
            poly for poly in result['geometry']['polylines']
            if poly['layer'] == layer_name
        ]
    }
    
    layer_data[layer_name] = {
        'info': layer_info,
        'geometry': layer_geometry
    }

# Save to JSON
with open('layer_export.json', 'w') as f:
    json.dump(layer_data, f, indent=2)
```

### Use Case 4: Combine DWG with OCR

```python
from src.dwg import DWGParser
from src.ocr import PaddleOCRProcessor

# Parse DWG to get structure
parser = DWGParser()
dwg_data = parser.parse_complete("plan.dxf")

# If you have a rasterized version, extract text with OCR
ocr = PaddleOCRProcessor()
ocr_data = ocr.extract_from_blueprint("plan_raster.jpg")

# Combine data
combined = {
    'dwg': dwg_data,
    'ocr': ocr_data,
    'text_comparison': {
        'dwg_text_count': len(dwg_data['text']),
        'ocr_text_count': len(ocr_data.get('labels', []))
    }
}

print(f"DWG text entities: {combined['text_comparison']['dwg_text_count']}")
print(f"OCR detected text: {combined['text_comparison']['ocr_text_count']}")
```

## API Reference

### DWGParser

**Methods:**

- `load_file(file_path)`: Load DXF/DWG file
- `get_metadata(doc)`: Extract metadata
- `get_layers(doc)`: Get layer information
- `get_entities_by_type(doc, entity_type, layer)`: Filter entities
- `extract_text(doc)`: Extract text entities
- `extract_dimensions(doc)`: Extract dimensions
- `extract_lines_and_polylines(doc)`: Extract line geometry
- `get_bounding_box(doc)`: Calculate drawing bounds
- `parse_complete(file_path)`: Complete parsing

### DWGAnalyzer

**Methods:**

- `analyze_structural_elements(file_path)`: Analyze structure
- `extract_building_info(file_path)`: High-level building info

## Advanced Topics

### 1. Block References

```python
# Extract block definitions
doc = parser.load_file("drawing.dxf")

for block in doc.blocks:
    if not block.name.startswith('*'):  # Skip paper space blocks
        print(f"Block: {block.name}")
        print(f"  Entities: {len(block)}")
```

### 2. Custom Entity Filtering

```python
def filter_horizontal_lines(doc, tolerance=5.0):
    """Get only horizontal lines"""
    lines = parser.get_entities_by_type(doc, "LINE")
    horizontal = []
    
    for line in lines:
        start = line.dxf.start
        end = line.dxf.end
        if abs(start.y - end.y) < tolerance:
            horizontal.append(line)
    
    return horizontal
```

### 3. Coordinate Transformation

```python
import numpy as np

def transform_to_world_coords(point, scale=1.0, offset=(0, 0)):
    """Transform drawing coordinates to world coordinates"""
    x, y = point
    return (x * scale + offset[0], y * scale + offset[1])

# Apply to all points
bbox = parser.get_bounding_box(doc)
scale = 1000.0 / bbox['width']  # Scale to 1000 units width
offset = (-bbox['min'][0], -bbox['min'][1])

for line in result['geometry']['lines']:
    line['start'] = transform_to_world_coords(line['start'], scale, offset)
    line['end'] = transform_to_world_coords(line['end'], scale, offset)
```

## Troubleshooting

### Issue: File Won't Load

```python
# Check DXF version compatibility
try:
    doc = ezdxf.readfile("drawing.dxf")
    print(f"DXF version: {doc.dxfversion}")
except ezdxf.DXFVersionError:
    print("Unsupported DXF version")
    # Try auditing and recovering
    doc = ezdxf.recover.readfile("drawing.dxf")
```

### Issue: Missing Entities

```python
# Check all entity types in file
doc = parser.load_file("drawing.dxf")
msp = doc.modelspace()

entity_types = {}
for entity in msp:
    etype = entity.dxftype()
    entity_types[etype] = entity_types.get(etype, 0) + 1

print("Entity types in file:")
for etype, count in sorted(entity_types.items()):
    print(f"  {etype}: {count}")
```

### Issue: Coordinate System Problems

```python
# Normalize all coordinates to positive values
bbox = parser.get_bounding_box(doc)
offset_x = -bbox['min'][0] if bbox['min'][0] < 0 else 0
offset_y = -bbox['min'][1] if bbox['min'][1] < 0 else 0

print(f"Apply offset: ({offset_x}, {offset_y})")
```

## Next Steps

- Read [Defect Detection Guide](DEFECT_DETECTION.md)
- Read [LLM Integration Guide](LLM_INTEGRATION.md)
- Explore sample DXF files in `data/samples/`
