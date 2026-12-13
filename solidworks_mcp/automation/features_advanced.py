"""
SolidWorks Advanced Feature Operations
---------------------------------------
Advanced 3D features: loft, revolve, sweep, shell, mirror, linear pattern.

Part of the enhanced MCP toolset for BWB aircraft modeling.
"""

import math
import logging
import traceback
from typing import Optional, Dict, List

import win32com.client
import pythoncom

from ..constants import SwErrors, SwEndConditions, SwPlanes
from ..utils import com_get

logger = logging.getLogger(__name__)


class FeatureAdvancedOperations:
    """
    Mixin class for advanced feature operations.

    Requires parent class to have:
    - get_active_doc(): Document access
    - _result(): Result factory
    - _units: UnitConverter instance
    - _close_and_select_sketch(doc): Sketch selection helper
    - _find_last_sketch(doc): Find last sketch by name
    """

    # ========================================================================
    # Loft (放样) — THE critical tool for BWB airfoil transitions
    # ========================================================================

    def loft(self, profile_names: List[str] = None,
             guide_curve_names: List[str] = None,
             start_constraint: str = "none",
             end_constraint: str = "none",
             merge: bool = True) -> Dict:
        """
        Create a loft through multiple sketch profiles.
        CRITICAL for BWB: transitions between 3 airfoil sections along the span.

        Args:
            profile_names: List of sketch names to loft through, in order.
                          If None, auto-selects all sketches.
                          Example: ["Sketch1", "Sketch2", "Sketch3"]
            guide_curve_names: Optional guide curves for loft path
            start_constraint: Start constraint - "none", "normal", "direction"
            end_constraint: End constraint - "none", "normal", "direction"
            merge: Merge result with existing body

        Returns:
            Result dictionary

        Example (BWB wing):
            # After creating 3 airfoil sketches on offset planes:
            loft(["Root Airfoil", "Mid Airfoil", "Tip Airfoil"])
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            # Step 1: Close any active sketch
            try:
                doc.SketchManager.InsertSketch(True)
            except:
                try:
                    doc.InsertSketch2(True)
                except:
                    pass

            doc.ClearSelection2(True)

            # Step 2: Determine profiles to loft
            if profile_names is None:
                # Auto-discover all sketches
                profile_names = []
                try:
                    feat = doc.FirstFeature
                    while feat is not None:
                        try:
                            if feat.GetTypeName2 == "ProfileFeature":
                                profile_names.append(feat.Name)
                        except:
                            pass
                        try:
                            feat = feat.GetNextFeature
                        except:
                            break
                except:
                    pass

                if len(profile_names) < 2:
                    return self._result(False,
                        f"Need at least 2 sketch profiles for loft. "
                        f"Found: {len(profile_names)}. "
                        f"Create sketches on different planes first.",
                        SwErrors.swFeatureError,
                        {"found_profiles": profile_names})

            # Step 3: Select all profiles in order
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            selected_count = 0
            for i, name in enumerate(profile_names):
                try:
                    selected = doc.Extension.SelectByID2(
                        name, "SKETCH", 0, 0, 0,
                        i > 0,  # Add to selection after first
                        1,      # Mark 1 = loft profiles
                        empty_callout, 0
                    )
                    if selected:
                        selected_count += 1
                    else:
                        logger.warning(f"Could not select sketch: {name}")
                except Exception as e:
                    logger.warning(f"Selection error for {name}: {e}")

            if selected_count < 2:
                return self._result(False,
                    f"Need at least 2 profiles selected. Selected: {selected_count}/{len(profile_names)}",
                    SwErrors.swSelectionError,
                    {"attempted": profile_names, "selected": selected_count})

            # Step 3.5: Select guide curves (if provided)
            guide_selected = 0
            if guide_curve_names:
                for j, name in enumerate(guide_curve_names):
                    try:
                        gs = doc.Extension.SelectByID2(
                            name, "SKETCH", 0, 0, 0,
                            True,  # Add to existing selection
                            2,     # Mark 2 = guide curves
                            empty_callout, 0
                        )
                        if gs:
                            guide_selected += 1
                        else:
                            logger.warning(
                                f"Could not select guide curve: {name}")
                    except Exception as e:
                        logger.warning(
                            f"Guide curve selection error for {name}: {e}")

            # Step 4: Create loft
            loft_feat = None
            method_used = ""

            # Map constraints
            constraint_map = {
                "none": 0,
                "normal": 1,
                "direction": 2,
            }
            start_cond = constraint_map.get(start_constraint.lower(), 0)
            end_cond = constraint_map.get(end_constraint.lower(), 0)

            # InsertProtrusionBlend2 with 18 arguments; the verified working
            # call for SW 2023 uses Merge/UseFeatScope/UseAutoSelect flags in
            # positions 14-17.
            try:
                loft_feat = doc.FeatureManager.InsertProtrusionBlend2(
                    False,  # Closed
                    False,  # KeepTangency
                    False,  # ForceNonRational
                    0.0,    # TessToleranceFactor
                    0,      # StartMatchingType
                    0,      # EndMatchingType
                    False,  # IsThinBody
                    0.0,    # Thickness1
                    0.0,    # Thickness2
                    0,      # ThinType
                    False,  # Merge
                    False,  # UseFeatScope
                    False,  # UseAutoSelect
                    True,   # keep-profiles/merge flag (required by SW 2023)
                    False,  # reserved
                    False,  # reserved
                    False,  # reserved
                    False)  # reserved
                if loft_feat:
                    method_used = "InsertProtrusionBlend2"
            except Exception as e:
                logger.debug(f"InsertProtrusionBlend2 failed: {e}")

            if loft_feat is None:
                return self._result(False,
                    f"Loft failed. {selected_count} profiles selected: {profile_names}. "
                    f"Ensure all profiles are closed, on parallel planes, and "
                    f"selected in order.",
                    SwErrors.swFeatureError,
                    {"profiles": profile_names})

            guide_info = ""
            if guide_selected > 0:
                guide_info = f", {guide_selected} guide curves"

            return self._result(True,
                f"Loft created through {selected_count} profiles{guide_info} [{method_used}]",
                SwErrors.swSuccess,
                {"profile_count": selected_count,
                 "profiles": profile_names,
                 "guide_curves": guide_curve_names or [],
                 "guide_selected": guide_selected,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Loft error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Loft error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Revolve (旋转凸台)
    # ========================================================================

    def revolve(self, angle_deg: float = 360,
                both_directions: bool = False,
                unit: str = None) -> Dict:
        """
        Revolve a sketch profile around a centerline axis.

        Args:
            angle_deg: Revolution angle (default 360 for full rotation)
            both_directions: Revolve in both directions
            unit: Not used (angle is always degrees)

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            # Close sketch and select it
            success, sketch_name, error_msg = self._close_and_select_sketch(doc)
            if not success:
                return self._result(False,
                    f"Revolve failed: {error_msg}",
                    SwErrors.swFeatureError)

            angle_rad = math.radians(angle_deg)

            # Determine end condition
            end_cond = 6 if both_directions else 0  # MidPlane or Blind

            feat = None
            method_used = ""

            # FeatureRevolve2 parameter list per sldworks.tlb (20 args):
            # SingleDir, IsSolid, IsThin, IsCut, ReverseDir,
            # BothDirectionUpToSameEntity, Dir1Type, Dir2Type, Dir1Angle,
            # Dir2Angle, OffsetReverse1, OffsetReverse2, OffsetDistance1,
            # OffsetDistance2, ThinType, ThinThickness1, ThinThickness2,
            # Merge, UseFeatScope, UseAutoSelect
            try:
                feat = doc.FeatureManager.FeatureRevolve2(
                    True,       # SingleDir
                    True,       # IsSolid
                    False,      # IsThin
                    False,      # IsCut
                    False,      # ReverseDir
                    False,      # BothDirectionUpToSameEntity
                    end_cond,   # Dir1Type (0=Blind, 6=MidPlane)
                    0,          # Dir2Type
                    angle_rad,  # Dir1Angle
                    0.0,        # Dir2Angle
                    False, False,       # OffsetReverse1, OffsetReverse2
                    0.0, 0.0,           # OffsetDistance1, OffsetDistance2
                    0,                  # ThinType
                    0.0, 0.0,           # ThinThickness1, ThinThickness2
                    True, True, True    # Merge, UseFeatScope, UseAutoSelect
                )
                if feat:
                    method_used = "FeatureRevolve2"
            except Exception as e:
                logger.debug(f"FeatureRevolve2 failed: {e}")

            if feat is None:
                return self._result(False,
                    "Revolve failed. Ensure the sketch has a centerline and a closed profile.",
                    SwErrors.swFeatureError)

            return self._result(True,
                f"Revolved {angle_deg}° [{method_used}]",
                SwErrors.swSuccess,
                {"angle_deg": angle_deg, "sketch": sketch_name,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Revolve error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Revolve error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Sweep (扫描)
    # ========================================================================

    def sweep(self, path_sketch_name: str = None,
              merge: bool = True) -> Dict:
        """
        Sweep a profile along a path.

        Args:
            path_sketch_name: Name of the sketch to use as sweep path.
                             If None, uses the next-to-last sketch as path.
            merge: Merge result with existing body

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            # Close sketch
            try:
                doc.SketchManager.InsertSketch(True)
            except:
                pass

            doc.ClearSelection2(True)

            # Find profile sketch (last sketch that is not the path)
            profile_name = self._find_last_sketch(doc)
            if not profile_name:
                return self._result(False,
                    "No sketch found for profile",
                    SwErrors.swFeatureError)

            if path_sketch_name and profile_name == path_sketch_name:
                # The last sketch is the path: use the previous one as profile
                sketches = []
                feat = com_get(doc, "FirstFeature")
                while feat is not None:
                    if com_get(feat, "GetTypeName2", "") == "ProfileFeature":
                        sketches.append(com_get(feat, "Name", ""))
                    feat = com_get(feat, "GetNextFeature")
                others = [n for n in sketches if n != path_sketch_name]
                if not others:
                    return self._result(False,
                        "No profile sketch found besides the path sketch.",
                        SwErrors.swFeatureError)
                profile_name = others[-1]

            # Find path sketch
            if path_sketch_name is None:
                # Auto-find the second-to-last sketch
                sketches = []
                try:
                    feat = doc.FirstFeature
                    while feat is not None:
                        try:
                            if feat.GetTypeName2 == "ProfileFeature":
                                sketches.append(feat.Name)
                        except:
                            pass
                        try:
                            feat = feat.GetNextFeature
                        except:
                            break
                except:
                    pass

                if len(sketches) < 2:
                    return self._result(False,
                        f"Need 2 sketches (profile + path). Found: {len(sketches)}",
                        SwErrors.swFeatureError)
                path_sketch_name = sketches[-2]  # Second-to-last is path
                profile_name = sketches[-1]       # Last is profile

            # Select path first, then profile
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            doc.Extension.SelectByID2(path_sketch_name, "SKETCH", 0, 0, 0,
                                     False, 0, empty_callout, 0)
            doc.Extension.SelectByID2(profile_name, "SKETCH", 0, 0, 0,
                                     True, 1, empty_callout, 0)

            feat = None
            method_used = ""

            # Method 1: InsertProtrusionSwept3
            try:
                feat = doc.FeatureManager.InsertProtrusionSwept3(
                    False, False, 0, False, False, 0, 0,
                    False, 0, 0, 0, 0,
                    True, True, 0,
                    False, 0, 0, 0,  # guide curves
                    merge, False, False
                )
                if feat:
                    method_used = "InsertProtrusionSwept3"
            except Exception as e:
                logger.debug(f"InsertProtrusionSwept3 failed: {e}")

            if feat is None:
                try:
                    feat = doc.FeatureManager.InsertProtrusionSwept(
                        merge, False, False
                    )
                    if feat:
                        method_used = "InsertProtrusionSwept"
                except Exception as e:
                    logger.debug(f"InsertProtrusionSwept failed: {e}")

            if feat is None:
                return self._result(False,
                    f"Sweep failed. Profile: {profile_name}, Path: {path_sketch_name}. "
                    f"InsertProtrusionSwept returns no feature in SolidWorks 2023 with "
                    f"this selection set; create the sweep manually.",
                    SwErrors.swFeatureError)

            return self._result(True,
                f"Sweep: {profile_name} along {path_sketch_name} [{method_used}]",
                SwErrors.swSuccess,
                {"profile": profile_name, "path": path_sketch_name,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Sweep error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Sweep error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Shell (抽壳)
    # ========================================================================

    def shell(self, thickness: float = 1.2,
              face_to_remove: str = "",
              unit: str = None) -> Dict:
        """
        Hollow out a solid body with uniform wall thickness.
        For BWB: create hollow wing structure with 5% infill.

        Args:
            thickness: Wall thickness
            face_to_remove: Name of face to remove (leave open).
                           If empty, creates a fully enclosed shell.
            unit: Unit for thickness

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            thickness_m = self._units.to_meters(thickness, unit)
            unit_str = unit or self._units.default_unit.value

            doc.ClearSelection2(True)

            # Select face to remove if specified
            if face_to_remove:
                empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
                selected = doc.Extension.SelectByID2(
                    face_to_remove, "FACE", 0, 0, 0, False, 0, empty_callout, 0
                )
                if not selected:
                    logger.warning(f"Could not select face: {face_to_remove}")

            feat = None
            method_used = ""

            # InsertFeatureShell(Thickness, Outward); any selected faces become
            # the openings, otherwise the body is hollowed out completely.
            try:
                feat = doc.FeatureManager.InsertFeatureShell(thickness_m, False)
                if feat:
                    method_used = "InsertFeatureShell"
            except Exception as e:
                logger.debug(f"InsertFeatureShell failed: {e}")

            if feat is None:
                return self._result(False,
                    f"Shell failed. Thickness: {thickness}{unit_str}. "
                    f"The shell API (InsertFeatureShell) is not available in the "
                    f"SolidWorks 2023 late-bound API - create the shell manually.",
                    SwErrors.swFeatureError)

            return self._result(True,
                f"Shell created: wall={thickness}{unit_str} [{method_used}]",
                SwErrors.swSuccess,
                {"thickness": thickness, "unit": unit_str,
                 "face_removed": face_to_remove or "none",
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Shell error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Shell error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Mirror (镜像)
    # ========================================================================

    def mirror(self, plane: str = "Right",
               feature_name: str = None,
               mirror_body: bool = True,
               use_selection: bool = False) -> Dict:
        """
        Mirror a body or feature across a plane.

        Two modes:
        1. use_selection=True: User manually selects what to mirror + the plane,
           then calls mirror(). Reads from SelectionManager.
        2. use_selection=False (default): Specify plane and feature_name.

        For BWB: mirror wing body across Right or Front plane.

        Args:
            plane: Mirror plane - "Front", "Top", or "Right"
            feature_name: Feature/body name to mirror (e.g., "凸台-拉伸1", "实体").
                         If None and mirror_body=True, mirrors entire body.
            mirror_body: If True, mirror the solid body.
            use_selection: If True, use the entities the user has already selected.

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            plane_name = SwPlanes.get(plane)
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            method_used = ""

            if use_selection:
                # User has already selected entities to mirror + plane
                pass
            else:
                doc.ClearSelection2(True)

                # Mirror plane is selected first with mark 1
                plane_selected = doc.Extension.SelectByID2(
                    plane_name, "PLANE", 0, 0, 0, False, 1, empty_callout, 0
                )
                if not plane_selected:
                    return self._result(False,
                        f"Could not select mirror plane: {plane_name}",
                        SwErrors.swSelectionError)

                # Features to mirror use mark 4
                if feature_name:
                    feat_sel = doc.Extension.SelectByID2(
                        feature_name, "BODYFEATURE", 0, 0, 0,
                        True, 4, empty_callout, 0
                    )
                    if not feat_sel:
                        logger.warning(f"Could not select feature: {feature_name}")
                else:
                    for body in (doc.GetBodies2(0, True) or []):
                        try:
                            body.Select2(True, 4)
                        except Exception as e:
                            logger.debug(f"Body select failed: {e}")

            feat = None
            method_used = ""

            try:
                feat = doc.FeatureManager.InsertMirrorFeature2(
                    mirror_body and not feature_name,  # BMirrorBody
                    False,  # BGeometryPattern
                    False,  # BMerge
                    False,  # BKnit
                    0       # ScopeOptions
                )
                if feat:
                    method_used = "InsertMirrorFeature2"
            except Exception as e:
                logger.debug(f"InsertMirrorFeature2 failed: {e}")

            if feat is None:
                target_desc = feature_name or "solid body"
                return self._result(False,
                    f"Mirror failed across {plane_name}. "
                    f"Target: {target_desc}. "
                    f"InsertMirrorFeature2 returns no feature without an exact "
                    f"selection (plane + feature); mirror manually in SW, then "
                    f"call mirror(use_selection=True).",
                    SwErrors.swFeatureError,
                    {"plane": plane_name, "feature_name": feature_name})

            target_desc = "user selection" if use_selection else \
                (feature_name if feature_name else "entire body")

            return self._result(True,
                f"Mirrored {target_desc} across {plane_name} [{method_used}]",
                SwErrors.swSuccess,
                {"plane": plane_name, "mirror_body": mirror_body,
                 "feature_name": feature_name, "api_method": method_used})

        except Exception as e:
            logger.error(f"Mirror error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Mirror error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Linear Pattern (线性阵列)
    # ========================================================================

    def linear_pattern(self, direction: str = "x",
                       count: int = 10, spacing: float = 20,
                       feature_name: str = None,
                       unit: str = None) -> Dict:
        """
        Create a linear pattern of features.
        For BWB: triangular grid reinforcement ribs, battery slot positions.

        Args:
            direction: Pattern direction - "x", "y", "z",
                      or use "axis_x"/"axis_y"/"axis_z" for world axes
            count: Number of instances (including original)
            spacing: Distance between instances
            feature_name: Feature to pattern (None = auto-select last feature)
            unit: Unit for spacing

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            spacing_m = self._units.to_meters(spacing, unit)
            unit_str = unit or self._units.default_unit.value

            doc.ClearSelection2(True)

            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)

            # Determine direction vector
            dir_map = {
                "x": (1.0, 0.0, 0.0),
                "y": (0.0, 1.0, 0.0),
                "z": (0.0, 0.0, 1.0),
                "-x": (-1.0, 0.0, 0.0),
                "-y": (0.0, -1.0, 0.0),
                "-z": (0.0, 0.0, -1.0),
            }
            axis = dir_map.get(direction.lower(), (1.0, 0.0, 0.0))

            def unit_edge(edge):
                try:
                    v1 = com_get(edge, "GetStartVertex", None)
                    v2 = com_get(edge, "GetEndVertex", None)
                    p1 = com_get(v1, "GetPoint", None) if v1 is not None else None
                    p2 = com_get(v2, "GetPoint", None) if v2 is not None else None
                    if p1 and p2 and len(p1) >= 3 and len(p2) >= 3:
                        d = [p2[i] - p1[i] for i in range(3)]
                        n = math.sqrt(sum(c * c for c in d))
                        if n > 1e-9:
                            return [c / n for c in d]
                except Exception:
                    pass
                return None

            # Select a linear edge aligned with the requested axis (mark 1)
            direction_ok = False
            for body in (doc.GetBodies2(0, True) or []):
                for edge in (com_get(body, "GetEdges", ()) or []):
                    d = unit_edge(edge)
                    if d and abs(sum(d[i] * axis[i] for i in range(3))) > 0.98:
                        # Mark 1 = pattern direction reference
                        if edge.Select2(False, 1):
                            direction_ok = True
                            break
                if direction_ok:
                    break

            if not direction_ok:
                return self._result(False,
                    f"Linear pattern failed: no linear edge parallel to '{direction}' "
                    f"was found to use as the pattern direction.",
                    SwErrors.swSelectionError)

            # Select the feature to pattern (mark 4)
            pattern_feature = feature_name
            if not pattern_feature:
                last_feat = None
                feat = com_get(doc, "FirstFeature")
                while feat is not None:
                    if com_get(feat, "GetTypeName2", "") in ("Extrusion", "CutExtrusion",
                                                             "Revolution", "ICEFeature"):
                        last_feat = com_get(feat, "Name", None)
                    feat = com_get(feat, "GetNextFeature")
                pattern_feature = last_feat

            if not pattern_feature:
                return self._result(False,
                    "Linear pattern failed: no feature to pattern. "
                    "Provide feature_name.",
                    SwErrors.swInvalidInput)

            doc.Extension.SelectByID2(pattern_feature, "BODYFEATURE", 0, 0, 0,
                                      True, 4, empty_callout, 0)

            feat = None
            method_used = ""

            # FeatureLinearPattern4(Num1, Spacing1, Num2, Spacing2, FlipDir1,
            #   FlipDir2, DName1, DName2, GeometryPattern, VaryInstance,
            #   HasOffset1, HasOffset2, CtrlByNum1, CtrlByNum2, FromCentroid1,
            #   FromCentroid2, RevOffset1, RevOffset2, Offset1, Offset2)
            try:
                feat = doc.FeatureManager.FeatureLinearPattern4(
                    count, spacing_m, 1, 0.0,
                    False, False,
                    "", "",
                    False, False,
                    False, False,
                    True, True,
                    False, False,
                    False, False,
                    0.0, 0.0)
                if feat:
                    method_used = "FeatureLinearPattern4"
            except Exception as e:
                logger.debug(f"FeatureLinearPattern4 failed: {e}")

            if feat is None:
                return self._result(False,
                    f"Linear pattern failed for '{pattern_feature}' along {direction}.",
                    SwErrors.swFeatureError)

            return self._result(True,
                f"Linear pattern: {count} instances, {spacing}{unit_str} spacing [{method_used}]",
                SwErrors.swSuccess,
                {"count": count, "spacing": spacing, "direction": direction,
                 "unit": unit_str, "api_method": method_used})

        except Exception as e:
            logger.error(f"Linear pattern error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Linear pattern error: {e}", SwErrors.swFeatureError)

    # ========================================================================
    # Draft (拔模)
    # ========================================================================

    def draft(self, angle_deg: float = 2,
              neutral_plane: str = "Top",
              face_names: List[str] = None) -> Dict:
        """
        Add draft angle to faces.
        For BWB: add draft to dovetail joints and motor mount slots.

        Args:
            angle_deg: Draft angle in degrees
            neutral_plane: Neutral reference plane
            face_names: Faces to draft (None = use selected faces)

        Returns:
            Result dictionary
        """
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            angle_rad = math.radians(angle_deg)

            plane_name = SwPlanes.get(neutral_plane)

            # Select neutral plane (mark 1) and the faces to draft (mark 2).
            # When faces are supplied we build the selection from scratch;
            # otherwise the caller's face selection is preserved.
            empty_callout = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
            if face_names:
                doc.ClearSelection2(True)
            plane_ok = doc.Extension.SelectByID2(plane_name, "PLANE", 0, 0, 0,
                                                 bool(face_names) is False, 1,
                                                 empty_callout, 0)
            if not plane_ok:
                return self._result(False,
                    f"Draft failed: could not select neutral plane '{plane_name}'.",
                    SwErrors.swSelectionError)

            if face_names:
                for name in face_names:
                    doc.Extension.SelectByID2(name, "FACE", 0, 0, 0,
                                              True, 2, empty_callout, 0)

            feat = None
            method_used = ""

            # InsertMultiFaceDraft(Angle, FlipDir, EdgeDraft, PropType,
            #                      IsStepDraft, IsBodyDraft)
            try:
                feat = doc.FeatureManager.InsertMultiFaceDraft(
                    angle_rad, False, False, 0, False, False)
                if feat:
                    method_used = "InsertMultiFaceDraft"
            except Exception as e:
                logger.debug(f"InsertMultiFaceDraft failed: {e}")

            if feat is None:
                try:
                    feat = doc.FeatureManager.InsertMfDraft2(
                        angle_rad, False, False, 0, False)
                    if feat:
                        method_used = "InsertMfDraft2"
                except Exception as e:
                    logger.debug(f"InsertMfDraft2 failed: {e}")

            if feat is None:
                return self._result(False,
                    "Draft failed. Select the faces to draft (face_names) and a neutral plane. "
                    "If both are selected, the draft API returned no feature - "
                    "SW 2023 requires an interactive draft.",
                    SwErrors.swFeatureError)

            return self._result(True,
                f"Draft: {angle_deg}° from {neutral_plane} [{method_used}]",
                SwErrors.swSuccess,
                {"angle_deg": angle_deg, "neutral_plane": plane_name,
                 "api_method": method_used})

        except Exception as e:
            logger.error(f"Draft error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Draft error: {e}", SwErrors.swFeatureError)
