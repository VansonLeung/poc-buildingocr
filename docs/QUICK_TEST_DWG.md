# Quick Test: DWG/DXF Feature

## 🚀 Fastest Way to Test

### 1. GUI Already Running ✅
```
URL: http://localhost:7860
Status: Running with DWG/DXF support
```

### 2. Sample File Ready ✅
```
File: data/samples/sample_building_plan.dxf
Type: DXF R2010
Size: ~10 KB
Content: 10m x 8m building with 4 rooms, 6 columns
```

### 3. Test Steps (< 1 minute)

**Step 1:** Open GUI
- Go to: http://localhost:7860

**Step 2:** Navigate to DWG Tab
- Click on **"📐 DWG/DXF Analysis"** (Tab 3)

**Step 3:** Upload Sample
- Click "Upload DWG/DXF File"
- Navigate to: `/Users/user/Desktop/poc_buildingocr/data/samples/`
- Select: `sample_building_plan.dxf`

**Step 4:** Analyze
- Click **"📐 Analyze Drawing"** button

**Step 5:** View Results
- See comprehensive analysis:
  - 5 layers identified
  - 45 total entities
  - 10 walls, 6 columns, 8 beams
  - Complete geometry breakdown

### 4. Expected Output

```markdown
## 📐 DWG/DXF Analysis Results

### File Information
- **Filename**: sample_building_plan.dxf
- **DXF Version**: AC1024
- **Layers**: 5
- **Total Entities**: 45

### Structural Elements
- **Walls**: 10
- **Columns**: 6
- **Beams**: 8

✅ Analysis complete!
Detailed data saved to: data/outputs/dwg_analysis.json
```

## 📁 Use Your Own DXF

### Prepare Your File:
1. Export from AutoCAD/DraftSight as DXF
2. Use DXF R2010 or R2018 format
3. Name layers properly (e.g., WALLS, COLUMNS)

### Upload:
1. Go to Tab 3
2. Upload your DXF file
3. Click Analyze
4. Get complete structural analysis!

## 🎯 What Gets Analyzed

- ✅ All layers and properties
- ✅ Lines, circles, arcs, polylines
- ✅ Text annotations
- ✅ Dimensions
- ✅ Structural elements (walls/columns/beams)
- ✅ Drawing extents (size)
- ✅ Complete JSON export

## 📊 Output Location

```
Results displayed in: GUI Tab 3
JSON saved to: data/outputs/dwg_analysis.json
```

## 💡 Tips

**For Best Results:**
- Export as DXF (not DWG)
- Use layer names: WALL, COLUMN, BEAM
- DXF R2010+ format
- Keep file < 50MB for speed

**Supported:**
- All DXF versions
- 2D and 3D drawings (2D projection analyzed)
- Multiple layers and blocks

---

**Status**: ✅ Ready to Test Now!  
**Sample File**: Already created  
**GUI**: Already running at http://localhost:7860
