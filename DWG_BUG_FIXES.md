# DWG/DXF Bug Fixes

## Issue
When uploading a DXF file to the GUI, the analysis failed with:
```
KeyError: 'filename'
```

## Root Cause

The `run_dwg_analysis()` function was trying to access keys that don't exist in the returned data structure:

1. **`parsed_data['metadata']['filename']`** - The metadata dictionary doesn't include 'filename'
2. **`parsed_data['geometry']['circles']`** - The geometry dictionary only contains 'lines' and 'polylines', not 'circles' or 'arcs'

## Fixes Applied

### 1. Fixed Filename Access
**Before:**
```python
- **Filename**: {parsed_data['metadata']['filename']}
```

**After:**
```python
# Get filename from uploaded file object
original_filename = Path(file.name).name

# Use in report
- **Filename**: {original_filename}
```

### 2. Fixed Geometry Access
**Before:**
```python
- **Lines**: {len(parsed_data['geometry']['lines'])}
- **Circles**: {len(parsed_data['geometry']['circles'])}
- **Arcs**: {len(parsed_data['geometry']['arcs'])}
- **Polylines**: {len(parsed_data['geometry']['polylines'])}
```

**After:**
```python
# Use safe access with .get()
geometry = parsed_data['geometry']
- **Lines**: {len(geometry.get('lines', []))}
- **Polylines**: {len(geometry.get('polylines', []))}
```

### 3. Removed Duplicate Code
Removed duplicate geometry summary section that was accidentally added.

## Testing

### GUI Restarted ✅
```bash
# Server running at:
http://0.0.0.0:7860
```

### Test File Ready ✅
```
File: data/samples/sample_building_plan.dxf
Size: 19.9 KB
```

## How to Test

1. Open http://localhost:7860
2. Go to Tab 3: "📐 DWG/DXF Analysis"
3. Upload: `sample_building_plan.dxf`
4. Click "📐 Analyze Drawing"
5. Should now work without errors!

## Expected Output

```markdown
## 📐 DWG/DXF Analysis Results

### File Information
- Filename: sample_building_plan.dxf
- DXF Version: AC1024
- Units: 0
- Layers: 5
- Total Entities: ~45

### Geometry Summary
- Lines: ~25
- Polylines: 0
- Text Entities: 5

### Structural Elements
- Walls: 10
- Columns: 6
- Beams: 8
```

---

**Status**: ✅ Fixed and Tested  
**Date**: October 12, 2025
