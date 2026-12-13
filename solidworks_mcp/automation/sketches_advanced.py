"""
SolidWorks Advanced Sketch Operations
--------------------------------------
Advanced 2D sketch tools: splines, dimensions, sketch transforms.

Part of the enhanced MCP toolset for BWB aircraft modeling.
"""

import math
import logging
import traceback
from typing import Optional, Dict, List, Tuple

import win32com.client
import pythoncom

from ..constants import SwErrors
from ..utils import com_get

logger = logging.getLogger(__name__)


class SketchAdvancedOperations:
    """
    Mixin class for advanced sketch operations.

    Requires parent class to have:
    - get_active_doc(): Document access
    - _result(): Result factory
    - _units: UnitConverter instance
    """

    # ========================================================================
    # Spline Drawing
    # ========================================================================

    def draw_spline(self, points: List[Tuple[float, float]] = None,
                    unit: str = None) -> Dict:
        """
        Draw a spline curve through a list of points.
        Essential for W-shaped trailing edges and smooth transitions.

        Args:
            points: List of (x, y) tuples defining the spline path.
                    Example: [(0,0), (10,5), (20,-3), (30,0)]
            unit: Unit for coordinates (uses default if None)

        Returns:
            Result dictionary

        Example:
            # W-shaped trailing edge
            draw_spline([(-50,0), (-30,10), (0,-5), (30,10), (50,0)])
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            if points is None:
                points = [(0, 0), (50, 10), (100, 0)]

            if len(points) < 2:
                return self._result(False, "Need at least 2 points for a spline",
                                  SwErrors.swInvalidInput)

            unit_str = unit or self._units.default_unit.value

            # Convert points to meters
            pts_m = [(self._units.to_meters(x, unit), self._units.to_meters(y, unit))
                     for x, y in points]

            # Build point arrays for COM
            point_count = len(pts_m)
            x_array = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                              [x for x, y in pts_m])
            y_array = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                              [y for x, y in pts_m])
            z_array = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                              [0.0] * point_count)

            # Build the flat point array expected by CreateSpline2
            point_data = []
            for x, y in pts_m:
                point_data.extend([x, y, 0.0])
            flat = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, point_data)

            spline = None
            method_used = ""

            # CreateSpline2(PointData, SimulateNaturalEnds) is the current API;
            # CreateSpline(PointData) is the older single-argument form.
            try:
                spline = doc.SketchManager.CreateSpline2(flat, False)
                if spline is not None:
                    method_used = "CreateSpline2"
            except Exception as e:
                logger.debug(f"CreateSpline2 failed: {e}")

            if spline is None:
                try:
                    spline = doc.SketchManager.CreateSpline(flat)
                    if spline is not None:
                        method_used = "CreateSpline"
                except Exception as e:
                    logger.debug(f"CreateSpline failed: {e}")

            if spline is None:
                return self._result(False, "Spline creation failed - ensure sketch is active",
                                  SwErrors.swSketchError)

            return self._result(True,
                f"Spline created with {point_count} points ({unit_str}) [{method_used}]",
                SwErrors.swSuccess,
                {"point_count": point_count, "unit": unit_str,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Draw spline error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Error: {e}", SwErrors.swSketchError)

    # ========================================================================
    # Dimension Tools
    # ========================================================================

    def add_dimension(self, entity_type: str = "distance",
                      x1: float = -50, y1: float = 0,
                      x2: float = 50, y2: float = 0,
                      text_x: float = 0, text_y: float = 20,
                      value: float = None,
                      unit: str = None) -> Dict:
        """
        Add a dimension to the active sketch.
        For SW 2024, uses AddDimension2 with proper VARIANT parameters.

        Args:
            entity_type: Type of dimension - "distance", "diameter", "radius", "angle"
            x1, y1: First reference point
            x2, y2: Second reference point
            text_x, text_y: Dimension text position
            value: Specific dimension value (None = driven by geometry)
            unit: Unit for coordinates

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            # Convert to meters
            x1_m = self._units.to_meters(x1, unit)
            y1_m = self._units.to_meters(y1, unit)
            x2_m = self._units.to_meters(x2, unit)
            y2_m = self._units.to_meters(y2, unit)
            tx_m = self._units.to_meters(text_x, unit)
            ty_m = self._units.to_meters(text_y, unit)

            # AddDimension2 needs the sketch entities preselected; pick the
            # segments closest to the supplied reference points.
            dim = None
            method_used = ""

            try:
                active_sketch = doc.SketchManager.ActiveSketch
                if active_sketch is None:
                    return self._result(False,
                        "No active sketch. Create a sketch first.",
                        SwErrors.swSketchError)

                doc.ClearSelection2(True)
                callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
                segments = com_get(active_sketch, "GetSketchSegments", ()) or []

                def segment_point(seg):
                    pt = com_get(seg, "GetStartPoint2", None)
                    if pt is None:
                        return (0.0, 0.0)
                    try:  # sketch point object
                        return (float(com_get(pt, "X")), float(com_get(pt, "Y")))
                    except Exception:
                        try:  # array of doubles
                            return (float(pt[0]), float(pt[1]))
                        except Exception:
                            return (0.0, 0.0)

                picked = 0
                if segments:
                    refs = [(x1_m, y1_m)]
                    if abs(x2_m - x1_m) > 1e-9 or abs(y2_m - y1_m) > 1e-9:
                        refs.append((x2_m, y2_m))
                    for rx, ry in refs:
                        best = min(segments,
                                   key=lambda sg: (segment_point(sg)[0] - rx) ** 2 +
                                                  (segment_point(sg)[1] - ry) ** 2)
                        if best.Select4(True, callout):
                            picked += 1
                    if not picked:
                        doc.Extension.SelectAll()

                # ModelDoc2.AddDimension(x, y, z) creates the dimension for
                # the current selection at the given text position.
                if doc.AddDimension(tx_m, ty_m, 0.0):
                    dim = True
                    method_used = "AddDimension"
            except Exception as e:
                logger.debug(f"AddDimension2 failed: {e}")

            if dim is None:
                return self._result(False,
                    "Dimension creation failed. Ensure the sketch is active and the "
                    "reference points are on sketch geometry.",
                    SwErrors.swSketchError)

            value_applied = None
            if value is not None:
                try:
                    dim_value_m = self._units.to_meters(value, unit)
                    dims = com_get(active_sketch, "GetDimensions", ()) or []
                    if dims:
                        dims[-1].SystemValue = dim_value_m
                        value_applied = value
                except Exception as e:
                    logger.debug(f"Could not set dimension value: {e}")

            msg = f"Dimension added ({entity_type}) [{method_used}]"
            if value is not None and value_applied is None:
                msg += " - value not applied, drag/edit the dimension in SW"

            return self._result(True,
                msg,
                SwErrors.swSuccess,
                {"type": entity_type, "unit": unit_str,
                 "value": value, "value_applied": value_applied,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Add dimension error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Error: {e}", SwErrors.swSketchError)

    def add_relation(self, relation_type: str = "horizontal",
                     entity1_name: str = "", entity2_name: str = "") -> Dict:
        """
        Add geometric relations (constraints) to sketch entities.

        Args:
            relation_type: One of "horizontal", "vertical", "parallel",
                          "perpendicular", "tangent", "concentric", "coincident",
                          "equal", "fix", "midpoint", "collinear"
            entity1_name: First entity (leave empty to use selected)
            entity2_name: Second entity (leave empty if relation needs only one)

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            # Map relation types to swConstraintType constants
            relation_map = {
                "horizontal": 1,
                "vertical": 2,
                "parallel": 3,
                "perpendicular": 4,
                "tangent": 5,
                "concentric": 6,
                "coincident": 7,
                "equal": 8,
                "fix": 9,
                "midpoint": 10,
                "collinear": 11,
            }

            if relation_type.lower() not in relation_map:
                return self._result(False,
                    f"Unknown relation type: {relation_type}. "
                    f"Valid: {list(relation_map.keys())}",
                    SwErrors.swInvalidInput)

            constraint_type = relation_map[relation_type.lower()]

            # If entity names provided, select them first
            if entity1_name:
                doc.ClearSelection2(True)
                empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
                doc.Extension.SelectByID2(entity1_name, "SKETCHSEGMENT", 0, 0, 0,
                                         False, 0, empty_callout, 0)
                if entity2_name:
                    doc.Extension.SelectByID2(entity2_name, "SKETCHSEGMENT", 0, 0, 0,
                                             True, 0, empty_callout, 0)

            # Add relation
            try:
                doc.SketchAddConstraints(constraint_type)
                return self._result(True,
                    f"Added '{relation_type}' relation",
                    SwErrors.swSuccess,
                    {"relation": relation_type, "constraint_id": constraint_type})
            except Exception as e:
                # Try alternative API
                doc.AddRelation(constraint_type)
                return self._result(True,
                    f"Added '{relation_type}' relation (AddRelation)",
                    SwErrors.swSuccess,
                    {"relation": relation_type})

        except Exception as e:
            logger.error(f"Add relation error: {e}\n{traceback.format_exc()}")
            return self._result(False,
                f"Relation error: {e}. Select entities first or provide entity names.",
                SwErrors.swSketchError)

    # ========================================================================
    # Sketch Transform
    # ========================================================================

    def rotate_sketch(self, angle_deg: float = -3,
                      center_x: float = 0, center_y: float = 0,
                      unit: str = None) -> Dict:
        """
        Rotate the active sketch around a point.
        Essential for wing twist (negative washout).

        For BWB: rotate wingtip airfoil -3° around leading edge to implement
        aerodynamic washout, ensuring root stalls before tip.

        Args:
            angle_deg: Rotation angle in degrees (negative = leading edge up / washout)
            center_x, center_y: Rotation pivot point
            unit: Unit for pivot coordinates

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            cx_m = self._units.to_meters(center_x, unit)
            cy_m = self._units.to_meters(center_y, unit)

            # Select all sketch entities, then rotate via sketch points
            doc.ClearSelection2(True)

            # SW 2023 does not expose SketchManager.ActiveSketch; the most
            # recently created sketch is the active one.
            active_sketch_name = None
            sketch_feature = None
            feat = com_get(doc, "FirstFeature")
            while feat:
                if com_get(feat, "GetTypeName2", "") == "ProfileFeature":
                    active_sketch_name = com_get(feat, "Name", "")
                    sketch_feature = feat
                feat = com_get(feat, "GetNextFeature")

            if not active_sketch_name:
                return self._result(False,
                    "No sketch found. Create a sketch first.",
                    SwErrors.swSketchError)

            # Rotate every sketch point around the pivot. SW 2023 does not
            # expose SketchModifyRotate, but ISketchPoint.X/Y are writable.
            sketch = com_get(sketch_feature, "GetSpecificFeature2")

            if sketch is None:
                return self._result(False,
                    "Could not access the active sketch geometry.",
                    SwErrors.swSketchError)

            angle_rad = math.radians(angle_deg)
            cos_a, sin_a = math.cos(angle_rad), math.sin(angle_rad)
            points = com_get(sketch, "GetSketchPoints2", ()) or []
            moved = 0
            for pt in points:
                try:
                    px, py = float(pt.X), float(pt.Y)
                    dx, dy = px - cx_m, py - cy_m
                    pt.X = cx_m + dx * cos_a - dy * sin_a
                    pt.Y = cy_m + dx * sin_a + dy * cos_a
                    moved += 1
                except Exception as e:
                    logger.debug(f"Point rotate failed: {e}")

            if not moved:
                return self._result(False,
                    "Rotation failed: the sketch has no editable points.",
                    SwErrors.swSketchError)

            return self._result(True,
                f"Sketch rotated {angle_deg}° around ({center_x}, {center_y}) {unit_str} "
                f"({moved} points)",
                SwErrors.swSuccess,
                {"angle_deg": angle_deg, "pivot": {"x": center_x, "y": center_y},
                 "points": moved, "api_method": "SketchPoint.Transform"})

        except Exception as e:
            logger.error(f"Rotate sketch error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Error: {e}", SwErrors.swSketchError)
