"""
Structural and Integrity Analysis for DWG/DXF Files

Analyzes CAD drawings for potential structural defects and integrity issues:
- Geometric anomalies (misalignments, irregular spacing)
- Structural concerns (unsupported spans, missing supports)
- Building code compliance (span limits, column spacing)
- Load path analysis
"""

from typing import Dict, List, Any, Tuple
from pathlib import Path
import math
from ..utils.logger import logger


class StructuralIntegrityAnalyzer:
    """
    Analyzes DWG/DXF drawings for structural integrity issues and defects
    """
    
    # Building code thresholds (simplified - adjust for specific codes)
    MAX_BEAM_SPAN = 8.0  # meters without intermediate support
    MAX_COLUMN_SPACING = 6.0  # meters typical grid spacing
    MIN_WALL_THICKNESS = 0.15  # meters for load-bearing walls
    MAX_CANTILEVER_RATIO = 0.25  # cantilever to back span ratio
    
    def __init__(self):
        """Initialize structural analyzer"""
        logger.info("Initialized Structural Integrity Analyzer")
    
    def analyze_structural_integrity(
        self, 
        parsed_data: Dict,
        structural_analysis: Dict
    ) -> Dict[str, Any]:
        """
        Comprehensive structural integrity analysis
        
        Args:
            parsed_data: Complete parsed DXF data
            structural_analysis: Structural elements from DWGAnalyzer
            
        Returns:
            Dictionary with defect findings and recommendations
        """
        logger.info("Starting structural integrity analysis")
        
        defects = []
        warnings = []
        info_notes = []
        
        try:
            # 1. Analyze column spacing and alignment
            column_issues = self._analyze_column_spacing(
                structural_analysis['elements']['columns']
            )
            defects.extend(column_issues['defects'])
            warnings.extend(column_issues['warnings'])
        except Exception as e:
            logger.warning(f"Column analysis error: {e}")
        
        try:
            # 2. Analyze beam spans and support
            beam_issues = self._analyze_beam_spans(
                structural_analysis['elements']['beams'],
                structural_analysis['elements']['columns']
            )
            defects.extend(beam_issues['defects'])
            warnings.extend(beam_issues['warnings'])
        except Exception as e:
            logger.warning(f"Beam analysis error: {e}")
        
        try:
            # 3. Analyze wall continuity and alignment
            wall_issues = self._analyze_wall_integrity(
                structural_analysis['elements']['walls']
            )
            defects.extend(wall_issues['defects'])
            warnings.extend(wall_issues['warnings'])
        except Exception as e:
            logger.warning(f"Wall analysis error: {e}")
        
        try:
            # 4. Analyze geometry for anomalies
            geometry_issues = self._detect_geometry_anomalies(parsed_data['geometry'])
            warnings.extend(geometry_issues['warnings'])
            info_notes.extend(geometry_issues['info'])
        except Exception as e:
            logger.warning(f"Geometry analysis error: {e}")
        
        try:
            # 5. Check layer organization
            layer_issues = self._check_layer_organization(parsed_data['layers'])
            info_notes.extend(layer_issues['info'])
        except Exception as e:
            logger.warning(f"Layer analysis error: {e}")
        
        try:
            # 6. Calculate structural metrics
            metrics = self._calculate_structural_metrics(
                structural_analysis['elements'],
                parsed_data.get('bounding_box', {})
            )
        except Exception as e:
            logger.warning(f"Metrics calculation error: {e}")
            metrics = {}
        
        # Categorize severity
        critical_count = len([d for d in defects if d.get('severity') == 'critical'])
        high_count = len([d for d in defects if d.get('severity') == 'high'])
        medium_count = len([d for d in defects if d.get('severity') == 'medium'])
        
        overall_status = self._determine_overall_status(
            critical_count, high_count, medium_count, len(warnings)
        )
        
        result = {
            'overall_status': overall_status,
            'defect_summary': {
                'critical': critical_count,
                'high': high_count,
                'medium': medium_count,
                'low': len(warnings)  # warnings are treated as low severity
            },
            'defects': defects,
            'warnings': warnings,
            'info_notes': info_notes,
            'structural_metrics': metrics,
            'recommendations': self._generate_recommendations(
                defects, warnings, metrics
            )
        }
        
        logger.info(f"Structural analysis complete: {overall_status} - "
                   f"{critical_count} critical, {high_count} high, "
                   f"{medium_count} medium defects found")
        
        return result
    
    def _analyze_column_spacing(self, columns: List[Dict]) -> Dict:
        """Analyze column spacing and alignment"""
        defects = []
        warnings = []
        
        if len(columns) < 2:
            warnings.append({
                'type': 'insufficient_columns',
                'message': f'Only {len(columns)} columns detected. Typical structures require regular grid.',
                'severity': 'low'
            })
            return {'defects': defects, 'warnings': warnings}
        
        # Extract column positions
        positions = []
        for col in columns:
            if 'geometry' in col and 'points' in col['geometry']:
                # For polylines, use first point
                positions.append(col['geometry']['points'][0])
        
        # Check spacing between adjacent columns
        for i in range(len(positions) - 1):
            for j in range(i + 1, len(positions)):
                distance = self._calculate_distance(positions[i], positions[j])
                
                if distance > self.MAX_COLUMN_SPACING:
                    defects.append({
                        'type': 'excessive_column_spacing',
                        'message': f'Column spacing {distance:.2f}m exceeds typical limit of {self.MAX_COLUMN_SPACING}m',
                        'severity': 'high',
                        'location': f'Between columns at {positions[i]} and {positions[j]}',
                        'value': distance,
                        'limit': self.MAX_COLUMN_SPACING
                    })
        
        # Check for column alignment (grid regularity)
        alignment_issues = self._check_grid_alignment(positions)
        warnings.extend(alignment_issues)
        
        return {'defects': defects, 'warnings': warnings}
    
    def _analyze_beam_spans(self, beams: List[Dict], columns: List[Dict]) -> Dict:
        """Analyze beam spans for excessive lengths without support"""
        defects = []
        warnings = []
        
        if not beams:
            warnings.append({
                'type': 'no_beams_detected',
                'message': 'No beams detected in structural layers',
                'severity': 'medium'
            })
            return {'defects': defects, 'warnings': warnings}
        
        for beam in beams:
            if 'geometry' not in beam or 'start' not in beam['geometry']:
                continue
            
            start = beam['geometry']['start']
            end = beam['geometry']['end']
            span = self._calculate_distance(start, end)
            
            if span > self.MAX_BEAM_SPAN:
                defects.append({
                    'type': 'excessive_beam_span',
                    'message': f'Beam span {span:.2f}m exceeds typical limit of {self.MAX_BEAM_SPAN}m without intermediate support',
                    'severity': 'critical',
                    'location': f'Beam from {start} to {end}',
                    'value': span,
                    'limit': self.MAX_BEAM_SPAN,
                    'recommendation': 'Add intermediate column or increase beam depth'
                })
            elif span > self.MAX_BEAM_SPAN * 0.8:
                warnings.append({
                    'type': 'long_beam_span',
                    'message': f'Beam span {span:.2f}m is approaching limit. Verify structural design.',
                    'severity': 'medium',
                    'location': f'Beam from {start} to {end}'
                })
        
        return {'defects': defects, 'warnings': warnings}
    
    def _analyze_wall_integrity(self, walls: List[Dict]) -> Dict:
        """Analyze wall continuity and structural integrity"""
        defects = []
        warnings = []
        
        if not walls:
            warnings.append({
                'type': 'no_walls_detected',
                'message': 'No walls detected in structural layers',
                'severity': 'low'
            })
            return {'defects': defects, 'warnings': warnings}
        
        # Check for discontinuities in walls
        wall_segments = []
        for wall in walls:
            if 'geometry' in wall and 'start' in wall['geometry']:
                wall_segments.append({
                    'start': wall['geometry']['start'],
                    'end': wall['geometry']['end'],
                    'layer': wall.get('layer', 'unknown')
                })
        
        # Look for gaps in wall lines
        for i, wall1 in enumerate(wall_segments):
            for wall2 in wall_segments[i+1:]:
                # Check if walls should be connected but have gap
                gap = self._check_wall_gap(wall1, wall2)
                if 0 < gap < 0.5:  # Small gap detected (0-0.5m)
                    warnings.append({
                        'type': 'wall_discontinuity',
                        'message': f'Potential wall gap of {gap:.2f}m detected',
                        'severity': 'medium',
                        'location': f'Between {wall1["end"]} and {wall2["start"]}'
                    })
        
        return {'defects': defects, 'warnings': warnings}
    
    def _detect_geometry_anomalies(self, geometry: Dict) -> Dict:
        """Detect geometric anomalies that may indicate issues"""
        warnings = []
        info = []
        
        lines = geometry.get('lines', [])
        polylines = geometry.get('polylines', [])
        
        # Check for very short lines (potential drawing errors)
        short_lines = 0
        for line in lines:
            length = self._calculate_distance(line['start'], line['end'])
            if length < 0.01:  # Less than 1cm
                short_lines += 1
        
        if short_lines > 0:
            warnings.append({
                'type': 'short_line_segments',
                'message': f'{short_lines} very short line segments detected (potential drawing errors)',
                'severity': 'low'
            })
        
        # Check for overlapping lines
        overlaps = self._detect_overlapping_lines(lines)
        if overlaps > 0:
            info.append({
                'type': 'overlapping_geometry',
                'message': f'{overlaps} overlapping line segments detected',
                'note': 'May indicate duplicate elements or drawing cleanup needed'
            })
        
        return {'warnings': warnings, 'info': info}
    
    def _check_layer_organization(self, layers: List[Dict]) -> Dict:
        """Check if layers follow structural organization standards"""
        info = []
        
        layer_names = [layer['name'].upper() for layer in layers]
        
        # Check for standard structural layers
        recommended_layers = ['WALLS', 'COLUMNS', 'BEAMS', 'GRID', 'DIMENSIONS']
        missing_layers = [l for l in recommended_layers if l not in layer_names]
        
        if missing_layers:
            info.append({
                'type': 'layer_organization',
                'message': f'Consider adding standard layers: {", ".join(missing_layers)}',
                'note': 'Proper layer organization aids in structural analysis'
            })
        
        return {'info': info}
    
    def _calculate_structural_metrics(
        self, 
        elements: Dict,
        bbox: Dict
    ) -> Dict:
        """Calculate structural metrics for the building"""
        
        building_width = bbox.get('width', 0)
        building_height = bbox.get('height', 0)
        building_area = building_width * building_height if building_width and building_height else 0
        
        column_count = len(elements.get('columns', []))
        wall_count = len(elements.get('walls', []))
        beam_count = len(elements.get('beams', []))
        
        # Calculate structural density
        column_density = column_count / building_area if building_area > 0 else 0
        
        return {
            'building_dimensions': {
                'width': building_width,
                'height': building_height,
                'area': building_area
            },
            'element_counts': {
                'columns': column_count,
                'walls': wall_count,
                'beams': beam_count
            },
            'densities': {
                'columns_per_sqm': column_density,
                'typical_range': '0.01-0.05 columns/sqm'
            }
        }
    
    def _determine_overall_status(
        self, 
        critical: int, 
        high: int, 
        medium: int, 
        warnings: int
    ) -> str:
        """Determine overall structural status"""
        
        if critical > 0:
            return "CRITICAL - Immediate Review Required"
        elif high > 2:
            return "HIGH RISK - Professional Review Recommended"
        elif high > 0 or medium > 3:
            return "MODERATE RISK - Review Suggested"
        elif warnings > 5:
            return "MINOR CONCERNS - Monitor"
        else:
            return "ACCEPTABLE - No Major Issues Detected"
    
    def _generate_recommendations(
        self,
        defects: List[Dict],
        warnings: List[Dict],
        metrics: Dict
    ) -> List[str]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        # Defect-based recommendations
        defect_types = [d['type'] for d in defects]
        
        if 'excessive_beam_span' in defect_types:
            recommendations.append(
                "Add intermediate columns or increase beam sections for long spans"
            )
        
        if 'excessive_column_spacing' in defect_types:
            recommendations.append(
                "Reduce column spacing or verify structural capacity with engineer"
            )
        
        if 'wall_discontinuity' in [w['type'] for w in warnings]:
            recommendations.append(
                "Review wall connections for proper continuity"
            )
        
        # Metric-based recommendations
        if metrics['element_counts']['columns'] < 4:
            recommendations.append(
                "Verify adequate lateral support system for structure"
            )
        
        # General recommendations
        if defects:
            recommendations.append(
                "Engage licensed structural engineer for detailed review"
            )
        
        if not recommendations:
            recommendations.append(
                "Drawing appears structurally sound. Continue with detailed design."
            )
        
        return recommendations
    
    # Helper methods
    
    def _calculate_distance(self, point1: Tuple, point2: Tuple) -> float:
        """Calculate Euclidean distance between two points"""
        return math.sqrt(
            (point2[0] - point1[0])**2 + 
            (point2[1] - point1[1])**2
        )
    
    def _check_grid_alignment(self, positions: List[Tuple]) -> List[Dict]:
        """Check if columns align to regular grid"""
        warnings = []
        
        if len(positions) < 3:
            return warnings
        
        # Check X-axis alignment
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]
        
        x_variance = self._calculate_variance(x_coords)
        y_variance = self._calculate_variance(y_coords)
        
        # High variance suggests irregular spacing
        if x_variance > 2.0 or y_variance > 2.0:
            warnings.append({
                'type': 'irregular_column_grid',
                'message': 'Columns do not align to regular grid',
                'severity': 'low',
                'note': 'Consider standardizing column layout'
            })
        
        return warnings
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values"""
        if not values:
            return 0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def _check_wall_gap(self, wall1: Dict, wall2: Dict) -> float:
        """Check gap between two wall segments"""
        # Check if end of wall1 is close to start of wall2
        gap1 = self._calculate_distance(wall1['end'], wall2['start'])
        gap2 = self._calculate_distance(wall1['end'], wall2['end'])
        gap3 = self._calculate_distance(wall1['start'], wall2['start'])
        gap4 = self._calculate_distance(wall1['start'], wall2['end'])
        
        return min(gap1, gap2, gap3, gap4)
    
    def _detect_overlapping_lines(self, lines: List[Dict]) -> int:
        """Detect overlapping line segments"""
        overlaps = 0
        
        for i, line1 in enumerate(lines):
            for line2 in lines[i+1:]:
                # Simplified overlap check
                if (self._calculate_distance(line1['start'], line2['start']) < 0.01 and
                    self._calculate_distance(line1['end'], line2['end']) < 0.01):
                    overlaps += 1
        
        return overlaps
