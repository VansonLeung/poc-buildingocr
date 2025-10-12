# 🏗️ Structural Integrity Analysis

## Overview

The Building OCR POC now includes **Structural Integrity Analysis** for DWG/DXF files. This advanced feature automatically detects structural defects, code compliance issues, and provides actionable recommendations for building plans.

## Features

### 1. Comprehensive Defect Detection

The system analyzes CAD drawings for the following types of structural issues:

#### Column Analysis
- **Excessive Column Spacing**: Detects columns spaced more than 6.0m apart
- **Missing Columns**: Identifies areas lacking structural support
- **Alignment Issues**: Checks for misaligned column placement
- **Severity**: CRITICAL if spacing > 8m, HIGH if spacing > 6m

#### Beam Analysis
- **Excessive Beam Spans**: Flags beams spanning more than 8.0m without support
- **Unsupported Spans**: Detects beams lacking adequate column support
- **Structural Risk**: Identifies potential deflection and failure points
- **Severity**: CRITICAL for spans > 10m, HIGH for spans > 8m

#### Wall Integrity
- **Discontinuities**: Detects gaps or breaks in wall lines
- **Thickness Issues**: Checks for walls thinner than 0.15m (minimum code)
- **Connection Problems**: Identifies walls not properly connected to structure
- **Alignment**: Verifies wall straightness and proper corners

#### Geometry Quality
- **Overlapping Elements**: Finds duplicate or overlapping structural elements
- **Gaps**: Detects unintentional gaps in the geometry
- **Misalignments**: Checks for elements not properly aligned
- **Drawing Errors**: Identifies common CAD drafting mistakes

### 2. Building Code Compliance

The analyzer enforces standard building code requirements:

| Parameter | Threshold | Severity |
|-----------|-----------|----------|
| Maximum Beam Span | 8.0m | CRITICAL if exceeded |
| Maximum Column Spacing | 6.0m | HIGH if exceeded |
| Minimum Wall Thickness | 0.15m (150mm) | MEDIUM if below |
| Wall Continuity | 95% minimum | HIGH if gaps detected |
| Geometry Quality | 90% minimum | MEDIUM if issues found |

### 3. Severity Classification

Defects are categorized into four severity levels:

#### 🔴 CRITICAL
- Immediate structural safety concerns
- Major code violations
- Examples:
  - Beam spans > 10m without support
  - Load-bearing wall discontinuities
  - Structural collapse risks

#### 🟠 HIGH
- Significant structural concerns
- Code compliance issues
- Examples:
  - Column spacing > 6m
  - Beam spans > 8m
  - Major alignment issues

#### 🟡 MEDIUM
- Moderate concerns
- Design improvements needed
- Examples:
  - Thin walls (< 150mm)
  - Minor gaps or overlaps
  - Suboptimal column placement

#### ⚪ LOW
- Minor issues
- Best practice recommendations
- Examples:
  - Unnecessary layers
  - Documentation issues
  - Optimization opportunities

### 4. Overall Risk Assessment

The system provides an overall structural status:

- **🔴 CRITICAL**: Immediate attention required, building cannot proceed
- **🟠 HIGH RISK**: Significant concerns, major revisions needed
- **🟡 MODERATE**: Some issues to address, minor revisions recommended
- **🟢 ACCEPTABLE**: No major structural concerns detected

## Usage

### GUI Interface (app_gui.py)

1. Launch the GUI:
   ```bash
   python app_gui.py
   ```

2. Navigate to **Tab 3: "🏛️ DWG/DXF Analysis"**

3. Upload a DXF or DWG file (DXF format supported currently)

4. Click **"Analyze"**

5. Review the analysis report showing:
   - Overall structural status
   - Defect summary with counts
   - Detailed list of critical and high-priority defects
   - Warnings and recommendations
   - Structural metrics
   - Building statistics

### CLI Interface (app.py)

1. Run the CLI:
   ```bash
   python app.py
   ```

2. Select **"5. 🏛️ Parse DWG/DXF File"**

3. Enter the path to your DXF file

4. The system will display:
   - Parsing results
   - Structural element counts
   - Integrity analysis with severity-coded defects
   - Top recommendations
   - Structural metrics
   - Full JSON report saved to `data/outputs/dwg_complete_analysis.json`

### Python API

```python
from src.dwg import DWGParser, DWGAnalyzer, StructuralIntegrityAnalyzer

# Parse the DXF file
parser = DWGParser()
parsed_data = parser.parse_complete('path/to/building.dxf')

# Analyze structural elements
analyzer = DWGAnalyzer()
structural_analysis = analyzer.analyze_structural_elements('path/to/building.dxf')

# Analyze structural integrity
integrity_analyzer = StructuralIntegrityAnalyzer()
integrity_result = integrity_analyzer.analyze_structural_integrity(
    parsed_data,
    structural_analysis
)

# Access results
print(f"Overall Status: {integrity_result['overall_status']}")
print(f"Critical Defects: {integrity_result['defect_summary']['critical']}")

for defect in integrity_result['defects']:
    print(f"{defect['severity'].upper()}: {defect['description']}")

for recommendation in integrity_result['recommendations']:
    print(f"Recommendation: {recommendation}")
```

## Analysis Output

### Report Structure

The analysis generates a comprehensive report with:

```json
{
  "overall_status": "HIGH RISK",
  "defect_summary": {
    "critical": 2,
    "high": 5,
    "medium": 3,
    "low": 1
  },
  "defects": [
    {
      "severity": "critical",
      "type": "Excessive Beam Span",
      "description": "Beam spanning 12.5m exceeds maximum safe span (8.0m)",
      "location": "Grid A-C, Level 2",
      "recommendation": "Add intermediate column support or use deeper beam section"
    }
  ],
  "warnings": [
    "3 walls detected with thickness below code minimum (150mm)"
  ],
  "recommendations": [
    "Add structural column at grid intersection B2",
    "Increase beam depth at spans > 8m",
    "Review and correct wall discontinuities"
  ],
  "structural_metrics": {
    "average_column_spacing": 5.8,
    "max_beam_span": 12.5,
    "wall_continuity_score": 87.3,
    "geometry_quality_score": 92.1
  }
}
```

## Interpretation Guide

### Understanding Defect Counts

- **Critical = 0**: Excellent, no major structural issues
- **Critical > 0**: IMMEDIATE ACTION REQUIRED - do not proceed with construction
- **High = 0-2**: Acceptable, minor attention needed
- **High > 5**: Significant structural review required
- **Medium = 0-5**: Normal range for preliminary designs
- **Medium > 10**: Consider design optimization

### Structural Metrics

#### Average Column Spacing
- **< 5m**: Conservative, good structural support
- **5-6m**: Acceptable range
- **> 6m**: Review required, add intermediate columns

#### Maximum Beam Span
- **< 6m**: Safe, no concerns
- **6-8m**: Acceptable with proper beam sizing
- **8-10m**: High priority review, specialized design needed
- **> 10m**: Critical, requires immediate attention

#### Wall Continuity Score
- **> 95%**: Excellent
- **90-95%**: Good
- **85-90%**: Acceptable, minor gaps
- **< 85%**: Review required, significant discontinuities

#### Geometry Quality Score
- **> 95%**: Clean drawing, minimal issues
- **90-95%**: Good quality
- **85-90%**: Some cleanup needed
- **< 85%**: Drawing quality issues, review CAD file

## Best Practices

### Before Analysis
1. Ensure DXF file is properly structured with standard layers
2. Use consistent naming conventions (WALL, COLUMN, BEAM, etc.)
3. Verify all structural elements are on correct layers
4. Remove unnecessary sketch lines or annotations

### During Analysis
1. Review ALL critical defects immediately
2. Address high-priority issues before proceeding
3. Use recommendations as guidance for revisions
4. Compare structural metrics to project requirements

### After Analysis
1. Save the JSON report for documentation
2. Create a revision plan based on defects found
3. Re-analyze after making corrections
4. Track improvements in structural metrics

## Limitations

Current implementation has the following limitations:

1. **File Format**: Currently supports DXF files only (DWG support planned)
2. **2D Analysis**: Analyzes 2D floor plans (3D analysis not yet implemented)
3. **Standard Codes**: Uses general building codes (region-specific codes may vary)
4. **Material Properties**: Does not account for specific material strengths
5. **Load Analysis**: No live/dead load calculations (structural engineering required)

## Technical Details

### Algorithm Overview

1. **Parsing Phase**
   - Extract all entities from DXF file
   - Classify by layer and geometry type
   - Build spatial index for quick lookup

2. **Structural Element Detection**
   - Identify walls, columns, beams from layers and geometry
   - Calculate dimensions and positions
   - Build connectivity map

3. **Defect Detection**
   - Column spacing analysis using spatial algorithms
   - Beam span calculation with support detection
   - Wall continuity using line segment analysis
   - Geometry anomaly detection with overlap/gap checks

4. **Code Compliance Check**
   - Compare measurements against thresholds
   - Categorize violations by severity
   - Generate specific recommendations

5. **Reporting**
   - Aggregate defects by severity
   - Calculate structural metrics
   - Determine overall risk status
   - Format user-friendly report

### Customization

Thresholds can be adjusted in `src/dwg/structural_analyzer.py`:

```python
class StructuralIntegrityAnalyzer:
    def __init__(self):
        # Adjust these values for your requirements
        self.MAX_BEAM_SPAN = 8.0  # meters
        self.MAX_COLUMN_SPACING = 6.0  # meters
        self.MIN_WALL_THICKNESS = 0.15  # meters
        self.GEOMETRY_TOLERANCE = 0.1  # meters
```

## Examples

### Sample Building Plan

A sample DXF file is provided: `data/samples/sample_building_plan.dxf`

This file contains:
- 10m × 8m rectangular building
- 4 rooms with walls
- 6 structural columns
- Multiple layers (WALLS, COLUMNS, DIMENSIONS, etc.)
- Intentional spacing variations for testing

Run analysis on this file to see the system in action:

```bash
python app_gui.py
# Upload data/samples/sample_building_plan.dxf in Tab 3
```

### Expected Results

The sample file should show:
- Overall Status: MODERATE to ACCEPTABLE
- Some column spacing variations
- Wall continuity issues (if any)
- Recommendations for optimization

## Future Enhancements

Planned improvements include:

1. **DWG File Support**: Native DWG parsing (currently uses DXF)
2. **3D Analysis**: Multi-story building analysis with floor-to-floor connections
3. **Load Calculations**: Basic dead load and live load estimation
4. **Regional Codes**: Support for different building codes (IBC, Eurocode, etc.)
5. **Material Database**: Material-specific strength and deflection checks
6. **Seismic Analysis**: Basic seismic resistance checks
7. **Export Reports**: PDF/Word report generation
8. **Visualization**: 2D/3D visualization of detected defects
9. **Comparison Mode**: Before/after analysis for revisions
10. **AI Enhancement**: ML-based pattern recognition for complex defects

## Support & Troubleshooting

### Common Issues

**Q: "No structural layers identified"**
- Check that your DXF file uses standard layer names (WALL, COLUMN, BEAM)
- Ensure structural elements are on separate layers
- Try re-exporting from your CAD software with layer organization

**Q: "Too many false positives"**
- Adjust thresholds in `structural_analyzer.py`
- Ensure drawing units are set correctly (meters)
- Clean up sketch lines and construction geometry

**Q: "Missing defects in report"**
- Verify all structural elements are on proper layers
- Check that elements are closed polylines or connected lines
- Ensure drawing scale is correct

### Getting Help

For issues or questions:
1. Check the logs: `logs/app.log`
2. Review the JSON output: `data/outputs/dwg_complete_analysis.json`
3. Test with sample file: `data/samples/sample_building_plan.dxf`
4. Enable debug logging in the code

## License & Credits

This structural integrity analysis feature is part of the Building OCR POC project.

**Developed by**: GitHub Copilot AI Assistant
**License**: Same as main project
**Version**: 1.0.0
**Last Updated**: 2025-10-12

## References

- **Building Codes**: International Building Code (IBC) 2021
- **Structural Standards**: ASCE 7 (Minimum Design Loads)
- **CAD Standards**: AutoCAD DXF Reference
- **Python Libraries**: ezdxf for DXF parsing

---

For more information, see the main [README.md](README.md) file.
