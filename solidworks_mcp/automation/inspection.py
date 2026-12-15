"""
SolidWorks Assembly Inspection Operations
-----------------------------------------
Read-only inspection helpers that make large assemblies easier to understand
and audit without exporting anything or changing the model:

- assembly summary (component counts, suppression states, top-level types,
  bounding boxes, features, mates, custom properties);
- component tree / component search with world-space bounding boxes;
- file audit (unique files, missing files, unused files on disk);
- approximate bounding-box overlap search (fast collision screening);
- detailed mate listing, including mate entities on request;
- document custom properties.

All boxes returned by SolidWorks are world coordinates and meters internally;
the tools convert them to the configured display unit (mm by default).
"""

import logging
import os
import traceback
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from ..constants import SwErrors
from ..utils import com_get

logger = logging.getLogger(__name__)

# swComponentSuppressionState_e
_STATE_NAMES = {
    0: "suppressed",
    1: "lightweight",
    2: "fully_resolved",
}

_STATE_FILTERS = {
    "all": None,
    "any": None,
    "active": "active",
    "not_suppressed": "active",
    "resolved": "resolved",
    "fully_resolved": "resolved",
    "lightweight": "lightweight",
    "suppressed": "suppressed",
}

def _as_int(value: Any, default: int = -1) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _state_name(code: int) -> str:
    return _STATE_NAMES.get(code, f"unknown_{code}")


def _state_matches(code: int, state_filter: Optional[str]) -> bool:
    """Apply a normalized filter value (see _STATE_FILTERS)."""
    if state_filter is None:
        return True
    if state_filter == "active":
        return code != 0
    if state_filter == "resolved":
        return code == 2
    if state_filter == "lightweight":
        return code == 1
    if state_filter == "suppressed":
        return code == 0
    return True


def _normalize_state_filter(state: Optional[str]) -> Tuple[Optional[str], bool]:
    """Return (normalized_filter, valid)."""
    key = (state or "all").strip().lower()
    if key not in _STATE_FILTERS:
        return None, False
    return _STATE_FILTERS[key], True


class InspectionOperations:
    """
    Mixin with read-only assembly inspection operations.

    Requires the parent class to provide:
    - get_active_doc(): active document access
    - _get_doc_type(doc): document type id (2 = assembly)
    - _result(): standardized result factory
    - _units: UnitConverter instance
    """

    # ------------------------------------------------------------------
    # Low-level COM helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _doc_path(doc) -> str:
        return str(com_get(doc, "GetPathName", "") or "")

    @staticmethod
    def _doc_title(doc) -> str:
        return str(com_get(doc, "GetTitle", "") or "")

    @staticmethod
    def _config_names(doc) -> List[str]:
        try:
            names = com_get(doc, "GetConfigurationNames", None)
            if names is None:
                return []
            return [str(n) for n in names]
        except Exception:
            return []

    @staticmethod
    def _active_config_name(doc) -> str:
        try:
            cm = getattr(doc, "ConfigurationManager", None)
            if cm is None:
                return ""
            active = getattr(cm, "ActiveConfiguration", None)
            if active is None:
                return ""
            return str(com_get(active, "Name", "") or "")
        except Exception:
            return ""

    def _require_assembly(self):
        """Union of get_active_doc + assembly type check."""
        doc, err = self.get_active_doc()
        if err:
            return None, err
        if self._get_doc_type(doc) != 2:
            return None, self._result(
                False,
                "This tool requires an active assembly document.",
                SwErrors.swInvalidInput,
            )
        return doc, None

    def _get_components(self, doc, top_level_only: bool = False) -> List[Any]:
        """Flat component list via IAssemblyDoc.GetComponents."""
        try:
            comps = doc.GetComponents(bool(top_level_only))
        except Exception as e:
            logger.debug("GetComponents(%s) failed: %s", top_level_only, e)
            return []
        if comps is None:
            return []
        if isinstance(comps, (list, tuple)):
            return list(comps)
        try:
            return list(comps)
        except TypeError:
            return [comps]

    @staticmethod
    def _component_name(comp) -> str:
        name = com_get(comp, "Name2", "")
        if not name:
            name = com_get(comp, "Name", "")
        return str(name or "")

    @staticmethod
    def _component_path(comp) -> str:
        return str(com_get(comp, "GetPathName", "") or "")

    @staticmethod
    def _component_state(comp) -> int:
        return _as_int(com_get(comp, "GetSuppression", -1), -1)

    @staticmethod
    def _component_box_m(comp) -> Optional[List[float]]:
        """Return [xmin, ymin, zmin, xmax, ymax, zmax] in meters or None."""
        box = None
        try:
            box = comp.GetBox(False, False)
        except Exception:
            try:
                box = comp.GetBox(False)
            except Exception:
                return None
        if box is None:
            return None
        try:
            values = [float(v) for v in box]
        except (TypeError, ValueError):
            return None
        return values[:6] if len(values) >= 6 else None

    @staticmethod
    def _name_depth_parent(name: str) -> Tuple[int, Optional[str]]:
        """SolidWorks component Name2 is a '/'-separated instance path."""
        if not name:
            return 0, None
        depth = name.count("/")
        if depth == 0:
            return 0, None
        return depth, name.rsplit("/", 1)[0]

    def _make_record(self, comp) -> Dict[str, Any]:
        name = self._component_name(comp)
        path = self._component_path(comp)
        state = self._component_state(comp)
        depth, parent = self._name_depth_parent(name)
        return {
            "comp": comp,
            "name": name,
            "file": os.path.basename(path) if path else "",
            "path": path,
            "state": state,
            "depth": depth,
            "parent": parent,
        }

    def _scan_components(self, doc, top_level_only: bool = False) -> List[Dict[str, Any]]:
        comps = self._get_components(doc, top_level_only=top_level_only)
        return [self._make_record(c) for c in comps]

    def _unit_name(self, unit: Optional[str]) -> str:
        return unit or self._units.default_unit.value

    def _box_for_output(self, box_m: Optional[List[float]], unit: str) -> Optional[Dict[str, Any]]:
        if not box_m:
            return None
        values = [round(self._units.from_meters(v, unit), 4) for v in box_m[:6]]
        return {
            "min": values[:3],
            "max": values[3:6],
            "size": [
                round(values[3] - values[0], 4),
                round(values[4] - values[1], 4),
                round(values[5] - values[2], 4),
            ],
        }

    def _component_row(self, record: Dict[str, Any], unit: str,
                       include_box: bool = False,
                       include_paths: bool = False,
                       children_map: Optional[Counter] = None) -> Dict[str, Any]:
        row = {
            "depth": record["depth"],
            "name": record["name"],
            "file": record["file"],
            "state": _state_name(record["state"]),
            "state_code": record["state"],
        }
        if record["parent"]:
            row["parent"] = record["parent"]
        if children_map is not None:
            row["children"] = int(children_map.get(record["name"], 0))
        if include_paths:
            row["path"] = record["path"]
        if include_box:
            box = None
            if record["state"] != 0:
                box = self._box_for_output(
                    self._component_box_m(record["comp"]), unit
                )
            row["box"] = box
        return row

    def _children_map(self, records: List[Dict[str, Any]]) -> Counter:
        children = Counter()
        for r in records:
            if r["parent"]:
                children[r["parent"]] += 1
        return children

    def _top_level_types(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        counts = Counter(r["file"] or r["name"] for r in records)
        return [
            {"file": name, "count": count}
            for name, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ]

    # ------------------------------------------------------------------
    # Feature / mate helpers
    # ------------------------------------------------------------------

    def _feature_type_counts(self, doc) -> Dict[str, int]:
        counts: Counter = Counter()
        try:
            feat = com_get(doc, "FirstFeature")
            while feat is not None:
                ftype = com_get(feat, "GetTypeName2", "")
                if ftype:
                    counts[str(ftype)] += 1
                feat = com_get(feat, "GetNextFeature")
        except Exception as e:
            logger.debug("Feature traversal failed: %s", e)
        return dict(counts)

    def _mate_entities(self, feat) -> List[Dict[str, Any]]:
        """Best-effort mate entity extraction (component names per mate)."""
        entities: List[Dict[str, Any]] = []
        try:
            mate = com_get(feat, "GetSpecificFeature2")
            if mate is None:
                return entities
            try:
                count = _as_int(com_get(mate, "GetMateEntityCount", 0), 0)
            except Exception:
                count = 0
            for i in range(max(count, 0)):
                try:
                    entity = mate.MateEntity(i)
                except Exception:
                    try:
                        entity = mate.GetMateEntity(i)
                    except Exception:
                        break
                if entity is None:
                    continue
                comp = com_get(entity, "ReferenceComponent")
                if comp is None:
                    continue
                entities.append({
                    "component": self._component_name(comp),
                    "reference_type": com_get(entity, "ReferenceType", None),
                })
        except Exception as e:
            logger.debug("Mate entity extraction failed: %s", e)
        return entities

    def _collect_mates(self, doc, include_entities: bool = False) -> Tuple[List[Dict[str, Any]], List[str]]:
        """Return (mates, groups). Walks MateGroup sub-features."""
        mates: List[Dict[str, Any]] = []
        groups: List[str] = []
        try:
            feat = com_get(doc, "FirstFeature")
            while feat is not None:
                ftype = str(com_get(feat, "GetTypeName2", "") or "")
                if ftype in ("MateGroup", "MateFolder"):
                    group_name = str(com_get(feat, "Name", "") or "")
                    groups.append(group_name)
                    sub = com_get(feat, "GetFirstSubFeature")
                    while sub is not None:
                        stype = str(com_get(sub, "GetTypeName2", "") or "")
                        if stype.startswith("Mate"):
                            entry = {
                                "group": group_name,
                                "name": str(com_get(sub, "Name", "") or ""),
                                "type": stype,
                                "suppressed": bool(com_get(sub, "IsSuppressed", False)),
                            }
                            if include_entities:
                                entry["entities"] = self._mate_entities(sub)
                            mates.append(entry)
                        sub = com_get(sub, "GetNextSubFeature")
                elif ftype.startswith("Mate") and ftype not in ("MateGroup",):
                    entry = {
                        "group": "",
                        "name": str(com_get(feat, "Name", "") or ""),
                        "type": ftype,
                        "suppressed": bool(com_get(feat, "IsSuppressed", False)),
                    }
                    if include_entities:
                        entry["entities"] = self._mate_entities(feat)
                    mates.append(entry)
                feat = com_get(feat, "GetNextFeature")
        except Exception as e:
            logger.debug("Mate traversal failed: %s", e)
        return mates, groups

    # ------------------------------------------------------------------
    # Custom properties
    # ------------------------------------------------------------------

    def _properties(self, doc, configuration: str = "") -> Tuple[Dict[str, Any], Optional[str]]:
        props: Dict[str, Any] = {}
        try:
            ext = getattr(doc, "Extension", None)
            if ext is None:
                return props, "No ModelDocExtension"
            cpm = ext.CustomPropertyManager(configuration)
            if cpm is None:
                return props, "CustomPropertyManager returned None"
            names = com_get(cpm, "GetNames", None)
            for name in (names or []):
                key = str(name)
                value = ""
                resolved = ""
                try:
                    v = cpm.Get2(name)
                    if isinstance(v, (tuple, list)):
                        value = v[0] if len(v) > 0 else ""
                        resolved = v[1] if len(v) > 1 else ""
                    elif v is not None:
                        value = v
                except Exception:
                    try:
                        v = cpm.Get(name)
                        value = v if v is not None else ""
                    except Exception:
                        value = ""
                props[key] = {
                    "value": "" if value is None else str(value),
                    "resolved": "" if resolved is None else str(resolved),
                }
            return props, None
        except Exception as e:
            return props, str(e)

    def _document_section(self, doc) -> Dict[str, Any]:
        return {
            "title": self._doc_title(doc),
            "path": self._doc_path(doc),
            "configurations": self._config_names(doc),
            "active_configuration": self._active_config_name(doc),
        }

    # ------------------------------------------------------------------
    # Public tools
    # ------------------------------------------------------------------

    def get_document_properties(self, configuration: str = "") -> Dict:
        """Get custom properties of the active document / configuration."""
        try:
            doc, err = self.get_active_doc()
            if err:
                return err
            config = configuration or ""
            props, prop_err = self._properties(doc, config)
            data = {
                "document": self._doc_title(doc),
                "path": self._doc_path(doc),
                "configuration": config or "(document/default)",
                "configurations": self._config_names(doc),
                "active_configuration": self._active_config_name(doc),
                "property_count": len(props),
                "properties": props,
            }
            if prop_err:
                data["properties_error"] = prop_err
            return self._result(
                True,
                f"{len(props)} custom propert{'y' if len(props) == 1 else 'ies'} read",
                SwErrors.swSuccess,
                data,
            )
        except Exception as e:
            logger.error("Get document properties error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def get_assembly_summary(self, scope: str = "all", unit: str = None,
                             include_properties: bool = True) -> Dict:
        """
        One-call overview of the active assembly.

        Args:
            scope: "all" (full component tree, default) or "top" (top-level only, faster)
            unit: display unit for bounding boxes (default: configured unit)
            include_properties: include document custom properties
        """
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            scope = (scope or "all").strip().lower()
            if scope not in ("all", "top"):
                return self._result(False, "scope must be 'all' or 'top'",
                                    SwErrors.swInvalidInput)
            unit_str = self._unit_name(unit)

            top_records = self._scan_components(doc, top_level_only=True)
            if scope == "top":
                records = top_records
            else:
                records = self._scan_components(doc, top_level_only=False)

            by_state = Counter(_state_name(r["state"]) for r in records)
            files = {r["path"] for r in records if r["path"]}
            active_files = {r["path"] for r in records if r["path"] and r["state"] != 0}
            top_types = self._top_level_types(top_records)

            # Union of top-level component boxes (world coordinates, meters).
            mins = [float("inf")] * 3
            maxs = [float("-inf")] * 3
            boxed = 0
            for r in top_records:
                if r["state"] == 0:
                    continue
                box = self._component_box_m(r["comp"])
                if not box:
                    continue
                boxed += 1
                for i in range(3):
                    mins[i] = min(mins[i], box[i])
                    maxs[i] = max(maxs[i], box[i + 3])
            bbox = None
            if boxed:
                mn = [round(self._units.from_meters(v, unit_str), 4) for v in mins]
                mx = [round(self._units.from_meters(v, unit_str), 4) for v in maxs]
                bbox = {
                    "min": mn,
                    "max": mx,
                    "size": [round(mx[i] - mn[i], 4) for i in range(3)],
                    "unit": unit_str,
                    "method": "union of top-level component boxes (suppressed/suppressed-content skipped)",
                    "top_level_components_with_box": boxed,
                }

            mates, mate_groups = self._collect_mates(doc, include_entities=False)
            mate_types = Counter(m["type"] for m in mates)
            feature_types = self._feature_type_counts(doc)

            data = {
                "document": self._document_section(doc),
                "scope": scope,
                "components": {
                    "total": len(records),
                    "top_level": len(top_records),
                    "by_state": dict(by_state),
                    "unique_files": len(files),
                    "active_unique_files": len(active_files),
                    "top_level_types": top_types,
                },
                "bounding_box": bbox,
                "mates": {
                    "count": len(mates),
                    "by_type": dict(mate_types),
                    "groups": mate_groups,
                },
                "features": {
                    "count": sum(feature_types.values()),
                    "by_type": feature_types,
                },
            }
            if include_properties:
                props, prop_err = self._properties(doc, "")
                data["properties"] = props
                if prop_err:
                    data["properties_error"] = prop_err

            msg = (f"Assembly '{self._doc_title(doc)}': {len(records)} components "
                   f"(top-level {len(top_records)}, unique files {len(files)}), "
                   f"{len(mates)} mate(s)")
            if bbox:
                msg += "; bbox " + " x ".join(
                    f"{v:g}" for v in bbox["size"]
                ) + f" {unit_str}"
            return self._result(True, msg, SwErrors.swSuccess, data)
        except Exception as e:
            logger.error("Assembly summary error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def get_component_tree(self, max_depth: int = 2, name_contains: str = "",
                           state: str = "all", include_boxes: bool = False,
                           include_paths: bool = False, limit: int = 200,
                           unit: str = None) -> Dict:
        """List assembly components (flattened tree) with depth and state."""
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            state_filter, valid = _normalize_state_filter(state)
            if not valid:
                return self._result(
                    False,
                    f"Invalid state filter '{state}'. Valid: all, active, suppressed, "
                    f"lightweight, resolved/fully_resolved",
                    SwErrors.swInvalidInput,
                )
            try:
                max_depth = int(max_depth)
                limit = int(limit)
            except (TypeError, ValueError):
                return self._result(False, "max_depth and limit must be integers",
                                    SwErrors.swInvalidInput)
            if max_depth < 0:
                return self._result(False, "max_depth must be >= 0", SwErrors.swInvalidInput)
            if limit < 1:
                return self._result(False, "limit must be >= 1", SwErrors.swInvalidInput)

            unit_str = self._unit_name(unit)
            records = self._scan_components(doc, top_level_only=False)
            children = self._children_map(records)
            query = (name_contains or "").strip().lower()

            matched = []
            for r in records:
                if r["depth"] > max_depth:
                    continue
                if not _state_matches(r["state"], state_filter):
                    continue
                if query and query not in r["name"].lower() and query not in r["file"].lower():
                    continue
                matched.append(r)

            selected = matched[:limit]
            rows = [self._component_row(r, unit_str, include_boxes,
                                        include_paths, children)
                    for r in selected]
            data = {
                "total_components": len(records),
                "matched_count": len(matched),
                "returned_count": len(rows),
                "truncated": len(matched) > len(rows),
                "max_depth": max_depth,
                "state_filter": state,
                "components": rows,
            }
            msg = (f"{len(rows)} component(s) returned "
                   f"(matched {len(matched)} of {len(records)}, depth <= {max_depth})")
            return self._result(True, msg, SwErrors.swSuccess, data)
        except Exception as e:
            logger.error("Component tree error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def find_components(self, query: str, state: str = "all",
                        scope: str = "all", include_boxes: bool = True,
                        include_paths: bool = False, limit: int = 100,
                        unit: str = None) -> Dict:
        """Find assembly components by case-insensitive substring of name/path."""
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            query = (query or "").strip()
            if not query:
                return self._result(False, "query is required", SwErrors.swInvalidInput)
            state_filter, valid = _normalize_state_filter(state)
            if not valid:
                return self._result(False, f"Invalid state filter '{state}'",
                                    SwErrors.swInvalidInput)
            scope = (scope or "all").strip().lower()
            if scope not in ("all", "top"):
                return self._result(False, "scope must be 'all' or 'top'",
                                    SwErrors.swInvalidInput)
            try:
                limit = int(limit)
            except (TypeError, ValueError):
                return self._result(False, "limit must be an integer", SwErrors.swInvalidInput)
            if limit < 1:
                return self._result(False, "limit must be >= 1", SwErrors.swInvalidInput)

            unit_str = self._unit_name(unit)
            records = self._scan_components(doc, top_level_only=(scope == "top"))
            q = query.lower()
            # File basename may not be present in the instance name (e.g. virtual
            # components); match it too.
            matched = [
                r for r in records
                if (q in r["name"].lower() or q in r["file"].lower())
                and _state_matches(r["state"], state_filter)
            ]
            selected = matched[:limit]
            rows = []
            for r in selected:
                row = self._component_row(r, unit_str, include_boxes, include_paths)
                row["top_level"] = r["depth"] == 0
                rows.append(row)
            data = {
                "query": query,
                "scope": scope,
                "state_filter": state,
                "matched_count": len(matched),
                "returned_count": len(rows),
                "truncated": len(matched) > len(rows),
                "components": rows,
            }
            return self._result(
                True,
                f"{len(rows)} of {len(matched)} matching component(s) returned",
                SwErrors.swSuccess, data,
            )
        except Exception as e:
            logger.error("Find components error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def get_assembly_files(self, include_file_counts: bool = False,
                           include_unused_files: bool = True,
                           check_disk: bool = True, recursive: bool = False,
                           limit: int = 200) -> Dict:
        """Audit files referenced by the active assembly and files on disk."""
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            try:
                limit = int(limit)
            except (TypeError, ValueError):
                return self._result(False, "limit must be an integer", SwErrors.swInvalidInput)

            records = self._scan_components(doc, top_level_only=False)
            per_file: Dict[str, Dict[str, Any]] = {}
            unresolved = 0
            for r in records:
                path = r["path"]
                if not path:
                    unresolved += 1
                    continue
                entry = per_file.setdefault(path, {
                    "file": r["file"], "path": path,
                    "instances": 0, "active_instances": 0,
                })
                entry["instances"] += 1
                if r["state"] != 0:
                    entry["active_instances"] += 1

            missing = []
            for path in per_file:
                if not os.path.exists(path):
                    missing.append({"file": os.path.basename(path), "path": path})

            doc_path = self._doc_path(doc)
            root_dir = os.path.dirname(os.path.abspath(doc_path)) if doc_path else ""
            unused: List[str] = []
            disk_sld_count = None
            if check_disk and root_dir and os.path.isdir(root_dir):
                referenced_names = {os.path.basename(p).casefold() for p in per_file}
                root_name = os.path.basename(doc_path).casefold()
                disk_files: List[str] = []
                if recursive:
                    for dirpath, _dirs, filenames in os.walk(root_dir):
                        for fn in filenames:
                            if fn.lower().endswith((".sldprt", ".sldasm", ".slddrw")):
                                disk_files.append(os.path.join(dirpath, fn))
                else:
                    try:
                        for fn in os.listdir(root_dir):
                            if fn.lower().endswith((".sldprt", ".sldasm", ".slddrw")):
                                disk_files.append(os.path.join(root_dir, fn))
                    except OSError:
                        disk_files = []
                disk_files = [p for p in disk_files if not os.path.basename(p).startswith("~$")]
                disk_sld_count = len(disk_files)
                if include_unused_files:
                    for path in disk_files:
                        bn = os.path.basename(path)
                        if bn.casefold() == root_name:
                            continue
                        if bn.casefold() not in referenced_names:
                            unused.append(os.path.relpath(path, root_dir))

            data: Dict[str, Any] = {
                "document": self._doc_title(doc),
                "path": doc_path,
                "model_directory": root_dir,
                "total_instances": len(records),
                "unique_files": len(per_file),
                "unresolved_path_instances": unresolved,
                "missing_file_count": len(missing),
                "missing_files": missing,
                "folder_sld_file_count_excluding_temp": disk_sld_count,
                "unused_file_count": len(unused) if unused else 0,
                "unused_files_on_disk": unused,
            }
            if include_file_counts:
                entries = sorted(
                    per_file.values(),
                    key=lambda v: (-v["instances"], v["file"].casefold()),
                )
                data["file_count_total"] = len(entries)
                data["files"] = entries[:max(limit, 1)]
                data["files_truncated"] = len(entries) > len(data["files"])

            msg = (f"{len(per_file)} unique file(s) in {len(records)} component(s); "
                   f"missing {len(missing)}, unused on disk {len(unused)}")
            return self._result(True, msg, SwErrors.swSuccess, data)
        except Exception as e:
            logger.error("Assembly files error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def find_bbox_overlaps(self, scope: str = "top", focus: str = "",
                           min_overlap: float = 0.0, limit: int = 50,
                           unit: str = None) -> Dict:
        """
        Approximate collision screening by world-space bounding-box overlap.

        This is intentionally fast (no exact B-rep interference test). Use
        interference_check for exact verification of reported pairs.
        """
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            scope = (scope or "top").strip().lower()
            if scope not in ("top", "all"):
                return self._result(False, "scope must be 'top' or 'all'",
                                    SwErrors.swInvalidInput)
            try:
                limit = int(limit)
                min_overlap_value = float(min_overlap)
            except (TypeError, ValueError):
                return self._result(False, "limit/min_overlap must be numeric",
                                    SwErrors.swInvalidInput)
            if limit < 1:
                return self._result(False, "limit must be >= 1", SwErrors.swInvalidInput)
            unit_str = self._unit_name(unit)
            min_m = self._units.to_meters(min_overlap_value, unit_str)
            focus_l = (focus or "").strip().lower()

            records = self._scan_components(doc, top_level_only=(scope == "top"))
            if focus_l:
                focused = [
                    r for r in records
                    if focus_l in r["name"].lower() or focus_l in r["file"].lower()
                ]
                focus_names = {r["name"] for r in focused}
            else:
                focus_names = None

            # Collect boxes for active components in scope.
            boxes = []
            missing_boxes = 0
            for r in records:
                if r["state"] == 0:
                    continue
                box = self._component_box_m(r["comp"])
                if not box:
                    missing_boxes += 1
                    continue
                boxes.append((r, box))

            pairs = []
            n = len(boxes)
            scale = self._units.from_meters(1.0, unit_str)
            for i in range(n):
                r1, b1 = boxes[i]
                for j in range(i + 1, n):
                    r2, b2 = boxes[j]
                    if focus_names is not None and r1["name"] not in focus_names and r2["name"] not in focus_names:
                        continue
                    # Skip parent/child pairs (their boxes always overlap).
                    n1, n2 = r1["name"], r2["name"]
                    if n1.startswith(n2 + "/") or n2.startswith(n1 + "/"):
                        continue
                    ox = min(b1[3], b2[3]) - max(b1[0], b2[0])
                    if ox <= min_m:
                        continue
                    oy = min(b1[4], b2[4]) - max(b1[1], b2[1])
                    if oy <= min_m:
                        continue
                    oz = min(b1[5], b2[5]) - max(b1[2], b2[2])
                    if oz <= min_m:
                        continue
                    vol_m3 = ox * oy * oz
                    pairs.append({
                        "component1": n1,
                        "file1": r1["file"],
                        "component2": n2,
                        "file2": r2["file"],
                        "overlap_size": [round(ox * scale, 4),
                                         round(oy * scale, 4),
                                         round(oz * scale, 4)],
                        "overlap_volume": round(vol_m3 * scale ** 3, 4),
                        "overlap_box_m": [
                            [round(v, 6) for v in (max(b1[0], b2[0]), max(b1[1], b2[1]), max(b1[2], b2[2]))],
                            [round(v, 6) for v in (min(b1[3], b2[3]), min(b1[4], b2[4]), min(b1[5], b2[5]))],
                        ],
                    })

            pairs.sort(key=lambda p: p["overlap_volume"], reverse=True)
            total = len(pairs)
            pairs = pairs[:limit]
            data = {
                "scope": scope,
                "focus": focus or None,
                "unit": unit_str,
                "min_overlap": min_overlap_value,
                "components_checked": len(boxes),
                "components_without_box": missing_boxes,
                "overlap_count": total,
                "returned_count": len(pairs),
                "truncated": total > len(pairs),
                "warning": "Bounding-box overlaps are approximate; confirm with interference_check.",
                "overlaps": pairs,
            }
            msg = (f"{total} bounding-box overlap pair(s) found"
                   + (f" (showing {len(pairs)})" if total > len(pairs) else ""))
            return self._result(True, msg, SwErrors.swSuccess, data)
        except Exception as e:
            logger.error("BBox overlap error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)

    def list_mates(self, include_entities: bool = False) -> Dict:
        """List mates in the active assembly (MateGroup sub-features included)."""
        try:
            doc, err = self._require_assembly()
            if err:
                return err
            mates, groups = self._collect_mates(doc, include_entities=bool(include_entities))
            mate_types = Counter(m["type"] for m in mates)
            data = {
                "mate_count": len(mates),
                "mate_types": dict(mate_types),
                "mate_groups": groups,
                "mates": mates,
            }
            return self._result(
                True,
                f"{len(mates)} mate(s) found; groups: {len(groups)}; "
                f"types: {dict(mate_types)}",
                SwErrors.swSuccess, data,
            )
        except Exception as e:
            logger.error("List mates error: %s\n%s", e, traceback.format_exc())
            return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
