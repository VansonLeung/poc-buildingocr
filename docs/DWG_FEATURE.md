# DWG/DXF Analysis Feature

## Overview

The Building Defect Detection POC now includes **full DWG/DXF analysis** capabilities integrated into the GUI application. This feature allows you to upload CAD drawings and extract structural information, layer details, and geometry data.

## ✅ What's Implemented

### Core Features

1. **DXF File Parsing** ✅
   - Read DXF files (all versions)
   - Extract layer information
   - Parse geometry entities
   - Extract text and dimensions
   - Calculate drawing extents

2. **Structural Element Detection** ✅
   - Automatic identification of structural layers
   - Wall extraction
   - Column detection
   - Beam identification
   - Element counting and statistics

3. **GUI Integration** ✅
   - New "📐 DWG/DXF Analysis" tab
   - File upload interface (.dxf, .dwg)
   - Comprehensive analysis report
   - JSON export of analysis data

## 🚀 How to Use

### Step 1: Prepare Your File

**Supported Formats:**
- ✅ DXF (all versions) - Recommended
- ⚠️ DWG (requires conversion to DXF)

**Best Practices:**
```
Export Settings:
- Format: DXF R2010 or R2018
- Units: Metric or Imperial
- Include: All layers, blocks, and text
```

**Layer Naming for Structural Detection:**

The system automatically identifies structural layers by keywords:
- `WALL`, `WALLS`, `A-WALL`
- `COLUMN`, `COLUMNS`, `S-COLUMN`
- `BEAM`, `BEAMS`, `S-BEAM`
- `SLAB`, `FOUNDATION`, `STRUCT`
- `GRID`, `AXIS`, `BEARING`

### Step 2: Upload to GUI

1. Open the GUI: http://localhost:7860
2. Navigate to **"📐 DWG/DXF Analysis"** tab
3. Click **"Upload DWG/DXF File"**
4. Select your `.dxf` or `.dwg` file
5. Click **"📐 Analyze Drawing"**

### Step 3: Review Results

The analysis provides:

**File Information:**
- Filename and DXF version
- Unit system
- Layer count
- Total entity count

**Layer Details:**
- Layer names and colors
- Visibility status
- First 10 layers displayed

**Geometry Summary:**
- Line count
- Circle count
- Arc count
- Polyline count
- Text entity count

**Structural Elements:**
- Wall count
- Column count
- Beam count
- Identified structural layers

**Drawing Extents:**
- Min/Max coordinates
- Width and height

**Output:**
- Formatted report in GUI
- JSON file: `data/outputs/dwg_analysis.json`

## 📊 Sample Output

```markdown
## 📐 DWG/DXF Analysis Results

### File Information
- **Filename**: sample_building_plan.dxf
- **DXF Version**: AC1024
- **Units**: 0
- **Layers**: 5
- **Total Entities**: 45

### Layer Information
1. **WALLS** - Color: 1, On: ✅
2. **COLUMNS** - Color: 3, On: ✅
3. **DIMENSIONS** - Color: 7, On: ✅
4. **TEXT** - Color: 5, On: ✅
5. **GRID** - Color: 8, On: ✅

### Geometry Summary
- **Lines**: 25
- **Circles**: 6
- **Arcs**: 0
- **Polylines**: 0
- **Text Entities**: 5

### Structural Elements
- **Walls**: 10
- **Columns**: 6
- **Beams**: 8

### Structural Layers Identified
- WALLS
- COLUMNS

### Drawing Extents
- **Min**: (0.00, 0.00)
- **Max**: (10.00, 8.00)
- **Width**: 10.00
- **Height**: 8.00
```

## 🧪 Testing

### Use Sample File

We've created a sample building floor plan for testing:

```bash
# Generate sample DXF
cd /Users/user/Desktop/poc_buildingocr
venv/bin/python create_sample_dxf.py

# File created at: data/samples/sample_building_plan.dxf
```

**Sample File Details:**
- 10m x 8m building
- 4 rooms
- 6 columns
- 5 layers (WALLS, COLUMNS, DIMENSIONS, TEXT, GRID)
- Interior walls and grid lines

### Upload and Test

1. Run GUI: `venv/bin/python app_gui.py`
2. Go to "📐 DWG/DXF Analysis" tab
3. Upload: `data/samples/sample_building_plan.dxf`
4. Click "📐 Analyze Drawing"
5. View comprehensive analysis

## 🛠️ Technical Details

### Architecture

```
app_gui.py
├── run_dwg_analysis()          # Main analysis function
└── Uses:
    ├── DWGParser               # Parse DXF files
    │   ├── load_file()         # Read DXF
    │   ├── get_metadata()      # Extract metadata
    │   ├── get_layers()        # Layer information
    │   └── parse_complete()    # Full parsing
    └── DWGAnalyzer             # Analyze structure
        ├── analyze_structural_elements()
        ├── _identify_structural_layers()
        ├── _extract_walls()
        ├── _extract_columns()
        └── _extract_beams()
```

### File Processing Flow

```
User uploads DXF file
        ↓
Save to: data/temp/uploaded_drawing.dxf
        ↓
DWGParser.parse_complete()
    ├── Load file with ezdxf
    ├── Extract metadata
    ├── Get layers
    ├── Parse geometry (lines, circles, arcs, polylines)
    ├── Extract text and dimensions
    └── Calculate bounding box
        ↓
DWGAnalyzer.analyze_structural_elements()
    ├── Identify structural layers (by keywords)
    ├── Extract walls (from lines)
    ├── Extract columns (from circles/polylines)
    └── Extract beams (from horizontal lines)
        ↓
Format results and display in GUI
        ↓
Save JSON to: data/outputs/dwg_analysis.json
```

## 📁 Output Files

### JSON Structure

```json
{
  "parsed_data": {
    "metadata": {
      "filename": "sample_building_plan.dxf",
      "dxf_version": "AC1024",
      "layer_count": 5,
      "modelspace_entity_count": 45
    },
    "layers": [...],
    "geometry": {
      "lines": [...],
      "circles": [...],
      "arcs": [...],
      "polylines": [...]
    },
    "text": [...],
    "dimensions": [...],
    "bounding_box": {
      "min": [0, 0],
      "max": [10, 8],
      "width": 10,
      "height": 8
    }
  },
  "structural_analysis": {
    "structural_layers": ["WALLS", "COLUMNS"],
    "elements": {
      "walls": [...],
      "columns": [...],
      "beams": [...]
    },
    "statistics": {
      "wall_count": 10,
      "column_count": 6,
      "beam_count": 8
    }
  }
}
```

## ⚠️ Limitations & Known Issues

### Current Limitations

1. **DWG Support**: Native DWG files require conversion to DXF
   - Use AutoCAD, LibreCAD, or online converters
   - Export as DXF R2010 or R2018

2. **Structural Detection**: Basic heuristics
   - Relies on layer naming conventions
   - May miss elements on non-standard layers
   - Complex geometries may not be identified

3. **3D Support**: Currently 2D only
   - 3D DXF files will have 2D projection analyzed
   - Z-coordinates are parsed but not utilized

4. **File Size**: Large files (>50MB) may be slow
   - Consider simplifying drawings
   - Remove unnecessary layers before upload

### Known Issues

- Block references not yet fully expanded
- Some polyline types may not be detected as columns
- Dimension extraction is basic (may miss custom dimensions)

## 🔧 Troubleshooting

### Error: "Failed to load file"

**Solution:**
```bash
# Check file validity
venv/bin/python -c "
import ezdxf
doc = ezdxf.readfile('your_file.dxf')
print(f'DXF version: {doc.dxfversion}')
"

# Convert if needed (DWG to DXF)
# Use AutoCAD: SAVEAS -> DXF
# Or use online converter: cloudconvert.com
```

### Error: "No structural layers identified"

**Solution:**
1. Check layer names in your CAD software
2. Rename layers to include keywords:
   - `WALL`, `COLUMN`, `BEAM`, `STRUCT`
3. Re-export and try again

### Slow Processing

**Solution:**
1. Simplify drawing (remove decoration layers)
2. Keep only structural elements
3. Export region of interest only
4. Use DXF R12 format for smaller file size

## 🚀 Future Enhancements

### Planned Features

- [ ] 3D model support and visualization
- [ ] Advanced structural element detection (ML-based)
- [ ] Block reference expansion
- [ ] Drawing comparison (overlay two plans)
- [ ] Export to other formats (SVG, PNG)
- [ ] Interactive 3D viewer in GUI
- [ ] Clash detection between elements
- [ ] Material properties extraction
- [ ] Cost estimation based on elements

## 📚 Additional Resources

- [ezdxf Documentation](https://ezdxf.readthedocs.io/)
- [DXF Reference](https://help.autodesk.com/view/OARX/2021/ENU/)
- [AutoCAD Layer Standards](https://www.cad-notes.com/autocad-layer-naming-standards/)

## 💡 Tips

1. **Layer Naming**: Use standard naming conventions
   ```
   Good: A-WALL, S-COLUMN, STRUCT-BEAM
   Bad: Layer1, New Layer, Drawing Layer
   ```

2. **Export Settings**: Always use DXF R2010+ for compatibility

3. **File Preparation**: Clean up unnecessary layers before export

4. **Testing**: Use sample file first to understand output format

---

**Status**: ✅ Fully Implemented and Tested  
**Last Updated**: October 12, 2025  
**Version**: POC v1.2
