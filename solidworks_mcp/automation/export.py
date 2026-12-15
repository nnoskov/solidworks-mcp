"""
SolidWorks Export Operations
----------------------------
Multi-format export: STEP, STL, IGES, Parasolid.
Ported from solidworks-automation-skill sw_export.py.
"""

import os
import logging
import traceback
from typing import Dict

import win32com.client
import pythoncom

from ..constants import SwErrors

logger = logging.getLogger(__name__)


# STL quality settings
STL_QUALITY_COARSE = 1
STL_QUALITY_FINE = 0


class ExportOperations:
    """
    Mixin class for multi-format export operations.

    Requires parent class to have:
    - get_active_doc(): Document access method
    - _result(): Result factory method
    - _units: UnitConverter instance
    """

    def export_document(self, output_path: str, export_format: str = "step",
                        stl_quality: str = "fine",
                        export_appearances: bool = True,
                        step_ap: str = "214") -> Dict:
        """
        Export the active document to STEP, STL, IGES, or Parasolid format.

        Args:
            output_path: Absolute output file path
            export_format: "step", "stl", "iges", "parasolid"
            stl_quality: "fine" or "coarse" (STL only)
            export_appearances: STEP only. Include appearances (colors/materials)
                via SolidWorks' "Export appearances" preference. True/False sets
                the preference for this export; None keeps the current setting.
                Note: STEP stores appearances/colors, not raster texture maps.
            step_ap: STEP only. "203" or "214" (default "214"; AP214 is required
                to keep color/appearance data). None keeps the current preference.

        Returns:
            Result dictionary with success status and error/warning codes
        """
        restore_errors = []
        try:
            doc, err = self.get_active_doc()
            if err:
                return err

            # Normalize path
            output_path = os.path.abspath(os.path.expandvars(output_path))

            # Ensure parent directory exists
            parent = os.path.dirname(output_path)
            if parent:
                os.makedirs(parent, exist_ok=True)

            fmt = export_format.lower().strip().lstrip(".")
            is_step = fmt in ("step", "stp")
            doc.ClearSelection2(True)

            errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
            warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)

            orig_step_ap = None
            orig_appearances = None
            applied_step_ap = None
            applied_appearances = None

            if is_step:
                if step_ap is not None:
                    ap = str(step_ap).strip().upper().replace("AP", "")
                    if ap not in ("203", "214"):
                        return self._result(
                            False,
                            f"Unsupported step_ap '{step_ap}'. Use '203' or '214' "
                            f"(AP214 preserves appearances/colors).",
                            SwErrors.swInvalidInput,
                        )
                    try:
                        orig_step_ap = int(
                            self._sw_app.GetUserPreferenceIntegerValue(75)
                        )
                        self._sw_app.SetUserPreferenceIntegerValue(75, int(ap))
                        applied_step_ap = int(ap)
                    except Exception as e:
                        if orig_step_ap is not None:
                            try:
                                self._sw_app.SetUserPreferenceIntegerValue(
                                    75, orig_step_ap
                                )
                            except Exception:
                                pass
                        return self._result(
                            False,
                            f"Could not set STEP AP preference: {e}",
                            SwErrors.swExportError,
                        )

                if export_appearances is not None:
                    try:
                        orig_appearances = bool(
                            self._sw_app.GetUserPreferenceToggle(787)
                        )
                        self._sw_app.SetUserPreferenceToggle(
                            787, bool(export_appearances)
                        )
                        applied_appearances = bool(export_appearances)
                    except Exception as e:
                        # Non-fatal: keep whatever preference is currently set.
                        logger.warning(
                            "Could not set STEP appearance preference: %s", e
                        )

            try:
                # Set STL quality before export
                if fmt == "stl":
                    quality_val = (STL_QUALITY_FINE if stl_quality == "fine"
                                   else STL_QUALITY_COARSE)
                    try:
                        doc.SetUserPreferenceIntegerValue(78, quality_val)  # swSTLQuality
                    except Exception:
                        pass  # Non-critical, proceed anyway

                # Use generic Extension.SaveAs — SolidWorks auto-detects format
                # from the output file extension.
                empty_export = win32com.client.VARIANT(pythoncom.VT_DISPATCH, None)
                success = doc.Extension.SaveAs(
                    output_path, 0, 1, empty_export, errors, warnings
                )
            finally:
                # Never leave the user's STEP preferences changed.
                if orig_step_ap is not None:
                    try:
                        self._sw_app.SetUserPreferenceIntegerValue(
                            75, orig_step_ap
                        )
                    except Exception as e:
                        restore_errors.append(
                            f"swStepAP restore failed: {e}"
                        )
                if orig_appearances is not None:
                    try:
                        self._sw_app.SetUserPreferenceToggle(
                            787, orig_appearances
                        )
                    except Exception as e:
                        restore_errors.append(
                            f"swStepExportAppearances restore failed: {e}"
                        )

            ext = os.path.splitext(output_path)[1].upper()
            error_code = errors.value
            warning_code = warnings.value

            exists = os.path.exists(output_path)
            size = os.path.getsize(output_path) if exists else 0

            ok = bool(success) and exists and size > 0
            message = (
                f"Export to {ext}: {'OK' if ok else 'FAILED'} "
                f"(errors={error_code}, warnings={warning_code}, size={size}B)"
            )
            if is_step:
                message += (
                    f" [STEP AP{applied_step_ap if applied_step_ap else 'unchanged'},"
                    f" appearances={applied_appearances}]"
                )
            data = {
                "output_path": output_path,
                "format": fmt,
                "exists": exists,
                "size_bytes": size,
                "solidworks_error_code": error_code,
                "solidworks_warning_code": warning_code,
                "stl_quality": stl_quality if fmt == "stl" else None,
                "step_ap": applied_step_ap,
                "export_appearances": applied_appearances,
            }
            if restore_errors:
                data["preference_restore_errors"] = restore_errors
            return self._result(
                ok,
                message,
                SwErrors.swSuccess if ok else SwErrors.swExportError,
                data,
            )

        except Exception as e:
            logger.error(f"Export error: {e}\n{traceback.format_exc()}")
            return self._result(False, f"Export error: {e}", SwErrors.swExportError,
                              {"traceback": traceback.format_exc()})
