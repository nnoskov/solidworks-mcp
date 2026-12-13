"""
SolidWorks Curve Operations
----------------------------
Import curves from XYZ files and create smooth spline curves.
Critical for BWB aircraft multi-section airfoil lofting.

Provides the "Insert Curve Through XYZ Points" functionality via COM API.
"""

import os
import logging
import traceback
from typing import Optional, Dict, List, Tuple

import win32com.client
import pythoncom

from ..constants import SwErrors, SwPlanes
from ..utils import com_get

logger = logging.getLogger(__name__)


class CurveOperations:
    """
    Mixin class for curve creation operations.

    Requires parent class to have:
    - get_active_doc(): Document access
    - _result(): Result factory
    - _units: UnitConverter instance
    """

    def import_curve_xyz(self,
                         file_path: str = "",
                         points: List[List[float]] = None,
                         unit: str = None) -> Dict:
        """
        Import a smooth spline curve from XYZ coordinates.

        Simulates SolidWorks "Insert > Curve > Curve Through XYZ Points".
        Creates a 3D curve feature (not a sketch entity) that can be used
        as guide curves for lofting or reference geometry.

        The curve is created outside sketch mode as a feature curve.

        Args:
            file_path: Path to XYZ file (space/tab-separated: X Y Z per line).
                       Lines starting with non-numeric chars are treated as comments.
            points: Alternative to file_path - list of [x, y, z] coordinate lists.
            unit: Unit for coordinates (default: mm)

        Returns:
            Result dict with curve info

        Example:
            import_curve_xyz(file_path="C:/airfoils/sg6042_250mm.xyz")
            import_curve_xyz(points=[[0,0,0], [50,10,0], [100,0,0]])
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            # Parse coordinates from file or direct input
            if points:
                raw_coords = [(float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 0.0)
                              for p in points]
            elif file_path:
                raw_coords = self._parse_xyz_file(file_path)
                if raw_coords is None:
                    return self._result(False,
                        f"Failed to parse XYZ file: {file_path}",
                        SwErrors.swFileError)
            else:
                return self._result(False,
                    "Provide either file_path or points",
                    SwErrors.swInvalidInput)

            if len(raw_coords) < 2:
                return self._result(False,
                    f"Need at least 2 points, got {len(raw_coords)}",
                    SwErrors.swInvalidInput)

            # Convert to meters
            coords_m = []
            for x, y, z in raw_coords:
                xm = self._units.to_meters(x, unit)
                ym = self._units.to_meters(y, unit)
                zm = self._units.to_meters(z, unit)
                coords_m.append((xm, ym, zm))

            logger.info(f"Importing curve with {len(coords_m)} points")

            # Method 1 (PREFERRED): InsertCurveFileBegin/Point/End
            # Tested and working - creates smooth 3D curve feature
            result = self._try_insert_curve_begin_point_end(doc, coords_m)
            if result:
                return result

            # Method 2: InsertCurveFile (single API call, if file_path provided)
            if file_path:
                result = self._try_insert_curve_file(doc, file_path, coords_m)
                if result:
                    return result

            # Method 3: Create as sketch spline (fallback, may not work in all SW versions)
            result = self._try_create_sketch_spline(doc, coords_m, unit_str)
            if result:
                return result

            return self._result(False,
                "All curve creation methods failed. "
                "Try recording a macro in SolidWorks to create the curve manually.",
                SwErrors.swUnknownError)

        except Exception as e:
            logger.error(f"import_curve_xyz error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def _parse_xyz_file(self, file_path: str) -> Optional[List[Tuple[float, float, float]]]:
        """Parse an XYZ coordinate file (space or tab separated)."""
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return None

            coords = []
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    parts = line.replace('\t', ' ').split()
                    if len(parts) < 2:
                        continue
                    try:
                        x = float(parts[0])
                        y = float(parts[1])
                        z = float(parts[2]) if len(parts) > 2 else 0.0
                        coords.append((x, y, z))
                    except ValueError:
                        # Skip comment/header lines
                        continue

            logger.info(f"Parsed {len(coords)} points from {file_path}")
            return coords if coords else None

        except Exception as e:
            logger.error(f"Error parsing XYZ file: {e}")
            return None

    def _try_insert_curve_file(self, doc, file_path: str,
                                coords_m: List[Tuple]) -> Optional[Dict]:
        """Try ModelDoc2.InsertCurveFile API."""
        try:
            # Try with original path
            result = doc.InsertCurveFile(file_path)
            if result:
                return self._result(True,
                    f"Curve imported from file: {os.path.basename(file_path)} "
                    f"({len(coords_m)} points)",
                    SwErrors.swSuccess,
                    {"point_count": len(coords_m), "method": "InsertCurveFile"})

            # Try with converted path
            alt_path = file_path.replace('/', '\\')
            result = doc.InsertCurveFile(alt_path)
            if result:
                return self._result(True,
                    f"Curve imported from file: {os.path.basename(file_path)} "
                    f"({len(coords_m)} points)",
                    SwErrors.swSuccess,
                    {"point_count": len(coords_m), "method": "InsertCurveFile"})

        except Exception as e:
            logger.debug(f"InsertCurveFile failed: {e}")
        return None

    def _try_insert_curve_begin_point_end(self, doc,
                                           coords_m: List[Tuple]) -> Optional[Dict]:
        """
        Try ModelDoc2.InsertCurveFileBegin/Point/End sequence.

        IMPORTANT API quirks discovered through testing:
        - InsertCurveFileBegin() is a METHOD, returns None (not False) on success
        - InsertCurveFilePoint(x, y, z) is a METHOD, coords in METERS
        - InsertCurveFileEnd is a PROPERTY (no parentheses!), returns True on success
        - All calls are on doc (ModelDoc2), NOT on FeatureManager
        """
        try:
            # Step 1: Begin (method, returns None - don't check for falsy)
            doc.InsertCurveFileBegin()

            # Step 2: Add all points (method, coords in meters)
            for x, y, z in coords_m:
                doc.InsertCurveFilePoint(x, y, z)

            # Step 3: End is a PROPERTY, not a method - no parentheses!
            result = doc.InsertCurveFileEnd
            if result:
                return self._result(True,
                    f"Curve created from {len(coords_m)} points "
                    f"(InsertCurveFileBegin/Point/End)",
                    SwErrors.swSuccess,
                    {"point_count": len(coords_m),
                     "method": "InsertCurveFileBegin/Point/End"})

        except Exception as e:
            logger.debug(f"InsertCurveFileBegin/Point/End failed: {e}")
        return None

    def _try_create_sketch_spline(self, doc, coords_m: List[Tuple],
                                   unit_str: str) -> Optional[Dict]:
        """
        Fallback: Create spline in a sketch on the Right plane.
        This creates a sketch entity rather than a feature curve.
        """
        try:
            # Select Right plane and start sketch
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            plane_name = SwPlanes.get("right")
            selected = doc.Extension.SelectByID2(
                plane_name, "PLANE", 0, 0, 0, False, 0, empty_callout, 0)
            if not selected:
                logger.debug(f"Could not select plane: {plane_name}")
                return None

            doc.InsertSketch2(True)

            # Try CreateSpline3 with flat array
            flat = []
            for x, y, z in coords_m:
                flat.extend([x, y, z])

            try:
                spline = doc.SketchManager.CreateSpline3(
                    flat, False, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0)
                if spline:
                    doc.SketchManager.InsertSketch(True)
                    return self._result(True,
                        f"Sketch spline created: {len(coords_m)} points "
                        f"(CreateSpline3, {unit_str})",
                        SwErrors.swSuccess,
                        {"point_count": len(coords_m), "unit": unit_str,
                         "method": "CreateSpline3"})
            except Exception as e:
                logger.debug(f"CreateSpline3 failed: {e}")

            # Try CreateSpline2
            try:
                spline = doc.SketchManager.CreateSpline2(flat, 0)
                if spline:
                    doc.SketchManager.InsertSketch(True)
                    return self._result(True,
                        f"Sketch spline created: {len(coords_m)} points "
                        f"(CreateSpline2, {unit_str})",
                        SwErrors.swSuccess,
                        {"point_count": len(coords_m), "unit": unit_str,
                         "method": "CreateSpline2"})
            except Exception as e:
                logger.debug(f"CreateSpline2 failed: {e}")

            # Try CreateSpline with VARIANT arrays
            try:
                x_arr = win32com.client.VARIANT(
                    pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    [x for x, y, z in coords_m])
                y_arr = win32com.client.VARIANT(
                    pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    [y for x, y, z in coords_m])
                z_arr = win32com.client.VARIANT(
                    pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    [z for x, y, z in coords_m])

                spline = doc.SketchManager.CreateSpline(
                    len(coords_m), x_arr, y_arr, z_arr)
                if spline:
                    doc.SketchManager.InsertSketch(True)
                    return self._result(True,
                        f"Sketch spline created: {len(coords_m)} points "
                        f"(CreateSpline, {unit_str})",
                        SwErrors.swSuccess,
                        {"point_count": len(coords_m), "unit": unit_str,
                         "method": "CreateSpline"})
            except Exception as e:
                logger.debug(f"CreateSpline failed: {e}")

            # Close sketch without spline
            doc.SketchManager.InsertSketch(True)
            return None

        except Exception as e:
            logger.debug(f"Sketch spline fallback failed: {e}")
            return None

    def create_composite_curve(self,
                                curves: List[str] = None,
                                unit: str = None) -> Dict:
        """
        Join multiple curve segments into a single composite curve.
        Useful for joining airfoil curves from multiple sections.

        Args:
            curves: List of curve/feature names to join
            unit: Unit system

        Returns:
            Result dict
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            if not curves or len(curves) < 2:
                return self._result(False,
                    "Need at least 2 curves to join",
                    SwErrors.swInvalidInput)

            # Select all curves
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            for i, name in enumerate(curves):
                selected = doc.Extension.SelectByID2(
                    name, "EDGE", 0, 0, 0,
                    True if i > 0 else False,  # Append after first
                    0, empty_callout, 0)
                if not selected:
                    return self._result(False,
                        f"Could not select curve: {name}",
                        SwErrors.swSelectionError)

            # Try composite curve feature
            try:
                fm = doc.FeatureManager
                result = fm.InsertCompositeCurve()
                if result:
                    return self._result(True,
                        f"Composite curve created from {len(curves)} segments",
                        SwErrors.swSuccess,
                        {"curve_count": len(curves)})
            except Exception as e:
                logger.debug(f"InsertCompositeCurve failed: {e}")

            return self._result(False,
                "Failed to create composite curve",
                SwErrors.swUnknownError)

        except Exception as e:
            logger.error(f"create_composite_curve error: {e}")
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    # ========================================================================
    # Translate / Move Curve
    # ========================================================================

    def translate_curve(self,
                        curve_name: str = "",
                        dx: float = 0, dy: float = 0, dz: float = 0,
                        unit: str = None) -> Dict:
        """
        Translate (move) a curve or body by dx/dy/dz offset.

        Uses FeatureManager.InsertMoveCopyBody for 3D translation.
        Works on reference curves, sketch entities, and solid/surface bodies.

        Args:
            curve_name: Name of the curve/body feature to move
            dx, dy, dz: Translation offset in specified unit
            unit: Unit for offsets (default: mm)

        Returns:
            Result dict

        Example:
            translate_curve("曲线1", dx=160, dy=0, dz=0, unit="mm")
            translate_curve("Body1", dx=0, dy=0, dz=20.9)
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            if not curve_name:
                return self._result(False,
                    "curve_name is required",
                    SwErrors.swInvalidInput)

            # Convert to meters
            dx_m = self._units.to_meters(dx, unit)
            dy_m = self._units.to_meters(dy, unit)
            dz_m = self._units.to_meters(dz, unit)

            # Select the curve/body
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

            # 1) Move a solid or surface body
            for sel_type in ["BODYFEATURE", "SOLIDBODY", "SURFACEBODY"]:
                try:
                    if doc.Extension.SelectByID2(curve_name, sel_type, 0, 0, 0,
                                                 False, 0, empty_callout, 0):
                        try:
                            # InsertMoveCopyBody2(TransX, TransY, TransZ, TransDist,
                            #   RotPointX/Y/Z, RotAngleX/Y/Z, BCopy, NumCopies)
                            result = doc.FeatureManager.InsertMoveCopyBody2(
                                dx_m, dy_m, dz_m, 0.0,
                                0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                                False, 1)
                            if result:
                                return self._result(True,
                                    f"Translated '{curve_name}' by ({dx}, {dy}, {dz}) {unit_str}",
                                    SwErrors.swSuccess,
                                    {"curve_name": curve_name,
                                     "dx": dx, "dy": dy, "dz": dz, "unit": unit_str})
                        except Exception as e:
                            logger.debug(f"InsertMoveCopyBody2 failed: {e}")
                        break
                except Exception:
                    continue

            # 2) Translate the entities of a sketch by moving its points
            doc.ClearSelection2(True)
            sketch_feature = None
            feat = com_get(doc, "FirstFeature")
            while feat:
                if (com_get(feat, "GetTypeName2", "") == "ProfileFeature" and
                        com_get(feat, "Name", "") == curve_name):
                    sketch_feature = feat
                feat = com_get(feat, "GetNextFeature")

            if sketch_feature is not None:
                sketch = com_get(sketch_feature, "GetSpecificFeature2")
                moved = 0
                for pt in (com_get(sketch, "GetSketchPoints2", ()) or []):
                    try:
                        pt.X = float(pt.X) + dx_m
                        pt.Y = float(pt.Y) + dy_m
                        moved += 1
                    except Exception as e:
                        logger.debug(f"Sketch point translate failed: {e}")
                if moved:
                    return self._result(True,
                        f"Translated sketch '{curve_name}' by ({dx}, {dy}) {unit_str} "
                        f"({moved} points)",
                        SwErrors.swSuccess,
                        {"curve_name": curve_name, "dx": dx, "dy": dy,
                         "dz": dz, "unit": unit_str, "points": moved})

            return self._result(False,
                f"Failed to translate '{curve_name}'. Moving is supported for solid/"
                f"surface bodies and sketch entities; reference curves created from "
                f"XYZ points cannot be moved.",
                SwErrors.swUnknownError)

        except Exception as e:
            logger.error(f"translate_curve error: {e}")
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def copy_curve(self,
                   curve_name: str = "",
                   dx: float = 0, dy: float = 0, dz: float = 0,
                   count: int = 1,
                   unit: str = None) -> Dict:
        """
        Copy a curve/body with translation offset.

        Args:
            curve_name: Name of the feature to copy
            dx, dy, dz: Translation offset per copy
            count: Number of copies
            unit: Unit for offsets

        Returns:
            Result dict
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            if not curve_name:
                return self._result(False,
                    "curve_name is required",
                    SwErrors.swInvalidInput)

            dx_m = self._units.to_meters(dx, unit)
            dy_m = self._units.to_meters(dy, unit)
            dz_m = self._units.to_meters(dz, unit)

            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

            # Copying/moving requires a solid or surface body; reference curves
            # cannot be duplicated by the API.
            for sel_type in ["BODYFEATURE", "SOLIDBODY", "SURFACEBODY"]:
                try:
                    if doc.Extension.SelectByID2(curve_name, sel_type, 0, 0, 0,
                                                 False, 0, empty_callout, 0):
                        try:
                            result = doc.FeatureManager.InsertMoveCopyBody2(
                                dx_m, dy_m, dz_m, 0.0,
                                0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                                True, max(1, count))
                            if result:
                                return self._result(True,
                                    f"Copied '{curve_name}' × {count} with offset "
                                    f"({dx}, {dy}, {dz}) {unit_str}",
                                    SwErrors.swSuccess,
                                    {"curve_name": curve_name, "count": count,
                                     "dx": dx, "dy": dy, "dz": dz, "unit": unit_str})
                        except Exception as e:
                            logger.debug(f"InsertMoveCopyBody2 (copy) failed: {e}")
                        break
                except Exception:
                    continue

            return self._result(False,
                f"Failed to copy '{curve_name}'. Copying is supported for solid/"
                f"surface bodies; reference curves created from XYZ points "
                f"cannot be copied by the API.",
                SwErrors.swUnknownError)

        except Exception as e:
            logger.error(f"copy_curve error: {e}")
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    # ========================================================================
    # Convert Curve to Surface/Solid Body
    # ========================================================================

    def curve_to_surface(self,
                          curve_name: str = "",
                          direction: str = "z",
                          depth: float = 100,
                          unit: str = None) -> Dict:
        """
        Extrude a curve into a surface body (zero-thickness extrusion).

        Useful for converting airfoil curves into wing surfaces before lofting.

        Args:
            curve_name: Name of the curve to extrude
            direction: Extrusion direction (x, y, z, or -x, -y, -z)
            depth: Extrusion depth in specified unit
            unit: Unit for depth

        Returns:
            Result dict

        Example:
            # Extrude an airfoil curve along Z axis to create a surface
            curve_to_surface("曲线1", direction="z", depth=160, unit="mm")
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            unit_str = unit or self._units.default_unit.value

            if not curve_name:
                return self._result(False,
                    "curve_name is required",
                    SwErrors.swInvalidInput)

            depth_m = self._units.to_meters(depth, unit)

            # Map direction to axis
            dir_map = {
                "x": (1, 0, 0), "-x": (-1, 0, 0),
                "y": (0, 1, 0), "-y": (0, -1, 0),
                "z": (0, 0, 1), "-z": (0, 0, -1),
            }
            axis = dir_map.get(direction.lower(), (0, 0, 1))

            # Select the curve
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            selected = False
            for sel_type in ["SKETCH", "REFERENCECURVES", "EDGE", "SKETCHSEGMENT", "BODYFEATURE"]:
                try:
                    selected = doc.Extension.SelectByID2(
                        curve_name, sel_type, 0, 0, 0,
                        False, 0, empty_callout, 0)
                    if selected:
                        break
                except:
                    continue

            if not selected:
                return self._result(False,
                    f"Could not select: {curve_name}",
                    SwErrors.swSelectionError)

            # Extrude the selected curve into a reference surface.
            # FeatureExtruRefSurface3(Sd, Dir, StartCond, OffsetVal, T1, T2,
            #   D1, D2, Dchk1, Dchk2, Ddir1, Ddir2, Dang1, Dang2,
            #   OffsetReverse1, OffsetReverse2, TranslateSurface1,
            #   TranslateSurface2, CapEnd1, CapEnd2, DeleteOriginalFace,
            #   KnitResult)
            feat = None
            method_used = ""
            try:
                feat = doc.FeatureManager.FeatureExtruRefSurface3(
                    True,   # Sd (single direction)
                    False,  # Dir
                    0,      # StartCond
                    0.0,    # OffsetVal
                    0, 0,   # T1, T2 (blind)
                    depth_m, 0.0,  # D1, D2
                    False, False,  # Dchk1, Dchk2
                    False, False,  # Ddir1, Ddir2
                    0.0, 0.0,      # Dang1, Dang2
                    False, False,  # OffsetReverse1/2
                    False, False,  # TranslateSurface1/2
                    False, False,  # CapEnd1, CapEnd2
                    False,         # DeleteOriginalFace
                    False)         # KnitResult
                if feat:
                    method_used = "FeatureExtruRefSurface3"
            except Exception as e:
                logger.debug(f"FeatureExtruRefSurface3 failed: {e}")

            if feat is None:
                return self._result(False,
                    f"Failed to extrude '{curve_name}' into a surface. "
                    f"FeatureExtruRefSurface3 returns no feature in SolidWorks 2023 "
                    f"for sketch/curve selections.",
                    SwErrors.swUnknownError)

            return self._result(True,
                f"Surface extruded from '{curve_name}': depth={depth} {unit_str} "
                f"[{method_used}]",
                SwErrors.swSuccess,
                {"curve_name": curve_name, "depth": depth,
                 "direction": direction, "unit": unit_str,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"curve_to_surface error: {e}")
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
