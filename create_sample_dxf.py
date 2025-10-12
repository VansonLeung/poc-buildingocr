"""
Create a sample DXF file for testing DWG/DXF analysis feature
"""

import ezdxf
from pathlib import Path

def create_sample_building_plan():
    """Create a sample building floor plan DXF"""
    
    # Create a new DXF document
    doc = ezdxf.new('R2010')  # DXF R2010 format
    
    # Get the modelspace
    msp = doc.modelspace()
    
    # Create layers
    doc.layers.new('WALLS', dxfattribs={'color': 1})  # Red
    doc.layers.new('COLUMNS', dxfattribs={'color': 3})  # Green
    doc.layers.new('DIMENSIONS', dxfattribs={'color': 7})  # White
    doc.layers.new('TEXT', dxfattribs={'color': 5})  # Blue
    doc.layers.new('GRID', dxfattribs={'color': 8})  # Gray
    
    # Draw exterior walls (10m x 8m building)
    walls = [
        ((0, 0), (10, 0)),      # Bottom wall
        ((10, 0), (10, 8)),     # Right wall
        ((10, 8), (0, 8)),      # Top wall
        ((0, 8), (0, 0)),       # Left wall
    ]
    
    for start, end in walls:
        msp.add_line(start, end, dxfattribs={'layer': 'WALLS'})
    
    # Draw interior walls
    interior_walls = [
        ((5, 0), (5, 8)),       # Vertical divider
        ((0, 4), (5, 4)),       # Horizontal divider left
        ((5, 4), (10, 4)),      # Horizontal divider right
    ]
    
    for start, end in interior_walls:
        msp.add_line(start, end, dxfattribs={'layer': 'WALLS'})
    
    # Add columns (represented as small circles)
    column_positions = [
        (1, 1), (9, 1), (9, 7), (1, 7),  # Corner columns
        (5, 1), (5, 7),                   # Middle columns
    ]
    
    for x, y in column_positions:
        msp.add_circle((x, y), radius=0.3, dxfattribs={'layer': 'COLUMNS'})
    
    # Add grid lines
    for i in range(11):
        msp.add_line((i, -0.5), (i, 8.5), dxfattribs={'layer': 'GRID'})
    
    for i in range(9):
        msp.add_line((-0.5, i), (10.5, i), dxfattribs={'layer': 'GRID'})
    
    # Add text annotations
    texts = [
        ((1, 2), "Room 1", 0.3),
        ((6.5, 2), "Room 2", 0.3),
        ((1, 5.5), "Room 3", 0.3),
        ((6.5, 5.5), "Room 4", 0.3),
        ((5, -1), "Sample Building Floor Plan", 0.4),
    ]
    
    for pos, text, height in texts:
        msp.add_text(
            text,
            dxfattribs={
                'layer': 'TEXT',
                'height': height,
                'insert': pos,
            }
        )
    
    # Add dimensions
    dim = msp.add_linear_dim(
        base=(5, -1.5),
        p1=(0, 0),
        p2=(10, 0),
        dimstyle='EZDXF',
        dxfattribs={'layer': 'DIMENSIONS'}
    )
    
    # Save the file
    output_dir = Path('data/samples')
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / 'sample_building_plan.dxf'
    
    doc.saveas(output_file)
    print(f"✅ Sample DXF file created: {output_file}")
    print(f"   - Layers: WALLS, COLUMNS, DIMENSIONS, TEXT, GRID")
    print(f"   - Building size: 10m x 8m")
    print(f"   - 4 rooms, 6 columns")
    
    return output_file


if __name__ == "__main__":
    create_sample_building_plan()
