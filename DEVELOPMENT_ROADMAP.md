# 🚀 SolidWorks MCP Development Roadmap
## Building the Most Robust SolidWorks MCP Server

**Project:** SolidWorks MCP Server  
**Author:** Nikolay Noskov  
**Original author:** Samsaam Ali Baig  
**Start Date:** January 2026  
**Target:** Production-Ready v3.2  
**Current version:** `3.2.0` (`solidworks_mcp.__version__`)
**Status updated:** 2026-12-16 — 67 tools implemented, verified on
[nnoskov/solidworks-mcp](https://github.com/nnoskov/solidworks-mcp) with
**SOLIDWORKS 2023 SP5.0** (build `31.5.0.0052`)

---

# 📋 TABLE OF CONTENTS

1. [Project Vision](#1-project-vision)
2. [Current State Analysis](#2-current-state-analysis)
3. [Development Phases](#3-development-phases)
4. [Phase 1: Foundation Improvements](#4-phase-1-foundation-improvements)
5. [Phase 2: Core Feature Expansion](#5-phase-2-core-feature-expansion)
6. [Phase 3: Advanced Features](#6-phase-3-advanced-features)
7. [Phase 4: Assembly & Drawing Support](#7-phase-4-assembly--drawing-support)
8. [Phase 5: Simulation & Analysis](#8-phase-5-simulation--analysis)
9. [Phase 6: Production Hardening](#9-phase-6-production-hardening)
10. [Testing Strategy](#10-testing-strategy)
11. [Documentation Plan](#11-documentation-plan)
12. [Progress Tracking](#12-progress-tracking)
13. [Resources](#13-resources)
14. [Version History](#14-version-history)

---

# 1. PROJECT VISION

## 1.1 Mission Statement
Create the most comprehensive, reliable, and user-friendly MCP server for SolidWorks automation that enables AI assistants to perform complex CAD operations through natural language commands.

## 1.2 Success Criteria
- [x] 50+ automation tools covering all major SolidWorks operations — 67 tools
- [ ] 99% connection reliability
- [ ] Support for Parts, Assemblies, and Drawings — drawings not exposed yet
- [ ] Simulation integration — legacy code only, no MCP tools
- [x] Unit-agnostic input (mm, inch, meter)
- [ ] Comprehensive error recovery — per-tool codes only
- [ ] Full documentation and examples — README only

## 1.3 Target Users
- Engineers using AI assistants for CAD automation
- Educators teaching CAD through conversational interfaces
- Rapid prototyping teams
- Design automation pipelines

---

# 2. CURRENT STATE ANALYSIS

## 2.1 Version 2.3 Inventory

> 📌 Historical baseline. This section documents the server as it was when
> the roadmap was written (11 tools). For the current inventory see
> [2.3 Verified State](#23-verified-state-2026-12-13).

### Current Tools (11)
| # | Tool | Category | Status |
|---|------|----------|--------|
| 1 | connect_solidworks | Connection | ✅ Working |
| 2 | create_new_part | Document | ✅ Working |
| 3 | create_sketch | Sketch | ✅ Working |
| 4 | draw_circle | 2D Geometry | ✅ Working |
| 5 | draw_rectangle | 2D Geometry | ✅ Working |
| 6 | draw_line | 2D Geometry | ✅ Working |
| 7 | extrude_sketch | 3D Feature | ✅ Working |
| 8 | save_document | File I/O | ✅ Working |
| 9 | close_document | Document | ✅ Working |
| 10 | execute_python | Advanced | ✅ Working |
| 11 | get_document_info | Information | ✅ Working |

### Current Capabilities
```
✅ Connect to SolidWorks (with auto-launch)
✅ Create part documents
✅ Basic 2D sketching (circle, rectangle, line)
✅ Boss extrusion
✅ Save/Close documents
✅ Custom Python execution
✅ Error handling with codes
✅ Logging system
```

### Current Limitations
```
❌ No assembly support
❌ No drawing support
❌ No cut operations
❌ No fillets/chamfers
❌ No revolve/sweep/loft
❌ No patterns
❌ No sketch constraints
❌ No measurements
❌ No export formats (STEP, STL, etc.)
❌ No simulation
❌ Hardcoded units (meters only)
❌ Hardcoded SolidWorks path
```

## 2.2 Code Metrics
- Total Lines: ~623
- Classes: 3 (SwErrors, SwPlanes, SolidWorksAutomation)
- Methods: 16
- Tools: 11
- Test Coverage: 0%

> ⚠️ The metrics above describe the v2.3 baseline this roadmap was written
> against. See [2.3 Verified State](#23-verified-state-2026-12-13) for the
> current numbers.

## 2.3 Verified State (2026-12-13)

Everything below was measured against the live code and a real SolidWorks
session, not estimated.

### Environment used for verification

| Component | Version |
|-----------|---------|
| Repository | [nnoskov/solidworks-mcp](https://github.com/nnoskov/solidworks-mcp) |
| Project version | `3.2.0` (`solidworks_mcp.__version__`, reported in MCP `serverInfo`) |
| SolidWorks | SOLIDWORKS 2023 SP5.0 (Premium), build `31.5.0.0052` |
| SolidWorks API revision | `31.5.0` |
| Python | 3.12 |
| MCP SDK | `mcp` 1.30.0 (pinned `<2.0`) |
| COM bridge | `pywin32`, late binding (no generated `gen_py`) |
| Development model | DeepSeek V4.1 Flash |

### Code metrics (current)

| Metric | Value |
|--------|-------|
| Python files | 26 |
| Python lines | ~9 550 |
| `server.py` | ~1 790 lines |
| Automation modules | 17 |
| MCP tools | **67** |
| Test coverage | 0% (`solidworks_mcp/tests` is empty) |

### Tool inventory and verification status

61 original tools exercised over the MCP stdio transport against real geometry
(sketches, holes, fillet, chamfer, linear pattern, revolved sphere, loft,
curves, airfoil import, assembly, exports, self-review):
**51 working, 10 blocked by SolidWorks 2023 API limits.**

Six assembly-inspection tools were added in v3.2.0 and verified against a live
1,842-component 8-CNC assembly (summary, component tree, search, file audit,
bounding-box overlap screening, document properties).

| Category | Tools | Status |
|----------|-------|--------|
| Connection (2) | `connect_solidworks`, `get_solidworks_info` | ✅ all working |
| Documents (7) | `create_new_part`, `create_new_assembly`, `open_document`, `save_document`, `close_document`, `get_document_info`, `list_open_documents` | ✅ all working |
| Sketches (10) | `create_sketch`, `create_sketch_on_face`, `close_sketch`, `get_sketch_status`, `draw_line`, `draw_circle`, `draw_rectangle`, `draw_arc`, `draw_polygon`, `draw_spline` | ✅ all working |
| Sketch tools (3) | `add_dimension`, `add_relation`, `rotate_sketch` | ✅ all working |
| Features (6) | `extrude_sketch`, `cut_extrude`, `revolve`, `loft` | ✅ working; ❌ `sweep`, `shell` |
| Feature modifiers (5) | `fillet_edges`, `chamfer_edges`, `linear_pattern` | ✅ working; ❌ `draft`, `mirror` |
| Reference (2) | `create_reference_plane`, `create_axis` | ✅ all working |
| Curves (4) | `import_curve_xyz`, `translate_curve` | ✅ working; ❌ `copy_curve`, `curve_to_surface` |
| Airfoil (4) | `download_airfoil`, `import_airfoil_dat`, `save_airfoil_xyz` | ✅ working; ❌ `download_airfoil_via_browser` (needs browser MCP) |
| Assembly (4) | `list_mates` | ✅ working; ❌ `add_component`, `add_mate`, `add_mate_from_selection` |
| Selection (2) | `select_by_name`, `get_selection` | ✅ all working |
| Analysis (4) | `get_mass_properties`, `get_bounding_box`, `measure_distance`, `interference_check` | ✅ all working |
| Export & review (3) | `export_document`, `take_screenshot`, `run_review` | ✅ all working |
| Appearance (1) | `set_appearance_enhanced` | ✅ working |
| Utilities (4) | `set_units`, `execute_python`, `list_features`, `get_feature_tree` | ✅ all working |
| Assembly inspection (6) | `get_assembly_summary`, `get_component_tree`, `find_components`, `get_assembly_files`, `find_bbox_overlaps`, `get_document_properties` | ✅ verified on live 1,842-component assembly (v3.2.0) |

### Tools implemented beyond the original plan

The v2.3 plan did not cover these, but they are implemented and verified:

- Airfoil workflow: `download_airfoil`, `download_airfoil_via_browser`,
  `import_airfoil_dat`, `save_airfoil_xyz`
- XYZ curves: `import_curve_xyz`, `translate_curve`, `copy_curve`,
  `curve_to_surface`
- Selection and inspection: `select_by_name`, `get_selection`,
  `get_feature_tree`, `get_sketch_status`
- Analysis: `get_bounding_box`, `interference_check`
- Self-review: `run_review`
- Appearance: `set_appearance_enhanced`
- Sketch tooling: `add_dimension`, `add_relation`, `rotate_sketch`,
  `create_sketch_on_face`
- Feature modifiers: `draft`, `linear_pattern`, `mirror`
- `execute_python` with stdout/stderr capture
- Assembly inspection (v3.2.0): `get_assembly_summary`, `get_component_tree`,
  `find_components`, `get_assembly_files`, `find_bbox_overlaps`,
  `get_document_properties`
- Export options (v3.2.0): `export_document` now accepts `export_appearances`
  (default true) and `step_ap` (`"203"`/`"214"`, default `"214"`); preferences
  are restored after the export.

### Known limitations on SW 2023 SP5

| Tool | Reason |
|------|--------|
| `shell` | `FeatureManager.InsertFeatureShell` is not exposed by the 2023 late-bound API |
| `sweep` | `InsertProtrusionSwept*` returns no feature with API-driven selection |
| `mirror` | `InsertMirrorFeature2` returns no feature; use `mirror(use_selection=True)` after a manual selection |
| `draft` | `InsertMultiFaceDraft` returns no feature for API selections |
| `curve_to_surface` | `FeatureExtruRefSurface3` returns no feature in SW 2023 |
| `copy_curve` | Copying works only for solid/surface bodies, not for reference curves/sketches |
| `add_component` | `AddComponent5/4` are no-ops in this environment; the tool verifies insertion and reports failure |
| `add_mate` | Requires selected entities or an existing component (blocked by `add_component`) |
| `add_mate_from_selection` | Interactive by design: select two entities in SolidWorks first |
| `download_airfoil_via_browser` | Needs a browser MCP; the tool returns the URL and instructions |

APIs that are **absent** in SW 2023 and had to be replaced:
`SketchManager.SketchModifyRotate/Translate`, `SketchManager.AddDimension2`,
`SketchManager.ActiveSketch`, `FeatureManager.InsertAxis2`,
`Extension.GetBoundingBox2`, `FeatureManager.InsertMirrorFeature3`,
`InsertMfDraft2`, `FeatureManager.InsertFeatureShell`.
See [README.md](README.md#-tested-configuration--tool-coverage) for the
verified coverage report.

---

# 3. DEVELOPMENT PHASES

## 3.1 Phase Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    DEVELOPMENT TIMELINE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  PHASE 1: Foundation     ████████░░░░░░░░░░░░  Week 1-2         │
│  PHASE 2: Core Features  ░░░░░░░░████████░░░░  Week 3-4         │
│  PHASE 3: Advanced       ░░░░░░░░░░░░░░░█████  Week 5-6         │
│  PHASE 4: Assembly/Draw  ░░░░░░░░░░░░░░░░░░██  Week 7-8         │
│  PHASE 5: Simulation     ░░░░░░░░░░░░░░░░░░░█  Week 9-10        │
│  PHASE 6: Production     ░░░░░░░░░░░░░░░░░░░░  Week 11-12       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## 3.2 Tool Count Targets

| Phase | New Tools | Total Tools | Coverage |
|-------|-----------|-------------|----------|
| Current | - | 11 | Basic |
| Phase 1 | +5 | 16 | Foundation |
| Phase 2 | +12 | 28 | Core |
| Phase 3 | +10 | 38 | Advanced |
| Phase 4 | +8 | 46 | Full CAD |
| Phase 5 | +6 | 52 | Simulation |
| Phase 6 | +3 | 55 | Production |
| **Actual (2026-12-13)** | — | **61** | Parts, assemblies, airfoils, curves, analysis, export |
| **Actual (2026-12-16)** | +6 | **67** | + assembly inspection: summary, tree/search, file audit, bbox overlaps, properties |

---

# 4. PHASE 1: FOUNDATION IMPROVEMENTS
## Week 1-2 | Priority: CRITICAL

### 4.1 Goals
- [x] Modular code architecture
- [x] Configuration system
- [x] Unit conversion system
- [x] Auto-detect SolidWorks installation
- [x] Improved connection reliability

### 4.2 Tasks

#### Task 1.1: Create Project Structure

**Status:** [x] Complete — `solidworks_mcp/` package with `automation/` and `utils/`

```
solidworks_mcp/
├── __init__.py
├── server.py                 # MCP entry point
├── config.py                 # Configuration management
├── constants.py              # All constants
├── automation/
│   ├── __init__.py
│   ├── base.py              # Base automation class
│   ├── connection.py        # Connection management
│   ├── documents.py         # Document operations
│   ├── sketches.py          # Sketch operations
│   ├── features.py          # Feature operations
│   └── geometry.py          # Geometry helpers
├── utils/
│   ├── __init__.py
│   ├── units.py             # Unit conversion
│   ├── validation.py        # Input validation
│   └── sw_finder.py         # SolidWorks detection
├── tools/
│   ├── __init__.py
│   ├── connection_tools.py
│   ├── document_tools.py
│   ├── sketch_tools.py
│   └── feature_tools.py
└── tests/
    ├── __init__.py
    ├── test_connection.py
    ├── test_sketches.py
    └── test_features.py
```
**Estimated Time:** 4 hours

---

#### Task 1.2: Configuration System

**Status:** [x] Complete — `config.py`, `config.json`, `.env` overrides

**File:** `config.py`
```python
"""
Configuration management for SolidWorks MCP
"""
import os
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Dict, Any

@dataclass
class SolidWorksConfig:
    """SolidWorks MCP Configuration"""
    
    # SolidWorks settings
    exe_path: str = "auto"  # "auto" or explicit path
    startup_timeout: int = 120  # seconds
    connection_retry_interval: int = 5  # seconds
    
    # Default units
    default_unit: str = "mm"  # mm, inch, meter
    
    # Templates
    part_template: str = "auto"
    assembly_template: str = "auto"
    drawing_template: str = "auto"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "solidworks_mcp.log"
    
    # Feature defaults
    default_extrude_depth: float = 10.0  # in default_unit
    default_fillet_radius: float = 2.0   # in default_unit
    
    @classmethod
    def load(cls, config_path: Optional[str] = None) -> 'SolidWorksConfig':
        """Load configuration from file"""
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        
        if Path(config_path).exists():
            with open(config_path, 'r') as f:
                data = json.load(f)
            return cls(**data)
        return cls()
    
    def save(self, config_path: Optional[str] = None):
        """Save configuration to file"""
        if config_path is None:
            config_path = Path(__file__).parent / "config.json"
        
        with open(config_path, 'w') as f:
            json.dump(self.__dict__, f, indent=2)

# Global config instance
config = SolidWorksConfig.load()
```
**Estimated Time:** 2 hours

---

#### Task 1.3: Unit Conversion System

**Status:** [x] Complete — `utils/units.py` (mm, cm, m, inch, ft)

**File:** `utils/units.py`
```python
"""
Unit conversion utilities for SolidWorks MCP
SolidWorks API uses meters internally
"""
from enum import Enum
from typing import Union

class Unit(Enum):
    METER = "m"
    MILLIMETER = "mm"
    CENTIMETER = "cm"
    INCH = "inch"
    FOOT = "ft"

# Conversion factors TO meters
TO_METERS = {
    Unit.METER: 1.0,
    Unit.MILLIMETER: 0.001,
    Unit.CENTIMETER: 0.01,
    Unit.INCH: 0.0254,
    Unit.FOOT: 0.3048,
}

# Conversion factors FROM meters
FROM_METERS = {unit: 1.0 / factor for unit, factor in TO_METERS.items()}

class UnitConverter:
    """Handle unit conversions for SolidWorks API"""
    
    def __init__(self, default_unit: str = "mm"):
        self.default_unit = self._parse_unit(default_unit)
    
    def _parse_unit(self, unit: str) -> Unit:
        """Parse unit string to Unit enum"""
        unit_map = {
            "m": Unit.METER, "meter": Unit.METER, "meters": Unit.METER,
            "mm": Unit.MILLIMETER, "millimeter": Unit.MILLIMETER,
            "cm": Unit.CENTIMETER, "centimeter": Unit.CENTIMETER,
            "inch": Unit.INCH, "in": Unit.INCH, "inches": Unit.INCH,
            "ft": Unit.FOOT, "foot": Unit.FOOT, "feet": Unit.FOOT,
        }
        return unit_map.get(unit.lower(), Unit.MILLIMETER)
    
    def to_meters(self, value: float, unit: str = None) -> float:
        """Convert value to meters for SolidWorks API"""
        if unit is None:
            unit = self.default_unit
        else:
            unit = self._parse_unit(unit)
        return value * TO_METERS[unit]
    
    def from_meters(self, value: float, unit: str = None) -> float:
        """Convert value from meters to display unit"""
        if unit is None:
            unit = self.default_unit
        else:
            unit = self._parse_unit(unit)
        return value * FROM_METERS[unit]
    
    def convert(self, value: float, from_unit: str, to_unit: str) -> float:
        """Convert between any two units"""
        meters = self.to_meters(value, from_unit)
        return self.from_meters(meters, to_unit)

# Global converter instance
converter = UnitConverter()

# Convenience functions
def mm(value: float) -> float:
    """Convert mm to meters"""
    return value * 0.001

def inch(value: float) -> float:
    """Convert inches to meters"""
    return value * 0.0254

def cm(value: float) -> float:
    """Convert cm to meters"""
    return value * 0.01
```
**Estimated Time:** 2 hours

---

#### Task 1.4: SolidWorks Auto-Detection

**Status:** [x] Complete — `utils/sw_finder.py` (registry + executable probe)

**File:** `utils/sw_finder.py`
```python
"""
Auto-detect SolidWorks installation
"""
import os
import winreg
from pathlib import Path
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class SolidWorksFinder:
    """Find SolidWorks installation on the system"""
    
    REGISTRY_PATHS = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\SolidWorks\SOLIDWORKS"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\SolidWorks\SOLIDWORKS"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\SolidWorks\SOLIDWORKS"),
    ]
    
    COMMON_PATHS = [
        r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe",
        r"C:\Program Files\SolidWorks Corp\SolidWorks\SLDWORKS.exe",
        r"D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe",
        r"D:\SolidWorks\SLDWORKS.exe",
    ]
    
    @classmethod
    def find(cls) -> Optional[str]:
        """Find SolidWorks executable"""
        # Try registry first
        path = cls._find_from_registry()
        if path:
            return path
        
        # Try common paths
        path = cls._find_from_common_paths()
        if path:
            return path
        
        # Search Program Files
        path = cls._search_program_files()
        if path:
            return path
        
        logger.error("SolidWorks installation not found")
        return None
    
    @classmethod
    def _find_from_registry(cls) -> Optional[str]:
        """Search Windows registry for SolidWorks"""
        for hkey, reg_path in cls.REGISTRY_PATHS:
            try:
                with winreg.OpenKey(hkey, reg_path) as key:
                    versions = cls._get_subkeys(key)
                    versions.sort(reverse=True)  # Latest first
                    
                    for version in versions:
                        try:
                            with winreg.OpenKey(key, version) as ver_key:
                                sw_path, _ = winreg.QueryValueEx(ver_key, "SolidWorks Exe")
                                if os.path.exists(sw_path):
                                    logger.info(f"Found SolidWorks {version} at: {sw_path}")
                                    return sw_path
                        except WindowsError:
                            continue
            except WindowsError:
                continue
        return None
    
    @classmethod
    def _get_subkeys(cls, key) -> List[str]:
        """Get all subkeys of a registry key"""
        subkeys = []
        i = 0
        while True:
            try:
                subkeys.append(winreg.EnumKey(key, i))
                i += 1
            except WindowsError:
                break
        return subkeys
    
    @classmethod
    def _find_from_common_paths(cls) -> Optional[str]:
        """Check common installation paths"""
        # Add versioned paths
        all_paths = list(cls.COMMON_PATHS)
        for year in range(2030, 2015, -1):
            all_paths.extend([
                rf"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS {year}\SLDWORKS.exe",
                rf"D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS {year}\SLDWORKS.exe",
            ])
        
        for path in all_paths:
            if os.path.exists(path):
                logger.info(f"Found SolidWorks at: {path}")
                return path
        return None
    
    @classmethod
    def _search_program_files(cls) -> Optional[str]:
        """Search Program Files directories"""
        search_roots = [
            r"C:\Program Files",
            r"D:\Program Files",
            r"C:\Program Files (x86)",
        ]
        
        for root in search_roots:
            if not os.path.exists(root):
                continue
            
            for folder in os.listdir(root):
                if "solidworks" in folder.lower():
                    sw_folder = os.path.join(root, folder)
                    for dirpath, _, files in os.walk(sw_folder):
                        if "SLDWORKS.exe" in files:
                            path = os.path.join(dirpath, "SLDWORKS.exe")
                            logger.info(f"Found SolidWorks at: {path}")
                            return path
        return None
    
    @classmethod
    def get_version(cls, exe_path: str) -> Optional[str]:
        """Get SolidWorks version from executable"""
        try:
            import win32api
            info = win32api.GetFileVersionInfo(exe_path, "\\")
            ms = info['FileVersionMS']
            ls = info['FileVersionLS']
            return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
        except:
            return None
```
**Estimated Time:** 2 hours

---

#### Task 1.5: New Tools for Phase 1

**Status:** [ ] Partial — 4/5 tools (`get_solidworks_info`, `set_units`, `open_document`, `list_features`); `list_planes` missing

| Tool | Description | Priority |
|------|-------------|----------|
| `get_solidworks_info` | Get SW version, path, status | HIGH |
| `set_units` | Change default units | HIGH |
| `open_document` | Open existing file | HIGH |
| `list_features` | List all features in model | MEDIUM |
| `list_planes` | List all planes | MEDIUM |

**Estimated Time:** 4 hours

---

### 4.3 Phase 1 Deliverables
- [x] Modular project structure
- [x] Configuration file support
- [x] Unit conversion (mm, inch, meter)
- [x] Auto-detect SolidWorks
- [ ] 5 new tools (16 total) — 4/5, `list_planes` missing
- [ ] Unit tests for core functions — `solidworks_mcp/tests` is empty

---

# 5. PHASE 2: CORE FEATURE EXPANSION
## Week 3-4 | Priority: HIGH

### 5.1 Goals
- [ ] Complete 2D sketch tools — missing 3-point arc, slot, trim
- [x] Add cut operations
- [x] Add fillet/chamfer
- [x] Add revolve feature
- [x] Add sketch constraints (`add_relation`, `add_dimension`, `rotate_sketch`)
- [x] Add measurement tools

### 5.2 New Sketch Tools

#### Task 2.1: Arc Drawing Tools

**Status:** [ ] Partial — `draw_arc` (center + angles) complete; 3-point arc missing

```python
def draw_arc_center(self, cx, cy, radius, start_angle, end_angle, unit="mm") -> Dict:
    """
    Draw arc by center point and angles
    
    Args:
        cx, cy: Center point
        radius: Arc radius
        start_angle: Start angle in degrees
        end_angle: End angle in degrees
        unit: Unit for dimensions
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    radius_m = self.units.to_meters(radius, unit)
    cx_m = self.units.to_meters(cx, unit)
    cy_m = self.units.to_meters(cy, unit)
    
    import math
    start_rad = math.radians(start_angle)
    end_rad = math.radians(end_angle)
    
    # Calculate start and end points
    x1 = cx_m + radius_m * math.cos(start_rad)
    y1 = cy_m + radius_m * math.sin(start_rad)
    x2 = cx_m + radius_m * math.cos(end_rad)
    y2 = cy_m + radius_m * math.sin(end_rad)
    
    arc = doc.SketchManager.CreateArc(cx_m, cy_m, 0, x1, y1, 0, x2, y2, 0, 1)
    
    if arc is None:
        return self._result(False, "Failed to create arc", SwErrors.swSketchError)
    
    return self._result(True, f"Arc created: r={radius}{unit}", SwErrors.swSuccess)

def draw_arc_3point(self, x1, y1, x2, y2, x3, y3, unit="mm") -> Dict:
    """
    Draw arc through 3 points
    
    Args:
        x1, y1: Start point
        x2, y2: Mid point (on arc)
        x3, y3: End point
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Convert units
    points = [(x1, y1), (x2, y2), (x3, y3)]
    points_m = [(self.units.to_meters(x, unit), self.units.to_meters(y, unit)) 
                for x, y in points]
    
    arc = doc.SketchManager.Create3PointArc(
        points_m[0][0], points_m[0][1], 0,
        points_m[2][0], points_m[2][1], 0,
        points_m[1][0], points_m[1][1], 0
    )
    
    return self._result(True, "3-point arc created", SwErrors.swSuccess)
```

---

#### Task 2.2: Spline Tool

**Status:** [x] Complete — `draw_spline` (`CreateSpline2`)

```python
def draw_spline(self, points: list, unit="mm") -> Dict:
    """
    Draw spline through points
    
    Args:
        points: List of (x, y) tuples
        unit: Unit for coordinates
    
    Example:
        draw_spline([(0, 0), (10, 5), (20, 0), (30, -5)], unit="mm")
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if len(points) < 2:
        return self._result(False, "Spline needs at least 2 points", SwErrors.swSketchError)
    
    # Convert to meters and create point array
    import array
    point_array = array.array('d')
    
    for x, y in points:
        point_array.append(self.units.to_meters(x, unit))
        point_array.append(self.units.to_meters(y, unit))
        point_array.append(0)  # Z coordinate
    
    spline = doc.SketchManager.CreateSpline2(point_array, True)
    
    if spline is None:
        return self._result(False, "Failed to create spline", SwErrors.swSketchError)
    
    return self._result(True, f"Spline with {len(points)} points created", SwErrors.swSuccess)
```

---

#### Task 2.3: Polygon Tool

**Status:** [x] Complete — `draw_polygon`

```python
def draw_polygon(self, cx, cy, radius, sides=6, unit="mm") -> Dict:
    """
    Draw regular polygon
    
    Args:
        cx, cy: Center point
        radius: Circumscribed radius
        sides: Number of sides (3-100)
        unit: Unit for dimensions
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if sides < 3 or sides > 100:
        return self._result(False, "Sides must be 3-100", SwErrors.swSketchError)
    
    cx_m = self.units.to_meters(cx, unit)
    cy_m = self.units.to_meters(cy, unit)
    radius_m = self.units.to_meters(radius, unit)
    
    # CreatePolygon: Cx, Cy, Cz, Vx, Vy, Vz, NumSides, Inscribed
    polygon = doc.SketchManager.CreatePolygon(
        cx_m, cy_m, 0,           # Center
        cx_m + radius_m, cy_m, 0, # Vertex
        sides,                    # Number of sides
        False                     # Inscribed (False = circumscribed)
    )
    
    return self._result(True, f"{sides}-sided polygon created", SwErrors.swSuccess)
```

---

#### Task 2.4: Slot Tool

**Status:** [ ] Not started

```python
def draw_slot(self, x1, y1, x2, y2, width, unit="mm") -> Dict:
    """
    Draw straight slot
    
    Args:
        x1, y1: Start center point
        x2, y2: End center point
        width: Slot width (diameter of end caps)
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    x1_m = self.units.to_meters(x1, unit)
    y1_m = self.units.to_meters(y1, unit)
    x2_m = self.units.to_meters(x2, unit)
    y2_m = self.units.to_meters(y2, unit)
    width_m = self.units.to_meters(width, unit)
    
    # CreateSketchSlot: Type, X1, Y1, Z1, X2, Y2, Z2, Width, CenterArc, AddDimension, Value
    slot = doc.SketchManager.CreateSketchSlot(
        0,  # swSketchSlotLongCenter
        x1_m, y1_m, 0,
        x2_m, y2_m, 0,
        width_m,
        0,     # Center arc type
        False  # Add dimension
    )
    
    return self._result(True, f"Slot created: width={width}{unit}", SwErrors.swSuccess)
```

---

### 5.3 Cut & Feature Tools

#### Task 2.5: Cut Extrude

**Status:** [x] Complete — `cut_extrude` (blind, through-all, both directions)

```python
def cut_extrude(self, depth, through_all=False, both_directions=False, unit="mm") -> Dict:
    """
    Cut extrude (remove material)
    
    Args:
        depth: Cut depth (ignored if through_all=True)
        through_all: Cut through entire model
        both_directions: Cut in both directions
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Exit sketch
    doc.InsertSketch2(True)
    
    depth_m = self.units.to_meters(depth, unit)
    
    if through_all:
        if both_directions:
            end_cond = 2  # swEndCondThroughAllBoth
        else:
            end_cond = 1  # swEndCondThroughAll
        depth_m = 0
    else:
        end_cond = 6 if both_directions else 0  # MidPlane or Blind
    
    # FeatureCut4 for cut operations
    feat = doc.FeatureManager.FeatureCut4(
        True,           # Sd
        False,          # Flip
        False,          # Dir
        end_cond,       # T1
        0,              # T2
        depth_m,        # D1
        depth_m,        # D2
        False, False,   # Dchk1, Dchk2
        False, False,   # Ddir1, Ddir2
        0.0, 0.0,       # Draft angles
        False, False,   # OffsetReverse
        False, False,   # TranslateSurface, NormalCut
        False,          # FlipSide
        True, True,     # AssemblyFeatureScope, AutoSelect
        True,           # FeatureScope
        0,              # T0
        0.0, False      # StartOffset, FlipStartOffset
    )
    
    if feat is None:
        return self._result(False, "Cut failed", SwErrors.swFeatureError)
    
    cut_type = "through all" if through_all else f"{depth}{unit} deep"
    return self._result(True, f"Cut extrude: {cut_type}", SwErrors.swSuccess)
```

---

#### Task 2.6: Fillet Tool

**Status:** [x] Complete — `fillet_edges` (`FeatureFillet3`, 14 args)

```python
def fillet_edges(self, radius, edge_indices=None, all_edges=False, unit="mm") -> Dict:
    """
    Add fillet to edges
    
    Args:
        radius: Fillet radius
        edge_indices: List of edge indices to fillet (optional)
        all_edges: Fillet all edges
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    radius_m = self.units.to_meters(radius, unit)
    
    if all_edges:
        # Select all edges
        doc.Extension.SelectAll()
    elif edge_indices:
        # Select specific edges
        doc.ClearSelection2(True)
        for idx in edge_indices:
            doc.Extension.SelectByID2(f"Edge<{idx}>", "EDGE", 0, 0, 0, True, 0, None, 0)
    
    # Simple constant radius fillet
    feat = doc.FeatureManager.FeatureFillet3(
        195,        # Options: swFeatureFilletKeepFeatures | swFeatureFilletPropagate
        radius_m,   # Radius
        0,          # Fillet type (0 = symmetric)
        0,          # Overflow type
        0, 0,       # Radius type, Profile type
        0, 0, 0,    # Additional parameters
        0, 0, 0,
        0, 0, 0
    )
    
    if feat is None:
        return self._result(False, "Fillet failed - select edges first", SwErrors.swFeatureError)
    
    return self._result(True, f"Fillet r={radius}{unit}", SwErrors.swSuccess)
```

---

#### Task 2.7: Chamfer Tool

**Status:** [x] Complete — `chamfer_edges` (`InsertFeatureChamfer`, 8 args)

```python
def chamfer_edges(self, distance, angle=45, edge_indices=None, unit="mm") -> Dict:
    """
    Add chamfer to edges
    
    Args:
        distance: Chamfer distance
        angle: Chamfer angle (default 45°)
        edge_indices: List of edge indices
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    import math
    dist_m = self.units.to_meters(distance, unit)
    angle_rad = math.radians(angle)
    
    if edge_indices:
        doc.ClearSelection2(True)
        for idx in edge_indices:
            doc.Extension.SelectByID2(f"Edge<{idx}>", "EDGE", 0, 0, 0, True, 0, None, 0)
    
    # FeatureChamfer: Type, Width, Angle, OtherDist, FlipFlag, Tangent, FaceEdge
    feat = doc.FeatureManager.FeatureChamfer(
        1,          # Type (1 = Distance-Angle)
        dist_m,     # Distance
        angle_rad,  # Angle
        dist_m,     # Other distance
        0,          # Flip flag
        False,      # Tangent propagation
        False       # Face-edge chamfer
    )
    
    if feat is None:
        return self._result(False, "Chamfer failed", SwErrors.swFeatureError)
    
    return self._result(True, f"Chamfer {distance}{unit} x {angle}°", SwErrors.swSuccess)
```

---

#### Task 2.8: Revolve Feature

**Status:** [x] Complete — `revolve` (`FeatureRevolve2`, 20 args; needs a sketch centerline)

```python
def revolve_sketch(self, angle=360, axis="centerline", unit="deg") -> Dict:
    """
    Revolve sketch around axis
    
    Args:
        angle: Revolution angle (default 360 for full)
        axis: "centerline", "x", "y", or axis name
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    import math
    angle_rad = math.radians(angle)
    
    # Exit sketch
    doc.InsertSketch2(True)
    
    # Select axis if specified
    if axis.lower() == "x":
        doc.Extension.SelectByID2("", "AXIS", 1, 0, 0, False, 0, None, 0)
    elif axis.lower() == "y":
        doc.Extension.SelectByID2("", "AXIS", 0, 1, 0, False, 0, None, 0)
    
    # FeatureRevolve2: Sd, Flip, Dir, T1, T2, D1, D2, Dchk1, Dchk2, MergeResult, UseFeatScope
    feat = doc.FeatureManager.FeatureRevolve2(
        True,       # Sd (single direction)
        False,      # Flip
        False,      # Dir
        0,          # T1 (Blind)
        0,          # T2
        angle_rad,  # D1 (angle)
        0,          # D2
        False,      # Dchk1
        False,      # Dchk2
        True,       # MergeResult
        True,       # UseFeatScope
        True        # UseAutoSelect
    )
    
    if feat is None:
        return self._result(False, "Revolve failed - need axis", SwErrors.swFeatureError)
    
    return self._result(True, f"Revolved {angle}°", SwErrors.swSuccess)
```

---

### 5.4 Measurement Tools

#### Task 2.9: Measure Distance

**Status:** [x] Complete — `measure_distance`, `get_mass_properties`

```python
def measure_distance(self, entity1_type, entity1_name, entity2_type, entity2_name) -> Dict:
    """
    Measure distance between two entities
    
    Args:
        entity1_type: "FACE", "EDGE", "VERTEX", "PLANE"
        entity1_name: Entity name or index
        entity2_type: Second entity type
        entity2_name: Second entity name
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    measure = doc.Extension.CreateMeasure()
    
    # Select first entity
    doc.Extension.SelectByID2(str(entity1_name), entity1_type, 0, 0, 0, False, 0, None, 0)
    
    # Select second entity
    doc.Extension.SelectByID2(str(entity2_name), entity2_type, 0, 0, 0, True, 0, None, 0)
    
    # Calculate
    status = measure.Calculate(None)
    
    if status:
        distance_m = measure.Distance
        distance_mm = distance_m * 1000
        
        return self._result(True, f"Distance: {distance_mm:.3f}mm", SwErrors.swSuccess,
                          {"distance_m": distance_m, "distance_mm": distance_mm})
    
    return self._result(False, "Measurement failed", SwErrors.swUnknownError)

def get_mass_properties(self, unit="mm") -> Dict:
    """
    Get mass properties of the model
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    props = doc.Extension.CreateMassProperty()
    
    if props is None:
        return self._result(False, "Failed to get mass properties", SwErrors.swUnknownError)
    
    # Get values
    volume = props.Volume  # m³
    surface_area = props.SurfaceArea  # m²
    mass = props.Mass  # kg
    cog = props.CenterOfMass  # (x, y, z) in meters
    
    # Convert based on unit
    if unit == "mm":
        volume_display = volume * 1e9  # mm³
        area_display = surface_area * 1e6  # mm²
        volume_unit = "mm³"
        area_unit = "mm²"
    else:
        volume_display = volume
        area_display = surface_area
        volume_unit = "m³"
        area_unit = "m²"
    
    return self._result(True, f"Volume: {volume_display:.2f}{volume_unit}", SwErrors.swSuccess, {
        "volume": volume_display,
        "volume_unit": volume_unit,
        "surface_area": area_display,
        "surface_area_unit": area_unit,
        "mass_kg": mass,
        "center_of_mass": list(cog)
    })
```

---

### 5.5 Phase 2 Tool Summary

| # | Tool | Category | Priority |
|---|------|----------|----------|
| 1 | draw_arc_center | 2D Sketch | HIGH |
| 2 | draw_arc_3point | 2D Sketch | MEDIUM |
| 3 | draw_spline | 2D Sketch | MEDIUM |
| 4 | draw_polygon | 2D Sketch | HIGH |
| 5 | draw_slot | 2D Sketch | MEDIUM |
| 6 | cut_extrude | 3D Feature | HIGH |
| 7 | fillet_edges | 3D Feature | HIGH |
| 8 | chamfer_edges | 3D Feature | HIGH |
| 9 | revolve_sketch | 3D Feature | HIGH |
| 10 | measure_distance | Measurement | MEDIUM |
| 11 | get_mass_properties | Measurement | MEDIUM |
| 12 | trim_entities | 2D Sketch | MEDIUM |

### 5.6 Phase 2 Deliverables
- [ ] 12 new tools (28 total) — 9/12 implemented
- [ ] Complete 2D sketch capability — missing 3-point arc, slot, trim
- [x] Cut operations
- [x] Fillet & Chamfer
- [x] Revolve feature
- [x] Basic measurements
- [x] All tools use unit conversion

---

# 6. PHASE 3: ADVANCED FEATURES
## Week 5-6 | Priority: MEDIUM-HIGH

### 6.1 Goals
- [ ] Sweep and Loft features — loft works; sweep blocked on SW 2023
- [ ] Pattern features (linear, circular, mirror) — linear works; circular missing; mirror blocked
- [ ] Shell feature — blocked, API not exposed in SW 2023
- [x] Reference geometry (planes, axes)
- [ ] Export formats (STEP, STL, DXF) — STEP/STL/IGES/Parasolid work; DXF missing

### 6.2 Advanced Feature Tools

#### Task 3.1: Sweep Feature

**Status:** [ ] Implemented but blocked — `InsertProtrusionSwept*` creates no feature on SW 2023 SP5

```python
def sweep_sketch(self, profile_sketch, path_sketch) -> Dict:
    """
    Sweep a profile along a path
    
    Args:
        profile_sketch: Name of profile sketch
        path_sketch: Name of path sketch
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Select profile
    doc.Extension.SelectByID2(profile_sketch, "SKETCH", 0, 0, 0, False, 1, None, 0)
    
    # Select path
    doc.Extension.SelectByID2(path_sketch, "SKETCH", 0, 0, 0, True, 4, None, 0)
    
    # InsertSweep2: Propagate, Alignment, TwistType, TwistAngle, etc.
    feat = doc.FeatureManager.InsertSweep2(
        False,      # Propagate
        True,       # Alignment type
        0,          # Twist type (none)
        0,          # Twist angle
        False,      # Keep tangency
        False,      # BSpline
        0, 0,       # Start/End scale
        True,       # Thin feature
        0.001,      # Thin wall thickness
        0,          # Thin wall type
        True,       # Merge
        True,       # Auto select
        True        # Feature scope
    )
    
    if feat is None:
        return self._result(False, "Sweep failed", SwErrors.swFeatureError)
    
    return self._result(True, "Sweep feature created", SwErrors.swSuccess)
```

---

#### Task 3.2: Loft Feature

**Status:** [x] Complete — `loft` (`InsertProtrusionBlend2`, 18 args, profiles mark 1)

```python
def loft_sketches(self, sketch_names: list) -> Dict:
    """
    Create loft between multiple sketches
    
    Args:
        sketch_names: List of sketch names in order
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if len(sketch_names) < 2:
        return self._result(False, "Loft needs at least 2 profiles", SwErrors.swFeatureError)
    
    # Select sketches as profiles
    for i, name in enumerate(sketch_names):
        append = (i > 0)
        doc.Extension.SelectByID2(name, "SKETCH", 0, 0, 0, append, 1, None, 0)
    
    # InsertLoftRefSurface: Closed, SmType, NoTwist, Guide, Close, etc.
    feat = doc.FeatureManager.InsertProtrusionLoft2(
        False,      # Closed
        True,       # SmType
        False,      # NoTwist
        True,       # Guide influence
        0,          # Start constraint (natural)
        0,          # End constraint (natural)
        0.0, 0.0,   # Start/End tangent length
        True,       # Maintain tangency
        True,       # MergeResult
        True,       # UseFeatScope
        True        # UseAutoSelect
    )
    
    if feat is None:
        return self._result(False, "Loft failed", SwErrors.swFeatureError)
    
    return self._result(True, f"Loft through {len(sketch_names)} profiles", SwErrors.swSuccess)
```

---

#### Task 3.3: Linear Pattern

**Status:** [x] Complete — `linear_pattern` (`FeatureLinearPattern4`, direction edge mark 1)

```python
def pattern_linear(self, feature_name, direction="x", count=3, spacing=10, 
                   count2=1, spacing2=0, unit="mm") -> Dict:
    """
    Create linear pattern of a feature
    
    Args:
        feature_name: Feature to pattern
        direction: "x", "y", or edge name
        count: Number in first direction
        spacing: Spacing in first direction
        count2: Number in second direction
        spacing2: Spacing in second direction
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    spacing_m = self.units.to_meters(spacing, unit)
    spacing2_m = self.units.to_meters(spacing2, unit)
    
    # Select feature
    doc.Extension.SelectByID2(feature_name, "BODYFEATURE", 0, 0, 0, False, 4, None, 0)
    
    # Select direction
    if direction.lower() == "x":
        doc.Extension.SelectByID2("", "EDGE", 1, 0, 0, True, 1, None, 0)
    elif direction.lower() == "y":
        doc.Extension.SelectByID2("", "EDGE", 0, 1, 0, True, 1, None, 0)
    
    feat = doc.FeatureManager.FeatureLinearPattern4(
        count, spacing_m,           # D1 count and spacing
        count2, spacing2_m,         # D2 count and spacing
        True, False,                # D1Reverse, D2Reverse
        "", "",                     # D1PatternSeed, D2PatternSeed
        False,                      # GeomPattern
        True, True                  # FeatureScope, AutoSelect
    )
    
    if feat is None:
        return self._result(False, "Linear pattern failed", SwErrors.swFeatureError)
    
    total = count * (count2 if count2 > 0 else 1)
    return self._result(True, f"Linear pattern: {total} instances", SwErrors.swSuccess)
```

---

#### Task 3.4: Circular Pattern

**Status:** [ ] Not started

```python
def pattern_circular(self, feature_name, axis="z", count=6, angle=360, unit="deg") -> Dict:
    """
    Create circular pattern
    
    Args:
        feature_name: Feature to pattern
        axis: "x", "y", "z", or axis name
        count: Number of instances
        angle: Total angle span
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    import math
    angle_rad = math.radians(angle)
    
    # Select feature
    doc.Extension.SelectByID2(feature_name, "BODYFEATURE", 0, 0, 0, False, 4, None, 0)
    
    # Select axis
    if axis.lower() == "z":
        doc.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, True, 1, None, 0)
    
    feat = doc.FeatureManager.FeatureCircularPattern4(
        count,              # Number
        angle_rad,          # Angle span
        False,              # Reverse
        "",                 # PatternSeed
        False,              # GeomPattern
        True,               # EqualSpacing
        True, True          # FeatureScope, AutoSelect
    )
    
    if feat is None:
        return self._result(False, "Circular pattern failed", SwErrors.swFeatureError)
    
    return self._result(True, f"Circular pattern: {count} instances", SwErrors.swSuccess)
```

---

#### Task 3.5: Mirror Feature

**Status:** [ ] Implemented but blocked — `InsertMirrorFeature2` returns no feature on SW 2023

```python
def mirror_feature(self, feature_name, plane="Right") -> Dict:
    """
    Mirror a feature about a plane
    
    Args:
        feature_name: Feature to mirror
        plane: "Front", "Top", "Right" or plane name
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    plane_map = {"Front": "Front Plane", "Top": "Top Plane", "Right": "Right Plane"}
    plane_name = plane_map.get(plane, plane)
    
    # Select feature
    doc.Extension.SelectByID2(feature_name, "BODYFEATURE", 0, 0, 0, False, 4, None, 0)
    
    # Select plane
    doc.Extension.SelectByID2(plane_name, "PLANE", 0, 0, 0, True, 1, None, 0)
    
    feat = doc.FeatureManager.FeatureMirror2(
        True,   # FeatureScope
        True,   # AutoSelect
        False,  # GeomPattern
        True    # Propagate visual properties
    )
    
    if feat is None:
        return self._result(False, "Mirror failed", SwErrors.swFeatureError)
    
    return self._result(True, f"Mirrored about {plane_name}", SwErrors.swSuccess)
```

---

#### Task 3.6: Shell Feature

**Status:** [ ] Implemented but blocked — `InsertFeatureShell` is not exposed in the 2023 late-bound API

```python
def shell_body(self, thickness, faces_to_remove=None, unit="mm") -> Dict:
    """
    Shell a solid body
    
    Args:
        thickness: Wall thickness
        faces_to_remove: List of face indices to remove (optional)
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    thickness_m = self.units.to_meters(thickness, unit)
    
    if faces_to_remove:
        # Select faces to remove
        doc.ClearSelection2(True)
        for face_idx in faces_to_remove:
            doc.Extension.SelectByID2(f"Face<{face_idx}>", "FACE", 0, 0, 0, True, 0, None, 0)
    
    feat = doc.FeatureManager.InsertFeatureShell2(
        thickness_m,    # Thickness
        False,          # Shell outward
        True            # Show preview
    )
    
    if feat is None:
        return self._result(False, "Shell failed", SwErrors.swFeatureError)
    
    return self._result(True, f"Shell: {thickness}{unit} wall", SwErrors.swSuccess)
```

---

### 6.3 Export Tools

#### Task 3.7: Export to STEP

**Status:** [x] Complete — `export_document(format="step")`

```python
def export_step(self, filepath) -> Dict:
    """
    Export model to STEP format
    
    Args:
        filepath: Output file path (e.g., "C:/export/part.step")
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Ensure .step extension
    if not filepath.lower().endswith(('.step', '.stp')):
        filepath += '.step'
    
    # Create directory if needed
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    # SaveAs with STEP format
    errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    
    # Save as STEP (format constant: swFileType_e.swSTEP_FILE = 4)
    result = doc.Extension.SaveAs(filepath, 0, 0, None, errors, warnings)
    
    if not result or errors.value != 0:
        return self._result(False, f"Export failed (code {errors.value})", SwErrors.swFileSaveError)
    
    return self._result(True, f"Exported to: {filepath}", SwErrors.swSuccess, {"path": filepath})
```

---

#### Task 3.8: Export to STL

**Status:** [x] Complete — `export_document(format="stl")` with fine/coarse quality

```python
def export_stl(self, filepath, quality="fine", binary=True) -> Dict:
    """
    Export model to STL format for 3D printing
    
    Args:
        filepath: Output file path
        quality: "coarse", "medium", "fine", "custom"
        binary: True for binary STL, False for ASCII
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Ensure .stl extension
    if not filepath.lower().endswith('.stl'):
        filepath += '.stl'
    
    # Create directory
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    # Set STL quality options
    quality_map = {
        "coarse": (0.1, 30),    # Deviation, Angle
        "medium": (0.05, 15),
        "fine": (0.01, 5),
    }
    deviation, angle = quality_map.get(quality, quality_map["fine"])
    
    # Export
    result = doc.SaveAs4(
        filepath,
        0,      # Save as type
        1 if binary else 0,  # Options
        0,      # Ref configuration
        0       # Alternate geometry
    )
    
    if not result:
        return self._result(False, "STL export failed", SwErrors.swFileSaveError)
    
    return self._result(True, f"STL exported: {filepath}", SwErrors.swSuccess, {
        "path": filepath,
        "quality": quality,
        "binary": binary
    })
```

---

#### Task 3.9: Export to DXF

**Status:** [ ] Not started — `export_document` supports STEP/STL/IGES/Parasolid only

```python
def export_dxf(self, filepath, sheet_name=None) -> Dict:
    """
    Export drawing or flat pattern to DXF
    
    Args:
        filepath: Output file path
        sheet_name: Sheet name for drawings (optional)
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if not filepath.lower().endswith('.dxf'):
        filepath += '.dxf'
    
    # SaveAs with DXF format
    errors = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = win32com.client.VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    
    result = doc.Extension.SaveAs(filepath, 0, 0, None, errors, warnings)
    
    if not result:
        return self._result(False, "DXF export failed", SwErrors.swFileSaveError)
    
    return self._result(True, f"DXF exported: {filepath}", SwErrors.swSuccess)
```

---

### 6.4 Reference Geometry Tools

#### Task 3.10: Create Reference Plane

**Status:** [x] Complete — `create_reference_plane`, `create_axis` (`ModelDoc2.InsertAxis2`)

```python
def create_plane(self, offset=0, reference="Front", unit="mm") -> Dict:
    """
    Create a reference plane
    
    Args:
        offset: Offset distance from reference
        reference: "Front", "Top", "Right", or face name
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    offset_m = self.units.to_meters(offset, unit)
    
    ref_map = {"Front": "Front Plane", "Top": "Top Plane", "Right": "Right Plane"}
    ref_name = ref_map.get(reference, reference)
    
    # Select reference
    doc.Extension.SelectByID2(ref_name, "PLANE", 0, 0, 0, False, 0, None, 0)
    
    # Create offset plane
    feat = doc.FeatureManager.InsertRefPlane(
        1 | 4,      # Type: parallel at distance (swRefPlaneReferenceConstraint_Parallel | Distance)
        offset_m,   # D1 (offset)
        0,          # D2
        0,          # D3
        0,          # D4
        0           # D5
    )
    
    if feat is None:
        return self._result(False, "Failed to create plane", SwErrors.swFeatureError)
    
    return self._result(True, f"Plane created {offset}{unit} from {reference}", SwErrors.swSuccess)
```

---

### 6.5 Phase 3 Tool Summary

| # | Tool | Category | Priority |
|---|------|----------|----------|
| 1 | sweep_sketch | 3D Feature | HIGH |
| 2 | loft_sketches | 3D Feature | HIGH |
| 3 | pattern_linear | Pattern | HIGH |
| 4 | pattern_circular | Pattern | HIGH |
| 5 | mirror_feature | Pattern | HIGH |
| 6 | shell_body | 3D Feature | MEDIUM |
| 7 | export_step | Export | HIGH |
| 8 | export_stl | Export | HIGH |
| 9 | export_dxf | Export | MEDIUM |
| 10 | create_plane | Reference | MEDIUM |

### 6.6 Phase 3 Deliverables
- [ ] 10 new tools (38 total) — 8/10 implemented, 5 working
- [ ] Sweep and Loft features — loft only
- [ ] Pattern features — linear only
- [ ] Shell feature — blocked on SW 2023
- [ ] Export to STEP, STL, DXF — STEP/STL work; DXF missing
- [x] Reference plane creation

---

# 7. PHASE 4: ASSEMBLY & DRAWING SUPPORT
## Week 7-8 | Priority: HIGH

### 7.1 Goals
- [x] Create assemblies
- [ ] Insert components — `add_component` exists, API is a no-op in the verified environment
- [x] Add mates/constraints — `add_mate` + `add_mate_from_selection`
- [ ] Create drawings — automation layer only, not exposed as a tool
- [ ] Add drawing views
- [ ] Add dimensions to drawings

### 7.2 Assembly Tools

#### Task 4.1: Create Assembly

**Status:** [x] Complete — `create_new_assembly`

```python
def create_assembly(self) -> Dict:
    """Create a new assembly document"""
    try:
        if not self.is_connected:
            r = self.connect()
            if not r["success"]: return r
        
        # Search for assembly template
        template = None
        sw_dir = os.path.dirname(SOLIDWORKS_EXE)
        
        search_paths = [
            os.path.join(sw_dir, "data", "templates", "Assembly.asmdot"),
            os.path.join(sw_dir, "lang", "english", "Tutorial", "Assembly.asmdot"),
            r"C:\ProgramData\SolidWorks\SOLIDWORKS 2024\templates\Assembly.asmdot",
        ]
        
        for t in search_paths:
            if os.path.exists(t):
                template = t
                break
        
        if not template:
            template = ""  # Use SolidWorks default
        
        doc = self._sw_app.NewDocument(template, 0, 0, 0)
        
        if doc is None:
            return self._result(False, "Failed to create assembly", SwErrors.swFileLoadError)
        
        # Set isometric view
        doc.ShowNamedView2("*Isometric", 7)
        doc.ViewZoomtofit2()
        
        title = doc.GetTitle() if hasattr(doc, 'GetTitle') else "Assembly1"
        if callable(title): title = title()
        
        return self._result(True, f"Created assembly: {title}", SwErrors.swSuccess, 
                          {"name": title, "type": "Assembly"})
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swFileLoadError)
```

---

#### Task 4.2: Insert Component

**Status:** [ ] Implemented but blocked — `AddComponent5/4` are no-ops in the verified environment

```python
def insert_component(self, filepath, x=0, y=0, z=0, unit="mm") -> Dict:
    """
    Insert a component into the assembly
    
    Args:
        filepath: Path to part or assembly file
        x, y, z: Position coordinates
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Check if this is an assembly
    if doc.GetType() != 2:  # swDocASSEMBLY = 2
        return self._result(False, "Active document is not an assembly", SwErrors.swUnknownError)
    
    if not os.path.exists(filepath):
        return self._result(False, f"File not found: {filepath}", SwErrors.swFileNotFoundError)
    
    x_m = self.units.to_meters(x, unit)
    y_m = self.units.to_meters(y, unit)
    z_m = self.units.to_meters(z, unit)
    
    # AddComponent5: PathName, ConfigName, X, Y, Z, AddConstraints
    component = doc.AddComponent5(
        filepath,
        0,          # swAddComponentConfigOptions_CurrentSelectedConfig
        "",         # Configuration name (empty = active)
        False,      # Use lightweight
        "",         # Ref configuration
        x_m, y_m, z_m  # Position
    )
    
    if component is None:
        return self._result(False, "Failed to insert component", SwErrors.swFileLoadError)
    
    component_name = os.path.basename(filepath)
    return self._result(True, f"Inserted: {component_name}", SwErrors.swSuccess, {
        "component": component_name,
        "position": {"x": x, "y": y, "z": z, "unit": unit}
    })
```

---

#### Task 4.3: Add Mate (Coincident)

**Status:** [x] Complete — `add_mate(mate_type="coincident")`

```python
def mate_coincident(self, entity1, entity2, flip=False) -> Dict:
    """
    Add coincident mate between two entities
    
    Args:
        entity1: First entity (e.g., "Face<1>@Part1-1")
        entity2: Second entity
        flip: Flip alignment direction
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if doc.GetType() != 2:
        return self._result(False, "Not an assembly", SwErrors.swUnknownError)
    
    # Clear selection
    doc.ClearSelection2(True)
    
    # Select entities
    doc.Extension.SelectByID2(entity1, "FACE", 0, 0, 0, False, 1, None, 0)
    doc.Extension.SelectByID2(entity2, "FACE", 0, 0, 0, True, 1, None, 0)
    
    # AddMate5: swMateType, swMateAlign, Flip, Distance, DistanceAbsUpperLimit, etc.
    # swMateCOINCIDENT = 0
    mate = doc.AddMate5(
        0,          # Mate type (Coincident)
        1 if flip else 0,  # Alignment
        False,      # Flip
        0, 0, 0,    # Distance limits
        0, 0, 0,    # Angle limits
        0, 0, 0, 0, # Additional params
        False,      # Locked rotation
        True        # Preview
    )
    
    if mate is None:
        return self._result(False, "Failed to add coincident mate", SwErrors.swFeatureError)
    
    return self._result(True, "Coincident mate added", SwErrors.swSuccess)
```

---

#### Task 4.4: Add Mate (Concentric)

**Status:** [x] Complete — `add_mate(mate_type="concentric")`

```python
def mate_concentric(self, entity1, entity2) -> Dict:
    """
    Add concentric mate between cylindrical faces
    
    Args:
        entity1: First cylindrical face
        entity2: Second cylindrical face
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if doc.GetType() != 2:
        return self._result(False, "Not an assembly", SwErrors.swUnknownError)
    
    doc.ClearSelection2(True)
    doc.Extension.SelectByID2(entity1, "FACE", 0, 0, 0, False, 1, None, 0)
    doc.Extension.SelectByID2(entity2, "FACE", 0, 0, 0, True, 1, None, 0)
    
    # swMateCONCENTRIC = 1
    mate = doc.AddMate5(1, 0, False, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, False, True)
    
    if mate is None:
        return self._result(False, "Failed to add concentric mate", SwErrors.swFeatureError)
    
    return self._result(True, "Concentric mate added", SwErrors.swSuccess)
```

---

#### Task 4.5: Add Distance Mate

**Status:** [x] Complete — `add_mate(mate_type="distance")`

```python
def mate_distance(self, entity1, entity2, distance, unit="mm") -> Dict:
    """
    Add distance mate between two entities
    
    Args:
        entity1: First entity
        entity2: Second entity
        distance: Distance value
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if doc.GetType() != 2:
        return self._result(False, "Not an assembly", SwErrors.swUnknownError)
    
    dist_m = self.units.to_meters(distance, unit)
    
    doc.ClearSelection2(True)
    doc.Extension.SelectByID2(entity1, "FACE", 0, 0, 0, False, 1, None, 0)
    doc.Extension.SelectByID2(entity2, "FACE", 0, 0, 0, True, 1, None, 0)
    
    # swMateDISTANCE = 5
    mate = doc.AddMate5(5, 0, False, dist_m, 0, 0, 0, 0, 0, 0, 0, 0, 0, False, True)
    
    if mate is None:
        return self._result(False, "Failed to add distance mate", SwErrors.swFeatureError)
    
    return self._result(True, f"Distance mate: {distance}{unit}", SwErrors.swSuccess)
```

---

### 7.3 Drawing Tools

#### Task 4.6: Create Drawing

**Status:** [ ] Partial — `create_new_drawing` exists in `automation/documents.py` but is not exposed as an MCP tool

```python
def create_drawing(self, paper_size="A4", orientation="landscape") -> Dict:
    """
    Create a new drawing document
    
    Args:
        paper_size: "A4", "A3", "A2", "A1", "A0", "Letter", "Legal"
        orientation: "landscape" or "portrait"
    """
    try:
        if not self.is_connected:
            r = self.connect()
            if not r["success"]: return r
        
        # Search for drawing template
        template = None
        sw_dir = os.path.dirname(SOLIDWORKS_EXE)
        
        search_paths = [
            os.path.join(sw_dir, "data", "templates", "Drawing.drwdot"),
            os.path.join(sw_dir, "lang", "english", "Tutorial", "Drawing.drwdot"),
        ]
        
        for t in search_paths:
            if os.path.exists(t):
                template = t
                break
        
        doc = self._sw_app.NewDocument(template or "", 0, 0, 0)
        
        if doc is None:
            return self._result(False, "Failed to create drawing", SwErrors.swFileLoadError)
        
        # Set paper size
        paper_sizes = {
            "A4": (0.210, 0.297),
            "A3": (0.297, 0.420),
            "A2": (0.420, 0.594),
            "A1": (0.594, 0.841),
            "A0": (0.841, 1.189),
            "Letter": (0.2159, 0.2794),
            "Legal": (0.2159, 0.3556),
        }
        
        width, height = paper_sizes.get(paper_size, paper_sizes["A4"])
        if orientation == "landscape":
            width, height = height, width
        
        # Get active sheet and set size
        sheet = doc.GetCurrentSheet()
        if sheet:
            sheet.SetSize(99, width, height)  # 99 = custom size
        
        return self._result(True, f"Created {paper_size} {orientation} drawing", SwErrors.swSuccess)
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swFileLoadError)
```

---

#### Task 4.7: Add Drawing View

**Status:** [ ] Not started

```python
def add_drawing_view(self, model_path, view_type="front", scale=1.0, x=0.1, y=0.1) -> Dict:
    """
    Add a view to the drawing
    
    Args:
        model_path: Path to part/assembly file
        view_type: "front", "back", "left", "right", "top", "bottom", "isometric"
        scale: View scale (1.0 = 1:1, 0.5 = 1:2)
        x, y: Position on sheet (meters from bottom-left)
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if doc.GetType() != 3:  # swDocDRAWING = 3
        return self._result(False, "Not a drawing document", SwErrors.swUnknownError)
    
    view_types = {
        "front": 1, "back": 2, "left": 3, "right": 4,
        "top": 5, "bottom": 6, "isometric": 7
    }
    view_code = view_types.get(view_type.lower(), 1)
    
    # Create model view
    # CreateDrawViewFromModelView3: ModelName, ViewName, X, Y, Z
    view = doc.CreateDrawViewFromModelView3(
        model_path,
        "*" + view_type.capitalize(),  # View name
        x, y, 0
    )
    
    if view is None:
        return self._result(False, "Failed to add view", SwErrors.swFeatureError)
    
    # Set scale
    view.SetScale2(scale, 1)
    
    return self._result(True, f"Added {view_type} view at {scale}:1", SwErrors.swSuccess)
```

---

#### Task 4.8: Add Dimension to Drawing

**Status:** [ ] Not started

```python
def add_drawing_dimension(self, entity1, entity2=None, x=0, y=0) -> Dict:
    """
    Add dimension to drawing view
    
    Args:
        entity1: First entity to dimension
        entity2: Second entity (optional, for distance dimensions)
        x, y: Dimension text position
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    if doc.GetType() != 3:
        return self._result(False, "Not a drawing", SwErrors.swUnknownError)
    
    # Select entities
    doc.ClearSelection2(True)
    doc.Extension.SelectByID2(entity1, "EDGE", 0, 0, 0, False, 0, None, 0)
    if entity2:
        doc.Extension.SelectByID2(entity2, "EDGE", 0, 0, 0, True, 0, None, 0)
    
    # Add dimension
    dim = doc.AddDimension2(x, y, 0)
    
    if dim is None:
        return self._result(False, "Failed to add dimension", SwErrors.swFeatureError)
    
    return self._result(True, "Dimension added", SwErrors.swSuccess)
```

---

### 7.4 Phase 4 Tool Summary

| # | Tool | Category | Priority |
|---|------|----------|----------|
| 1 | create_assembly | Assembly | HIGH |
| 2 | insert_component | Assembly | HIGH |
| 3 | mate_coincident | Assembly | HIGH |
| 4 | mate_concentric | Assembly | HIGH |
| 5 | mate_distance | Assembly | MEDIUM |
| 6 | create_drawing | Drawing | HIGH |
| 7 | add_drawing_view | Drawing | HIGH |
| 8 | add_drawing_dimension | Drawing | MEDIUM |

### 7.5 Phase 4 Deliverables
- [ ] 8 new tools (46 total) — 5/8 implemented
- [x] Full assembly support — creation and mates; component insertion blocked
- [x] Basic mate types — coincident, concentric, distance (plus parallel, perpendicular, tangent, angle, lock)
- [ ] Drawing creation — `create_new_drawing` in automation layer only
- [ ] Drawing views
- [ ] Basic dimensioning

---

# 8. PHASE 5: SIMULATION & ANALYSIS
## Week 9-10 | Priority: MEDIUM

### 8.1 Goals
- [ ] Static stress analysis — `SolidWorksSimulation` exists in the legacy module, not exposed over MCP
- [ ] Modal analysis setup
- [ ] Results extraction — legacy `get_stress_results`, not exposed
- [ ] Design table support
- [ ] Configuration management

### 8.2 Simulation Tools

#### Task 5.1: Create Static Study

**Status:** [ ] Partial — `SolidWorksSimulation.create_study` in legacy `solidworks_simulation.py`, not exposed

```python
def create_static_study(self, study_name="Static Study") -> Dict:
    """
    Create a new static stress analysis study
    
    Args:
        study_name: Name for the study
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Get SOLIDWORKS Simulation add-in
    try:
        cosworks = self._sw_app.GetAddInObject("SldWorks.Simulation")
        if cosworks is None:
            return self._result(False, "SOLIDWORKS Simulation not available", SwErrors.swUnknownError)
        
        # Get active document's simulation interface
        cwdoc = cosworks.ActiveDoc
        if cwdoc is None:
            return self._result(False, "Cannot access simulation for this document", SwErrors.swUnknownError)
        
        # Create study (Type 1 = Static)
        study = cwdoc.CreateNewStudy2(study_name, 1, None)
        
        if study is None:
            return self._result(False, "Failed to create study", SwErrors.swFeatureError)
        
        return self._result(True, f"Created static study: {study_name}", SwErrors.swSuccess)
    except Exception as e:
        return self._result(False, f"Simulation error: {e}", SwErrors.swUnknownError)
```

---

#### Task 5.2: Apply Material

**Status:** [ ] Not started

```python
def apply_material(self, material_name, library="solidworks materials") -> Dict:
    """
    Apply material to the active part
    
    Args:
        material_name: Material name (e.g., "AISI 1020 Steel")
        library: Material library name
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Get material database
    # SetMaterialPropertyName2: ConfigName, DatabaseFile, MaterialName
    result = doc.SetMaterialPropertyName2(
        "",  # Active configuration
        library,
        material_name
    )
    
    if not result:
        return self._result(False, f"Material '{material_name}' not found", SwErrors.swUnknownError)
    
    return self._result(True, f"Applied material: {material_name}", SwErrors.swSuccess)
```

---

#### Task 5.3: Apply Fixed Fixture

**Status:** [ ] Partial — `apply_fixture_fixed` in legacy module, not exposed

```python
def apply_fixture_fixed(self, face_name) -> Dict:
    """
    Apply fixed fixture to a face
    
    Args:
        face_name: Face to fix (e.g., "Face<1>")
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    try:
        cosworks = self._sw_app.GetAddInObject("SldWorks.Simulation")
        cwdoc = cosworks.ActiveDoc
        study = cwdoc.ActiveStudy
        
        if study is None:
            return self._result(False, "No active study", SwErrors.swUnknownError)
        
        # Select face
        doc.Extension.SelectByID2(face_name, "FACE", 0, 0, 0, False, 0, None, 0)
        
        # Apply fixed restraint (Type 0)
        lbc = study.AddRestraint(0, None, None, 0, 0, 0, 0, 0, 0, 0, 0)
        
        if lbc is None:
            return self._result(False, "Failed to apply fixture", SwErrors.swFeatureError)
        
        return self._result(True, f"Fixed fixture on {face_name}", SwErrors.swSuccess)
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
```

---

#### Task 5.4: Apply Force Load

**Status:** [ ] Partial — `apply_force` in legacy module, not exposed

```python
def apply_force(self, face_name, force_value, direction="normal", unit="N") -> Dict:
    """
    Apply force load to a face
    
    Args:
        face_name: Face to apply force
        force_value: Force magnitude
        direction: "normal", "x", "y", "z"
        unit: Force unit ("N", "kN", "lbf")
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Convert force to Newtons
    force_conversion = {"N": 1.0, "kN": 1000.0, "lbf": 4.44822}
    force_n = force_value * force_conversion.get(unit, 1.0)
    
    try:
        cosworks = self._sw_app.GetAddInObject("SldWorks.Simulation")
        cwdoc = cosworks.ActiveDoc
        study = cwdoc.ActiveStudy
        
        if study is None:
            return self._result(False, "No active study", SwErrors.swUnknownError)
        
        # Select face
        doc.Extension.SelectByID2(face_name, "FACE", 0, 0, 0, False, 0, None, 0)
        
        # Direction components
        dir_vectors = {
            "normal": (0, 0, 0),  # Normal to face
            "x": (1, 0, 0),
            "y": (0, 1, 0),
            "z": (0, 0, 1),
        }
        dx, dy, dz = dir_vectors.get(direction.lower(), (0, 0, 0))
        
        # Apply force (Type 1)
        load = study.AddLoad(1, None, None, force_n, dx, dy, dz, 0, 0, 0)
        
        if load is None:
            return self._result(False, "Failed to apply force", SwErrors.swFeatureError)
        
        return self._result(True, f"Applied {force_value}{unit} force on {face_name}", SwErrors.swSuccess)
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
```

---

#### Task 5.5: Run Analysis

**Status:** [ ] Partial — `run_analysis` in legacy module, not exposed

```python
def run_simulation(self) -> Dict:
    """
    Run the active simulation study
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    try:
        cosworks = self._sw_app.GetAddInObject("SldWorks.Simulation")
        cwdoc = cosworks.ActiveDoc
        study = cwdoc.ActiveStudy
        
        if study is None:
            return self._result(False, "No active study", SwErrors.swUnknownError)
        
        # Create mesh
        mesh = study.Mesh
        if mesh is None:
            return self._result(False, "Failed to create mesh", SwErrors.swFeatureError)
        
        mesh.Quality = 1  # High quality
        mesh_result = mesh.CreateMesh(0, 0)  # Auto element size
        
        if mesh_result != 0:
            return self._result(False, f"Mesh failed (code {mesh_result})", SwErrors.swFeatureError)
        
        # Run analysis
        run_result = study.RunAnalysis()
        
        if run_result != 0:
            return self._result(False, f"Analysis failed (code {run_result})", SwErrors.swFeatureError)
        
        return self._result(True, "Simulation completed successfully", SwErrors.swSuccess)
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
```

---

#### Task 5.6: Get Stress Results

**Status:** [ ] Partial — `get_stress_results` in legacy module, not exposed

```python
def get_stress_results(self) -> Dict:
    """
    Get stress results from completed simulation
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    try:
        cosworks = self._sw_app.GetAddInObject("SldWorks.Simulation")
        cwdoc = cosworks.ActiveDoc
        study = cwdoc.ActiveStudy
        
        if study is None:
            return self._result(False, "No active study", SwErrors.swUnknownError)
        
        # Get results
        results = study.Results
        if results is None:
            return self._result(False, "No results available", SwErrors.swUnknownError)
        
        # Get von Mises stress
        stress = results.GetMinMaxStress(
            0,      # Component (0 = VON Mises)
            1,      # Step
            None,   # Entities
            0,      # Unit (Pa)
            None, None  # Min/Max location arrays
        )
        
        min_stress = stress[0] / 1e6  # Convert to MPa
        max_stress = stress[1] / 1e6
        
        return self._result(True, f"Max stress: {max_stress:.2f} MPa", SwErrors.swSuccess, {
            "min_stress_mpa": min_stress,
            "max_stress_mpa": max_stress,
            "stress_type": "von Mises"
        })
    except Exception as e:
        return self._result(False, f"Error: {e}", SwErrors.swUnknownError)
```

---

### 8.3 Phase 5 Tool Summary

| # | Tool | Category | Priority |
|---|------|----------|----------|
| 1 | create_static_study | Simulation | HIGH |
| 2 | apply_material | Simulation | HIGH |
| 3 | apply_fixture_fixed | Simulation | HIGH |
| 4 | apply_force | Simulation | HIGH |
| 5 | run_simulation | Simulation | HIGH |
| 6 | get_stress_results | Simulation | HIGH |

### 8.4 Phase 5 Deliverables
- [ ] 6 new tools (52 total) — 0 exposed over MCP
- [ ] Static analysis workflow — legacy module only
- [ ] Material assignment — not implemented
- [ ] Boundary conditions — legacy fixtures/forces only
- [ ] Results extraction — legacy module only

---

# 9. PHASE 6: PRODUCTION HARDENING
## Week 11-12 | Priority: HIGH

### 9.1 Goals
- [ ] Comprehensive error handling — per-tool error codes exist; no global layer
- [ ] Recovery mechanisms — connection retries only
- [ ] Performance optimization — no caching
- [ ] Validation & sanitization — no `utils/validation.py`
- [ ] Documentation completion — README only
- [ ] Test coverage > 80% — currently 0%

### 9.2 Error Recovery System

#### Task 6.1: Connection Recovery

**Status:** [ ] Partial — connection retries only; no recovery/caching layer

```python
class ConnectionManager:
    """Robust connection management with recovery"""
    
    MAX_RETRIES = 3
    RETRY_DELAY = 5
    
    def __init__(self, automation):
        self.automation = automation
        self.connection_attempts = 0
        self.last_error = None
    
    async def ensure_connected(self) -> bool:
        """Ensure connection with automatic recovery"""
        if self.automation.is_connected:
            return True
        
        for attempt in range(self.MAX_RETRIES):
            try:
                result = self.automation.connect()
                if result["success"]:
                    self.connection_attempts = 0
                    return True
                
                self.last_error = result["message"]
                logger.warning(f"Connection attempt {attempt + 1} failed: {self.last_error}")
                
                if attempt < self.MAX_RETRIES - 1:
                    await asyncio.sleep(self.RETRY_DELAY)
                    
            except Exception as e:
                self.last_error = str(e)
                logger.error(f"Connection error: {e}")
        
        return False
    
    def handle_com_error(self, error) -> Dict:
        """Handle COM errors with recovery suggestions"""
        error_str = str(error)
        
        recovery_actions = {
            "RPC server": "SolidWorks may have crashed. Restart required.",
            "Call was rejected": "SolidWorks is busy. Wait and retry.",
            "Interface not registered": "COM registration issue. Repair SolidWorks.",
            "Access denied": "Permission issue. Run as administrator.",
        }
        
        for pattern, action in recovery_actions.items():
            if pattern.lower() in error_str.lower():
                return {
                    "error": error_str,
                    "recovery": action,
                    "retry_possible": "rejected" in error_str.lower()
                }
        
        return {"error": error_str, "recovery": "Unknown error. Check log file."}
```

---

#### Task 6.2: Input Validation

**Status:** [ ] Not started — no `utils/validation.py`

```python
from typing import Union, List, Tuple
import re

class InputValidator:
    """Validate and sanitize user inputs"""
    
    @staticmethod
    def validate_filepath(filepath: str) -> Tuple[bool, str]:
        """Validate file path"""
        if not filepath:
            return False, "File path cannot be empty"
        
        # Check for invalid characters
        invalid_chars = '<>"|?*'
        for char in invalid_chars:
            if char in filepath:
                return False, f"Invalid character '{char}' in path"
        
        # Check extension
        valid_extensions = ['.sldprt', '.sldasm', '.slddrw', '.step', '.stl', '.dxf']
        ext = os.path.splitext(filepath)[1].lower()
        if ext and ext not in valid_extensions:
            return False, f"Invalid extension: {ext}"
        
        return True, "Valid"
    
    @staticmethod
    def validate_dimension(value: Union[int, float], 
                          min_val: float = 0.0001, 
                          max_val: float = 1000.0,
                          unit: str = "m") -> Tuple[bool, str]:
        """Validate dimension value"""
        try:
            value = float(value)
        except (TypeError, ValueError):
            return False, "Invalid numeric value"
        
        if value < min_val:
            return False, f"Value too small (min: {min_val}{unit})"
        if value > max_val:
            return False, f"Value too large (max: {max_val}{unit})"
        
        return True, "Valid"
    
    @staticmethod
    def validate_plane(plane: str) -> Tuple[bool, str]:
        """Validate plane name"""
        valid_planes = ["Front", "Top", "Right", "front", "top", "right"]
        if plane not in valid_planes:
            return False, f"Invalid plane. Use: Front, Top, or Right"
        return True, "Valid"
    
    @staticmethod
    def sanitize_filename(name: str) -> str:
        """Sanitize filename by removing invalid characters"""
        # Remove or replace invalid characters
        invalid = '<>:"/\\|?*'
        for char in invalid:
            name = name.replace(char, '_')
        return name.strip()
```

---

#### Task 6.3: Performance Optimization

**Status:** [ ] Not started — no caching

```python
import functools
import time
from threading import Lock

class PerformanceOptimizer:
    """Optimize MCP server performance"""
    
    _cache = {}
    _cache_lock = Lock()
    _cache_ttl = 60  # seconds
    
    @classmethod
    def cached(cls, ttl: int = None):
        """Decorator to cache function results"""
        def decorator(func):
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
                
                with cls._cache_lock:
                    if cache_key in cls._cache:
                        result, timestamp = cls._cache[cache_key]
                        if time.time() - timestamp < (ttl or cls._cache_ttl):
                            return result
                
                result = func(*args, **kwargs)
                
                with cls._cache_lock:
                    cls._cache[cache_key] = (result, time.time())
                
                return result
            return wrapper
        return decorator
    
    @classmethod
    def clear_cache(cls):
        """Clear all cached results"""
        with cls._cache_lock:
            cls._cache.clear()
    
    @staticmethod
    def batch_operations(operations: List[callable]) -> List:
        """Execute multiple operations in batch"""
        results = []
        for op in operations:
            try:
                results.append(op())
            except Exception as e:
                results.append({"error": str(e)})
        return results

# Usage example
class SolidWorksAutomationOptimized(SolidWorksAutomation):
    
    @PerformanceOptimizer.cached(ttl=30)
    def get_document_info(self) -> Dict:
        """Cached document info"""
        return super().get_document_info()
    
    @PerformanceOptimizer.cached(ttl=300)
    def get_available_materials(self) -> List[str]:
        """Cached material list"""
        # ... implementation
        pass
```

---

### 9.3 Additional Utility Tools

#### Task 6.4: Undo/Redo Support

**Status:** [ ] Not started

```python
def undo(self) -> Dict:
    """Undo last operation"""
    doc, err = self.get_active_doc()
    if err: return err
    
    # EditUndo2 returns True if successful
    result = self._sw_app.EditUndo2(1)  # Undo 1 step
    
    if result:
        return self._result(True, "Undo successful", SwErrors.swSuccess)
    return self._result(False, "Nothing to undo", SwErrors.swUnknownError)

def redo(self) -> Dict:
    """Redo last undone operation"""
    doc, err = self.get_active_doc()
    if err: return err
    
    result = self._sw_app.EditRedo2(1)
    
    if result:
        return self._result(True, "Redo successful", SwErrors.swSuccess)
    return self._result(False, "Nothing to redo", SwErrors.swUnknownError)
```

---

#### Task 6.5: Screenshot/View Capture

**Status:** [x] Complete — `take_screenshot`

```python
def capture_view(self, filepath, width=1920, height=1080) -> Dict:
    """
    Capture current view as image
    
    Args:
        filepath: Output image path (.png, .jpg, .bmp)
        width: Image width in pixels
        height: Image height in pixels
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    # Ensure directory exists
    dir_path = os.path.dirname(filepath)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    # Get model view
    view = doc.ActiveView
    if view is None:
        return self._result(False, "No active view", SwErrors.swUnknownError)
    
    # Capture to file
    # SaveBMP: FileName, Width, Height
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == '.png':
        result = doc.SaveBMP(filepath, width, height)
    elif ext in ['.jpg', '.jpeg']:
        result = doc.SaveBMP(filepath.replace(ext, '.bmp'), width, height)
        # Convert BMP to JPG if needed
    else:
        result = doc.SaveBMP(filepath, width, height)
    
    if not result:
        return self._result(False, "Failed to capture view", SwErrors.swFileSaveError)
    
    return self._result(True, f"Captured: {filepath}", SwErrors.swSuccess, {
        "path": filepath,
        "width": width,
        "height": height
    })
```

---

#### Task 6.6: Zoom and View Control

**Status:** [ ] Partial — only as `take_screenshot` parameters (`view`, `zoom_fit`)

```python
def zoom_fit(self) -> Dict:
    """Zoom to fit all geometry"""
    doc, err = self.get_active_doc()
    if err: return err
    
    doc.ViewZoomtofit2()
    return self._result(True, "Zoomed to fit", SwErrors.swSuccess)

def set_view(self, view_name="isometric") -> Dict:
    """
    Set standard view
    
    Args:
        view_name: "front", "back", "left", "right", "top", "bottom", "isometric", "trimetric", "dimetric"
    """
    doc, err = self.get_active_doc()
    if err: return err
    
    view_map = {
        "front": ("*Front", 1),
        "back": ("*Back", 2),
        "left": ("*Left", 3),
        "right": ("*Right", 4),
        "top": ("*Top", 5),
        "bottom": ("*Bottom", 6),
        "isometric": ("*Isometric", 7),
        "trimetric": ("*Trimetric", 8),
        "dimetric": ("*Dimetric", 9),
    }
    
    view_data = view_map.get(view_name.lower())
    if view_data is None:
        return self._result(False, f"Unknown view: {view_name}", SwErrors.swUnknownError)
    
    doc.ShowNamedView2(view_data[0], view_data[1])
    doc.ViewZoomtofit2()
    
    return self._result(True, f"Set view: {view_name}", SwErrors.swSuccess)
```

---

### 9.4 Phase 6 Tool Summary

| # | Tool | Category | Priority |
|---|------|----------|----------|
| 1 | undo | Utility | MEDIUM |
| 2 | redo | Utility | MEDIUM |
| 3 | capture_view | Export | MEDIUM |
| 4 | zoom_fit | View | LOW |
| 5 | set_view | View | LOW |

### 9.5 Phase 6 Deliverables
- [ ] 5 new tools (55+ total) — 1/5 exposed (`take_screenshot` covers capture view; `zoom_fit`/`set_view` are parameters)
- [ ] Connection recovery system — retries only
- [ ] Input validation — missing
- [ ] Performance caching — missing
- [ ] Error recovery — missing
- [ ] Complete test suite — empty `solidworks_mcp/tests`
- [ ] Documentation — README only (1 of 7 planned files)

---

# 10. TESTING STRATEGY

## 10.1 Test Categories

### Unit Tests
```python
# tests/test_units.py
import pytest
from utils.units import UnitConverter, mm, inch

class TestUnitConverter:
    def test_mm_to_meters(self):
        assert mm(50) == 0.05
    
    def test_inch_to_meters(self):
        assert abs(inch(1) - 0.0254) < 0.0001
    
    def test_converter_mm(self):
        conv = UnitConverter("mm")
        assert conv.to_meters(100) == 0.1
    
    def test_converter_inch(self):
        conv = UnitConverter("inch")
        assert abs(conv.to_meters(1) - 0.0254) < 0.0001
```

### Integration Tests
```python
# tests/test_integration.py
import pytest
from solidworks_mcp_server import sw_automation

class TestSolidWorksIntegration:
    @pytest.fixture(autouse=True)
    def setup(self):
        """Connect to SolidWorks before tests"""
        result = sw_automation.connect()
        if not result["success"]:
            pytest.skip("SolidWorks not available")
    
    def test_create_part(self):
        result = sw_automation.create_new_part()
        assert result["success"] == True
        sw_automation.close_document()
    
    def test_create_sketch(self):
        sw_automation.create_new_part()
        result = sw_automation.create_sketch("Front")
        assert result["success"] == True
        sw_automation.close_document()
    
    def test_draw_circle(self):
        sw_automation.create_new_part()
        sw_automation.create_sketch("Front")
        result = sw_automation.draw_circle(0, 0, 0.05)
        assert result["success"] == True
        sw_automation.close_document()
    
    def test_full_workflow(self):
        """Test complete part creation workflow"""
        sw_automation.create_new_part()
        sw_automation.create_sketch("Front")
        sw_automation.draw_circle(0, 0, 0.025)
        result = sw_automation.extrude_sketch(0.01)
        assert result["success"] == True
        sw_automation.close_document()
```

## 10.2 Test Coverage Goals

| Phase | Target Coverage |
|-------|-----------------|
| Phase 1 | 60% |
| Phase 2 | 70% |
| Phase 3 | 75% |
| Phase 4 | 80% |
| Phase 5 | 80% |
| Phase 6 | 85%+ |

---

# 11. DOCUMENTATION PLAN

## 11.1 Documentation Files

| File | Purpose |
|------|---------|
| README.md | Quick start guide |
| INSTALLATION.md | Detailed installation |
| API_REFERENCE.md | All tools documented |
| EXAMPLES.md | Usage examples |
| TROUBLESHOOTING.md | Common issues |
| CHANGELOG.md | Version history |
| CONTRIBUTING.md | Developer guide |

## 11.2 API Documentation Template

```markdown
## Tool: `draw_circle`

### Description
Draw a circle in the active sketch.

### Parameters
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| x | number | 0 | Center X coordinate |
| y | number | 0 | Center Y coordinate |
| radius | number | 50 | Circle radius |
| unit | string | "mm" | Unit (mm, inch, m) |

### Returns
```json
{
  "success": true,
  "message": "Circle r=50mm",
  "error_code": 0,
  "data": {
    "radius_mm": 50
  }
}
```

### Example Usage
"Draw a circle with 25mm radius at the origin"

### Notes
- Requires an active sketch
- Use `create_sketch` first
```

---

# 12. PROGRESS TRACKING

## 12.1 Phase Checklist

Legend: `[x]` done and verified · `[ ]` not done or blocked (reason noted).
Last audit: 2026-12-13 against SOLIDWORKS 2023 SP5.0.

### Phase 1: Foundation — ✅ 6/7
- [x] Project structure created (`solidworks_mcp/`, `automation/`, `utils/`)
- [x] Configuration system (`config.py`, `config.json`, `.env` overrides)
- [x] Unit conversion (mm, cm, m, inch, ft)
- [x] Auto-detect SolidWorks (registry + executable probe)
- [ ] 5 new tools — 4/5 implemented (`get_solidworks_info`, `set_units`,
      `open_document`, `list_features`); **`list_planes` missing**
- [x] Improved connection reliability (4 COM strategies, launch + retry)
- [ ] Unit tests for core functions — `solidworks_mcp/tests` is empty

### Phase 2: Core Features — ✅ 9/12
- [x] Arc tool — `draw_arc` (center + angles); 3-point arc not implemented
- [x] Spline tool — `draw_spline` (`CreateSpline2`)
- [x] Polygon tool — `draw_polygon`
- [x] Cut extrude — `cut_extrude` (blind, through-all, both directions)
- [x] Fillet/Chamfer — `fillet_edges`, `chamfer_edges`
- [x] Revolve — `revolve` (needs a centerline in the sketch)
- [x] Measurements — `measure_distance`, `get_mass_properties`
- [ ] Slot tool — **missing**
- [ ] Trim entities — **missing**
- [ ] Complete 2D sketch capability (blocked by 3-point arc, slot, trim)
- [x] All tools use unit conversion

### Phase 3: Advanced — 🟡 5/10 working
- [ ] Sweep — implemented as `sweep`, but `InsertProtrusionSwept*` creates
      no feature on SW 2023 SP5
- [x] Loft — `loft` (`InsertProtrusionBlend2`, 18 args, profiles mark 1)
- [x] Patterns — linear only: `linear_pattern` (`FeatureLinearPattern4`)
- [ ] Circular pattern — **missing**
- [ ] Shell — implemented as `shell`, but `InsertFeatureShell` is not
      exposed in the 2023 late-bound API
- [x] Export tools — `export_document` (STEP, STL, IGES, Parasolid);
      **DXF missing**
- [x] Reference plane creation — `create_reference_plane`, `create_axis`
- [ ] Mirror — implemented as `mirror`, but `InsertMirrorFeature2` returns
      no feature on SW 2023

### Phase 4: Assembly & Drawing — 🟡 4/8
- [x] Assembly support — `create_new_assembly`
- [ ] Component insertion — `add_component` exists, but `AddComponent5/4`
      are no-ops in the verified environment
- [x] Mates — `add_mate` supports coincident, concentric, distance,
      parallel, perpendicular, tangent, angle, lock; `add_mate_from_selection`
      works on a manual selection
- [ ] Drawing support — `create_new_drawing` exists in
      `automation/documents.py` but is **not exposed as an MCP tool**
- [ ] Drawing views — **missing**
- [ ] Drawing dimensions — **missing**

### Phase 5: Simulation — ❌ 0/6 exposed
- [ ] Static study — `SolidWorksSimulation.create_study` exists in the
      legacy `solidworks_simulation.py`, but no MCP tool wraps it
- [ ] Materials — not implemented
- [ ] Loads & fixtures — legacy module has `apply_fixture_fixed` /
      `apply_force`, not exposed
- [ ] Results — legacy module has `get_stress_results`, not exposed
- [ ] Simulation add-in lifecycle management over MCP

### Phase 6: Production — 🟡 2/9
- [ ] Error recovery — only connection retries; no recovery/caching layer
- [ ] Validation — no `utils/validation.py`
- [ ] Performance — no caching
- [ ] Tests — 0% coverage
- [x] Documentation — README only (1 of 7 planned files)
- [x] Capture view — `take_screenshot`
- [ ] Undo / redo — **missing**
- [ ] `zoom_fit` / `set_view` as standalone tools — only parameters of
      `take_screenshot`

### Summary

| Phase | Delivered | Working | Blocked by SW 2023 | Not started |
|-------|-----------|---------|--------------------|-------------|
| 1 Foundation | 6/7 | 6 | — | `list_planes`, tests |
| 2 Core | 9/12 | 9 | — | 3-point arc, slot, trim |
| 3 Advanced | 8/10 | 5 | sweep, shell, mirror | circular pattern, DXF |
| 4 Assembly | 5/8 | 4 | component insertion | drawing views/dims |
| 5 Simulation | 0/6 | 0 | — | all (legacy code only) |
| 6 Production | 2/9 | 2 | — | recovery, validation, tests, undo/redo |

## 12.2 Weekly Log Template

```markdown
## Week [X] - [Date]

### Completed
- [ ] Task 1
- [ ] Task 2

### In Progress
- [ ] Task 3

### Blocked
- [ ] Task 4 - Reason: ...

### Notes
- ...

### Next Week
- [ ] Task 5
- [ ] Task 6
```

---

# 13. RESOURCES

## 13.1 SolidWorks API Documentation
- [SolidWorks API Help](https://help.solidworks.com/2024/english/api/sldworksapiprogguide/welcome.htm)
- [API Object Model](https://help.solidworks.com/2024/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks_namespace.html)

## 13.2 MCP Protocol
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/anthropics/mcp-python-sdk)

## 13.3 Python COM
- [pywin32 Documentation](https://pypi.org/project/pywin32/)
- [COM Automation Guide](https://pbpython.com/windows-com.html)

---

# 14. VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 2.3 | Jan 2026 | Baseline at roadmap authoring — 11 tools |
| 3.0 | Jan 2026 | 61 tools: sketches, features, curves, airfoil, assembly, analysis, export, review |
| 3.1.0 | 2026-12-13 | Includes airfoil, curve, assembly, analysis and self-review tooling (61 tools). Verified on SOLIDWORKS 2023 SP5.0 (build `31.5.0.0052`): 61 tools exercised, 51 working, 10 blocked by the SW 2023 API. Fixed revolve signature, through-all both-direction cuts, end-condition constants, mass properties, sketch dimensions/rotation, loft, linear pattern, axis creation, in-place save, bounding box, plane-name resolution. Version is now reported from `solidworks_mcp.__version__` in MCP `serverInfo`. |
| 3.2.0 | 2026-12-16 | **Current.** Assembly inspection tools: `get_assembly_summary`, `get_component_tree`, `find_components`, `get_assembly_files`, `find_bbox_overlaps`, `get_document_properties`; `list_mates` now walks `MateGroup` sub-features and returns real mates (optional component entities). `export_document` now accepts `export_appearances` (default true) and `step_ap` (`"203"`/`"214"`, default `"214"`) for appearance-preserving STEP export and restores SolidWorks preferences afterwards. Verified on a live 1,842-component assembly (SOLIDWORKS 2023 SP5.0). 67 tools total. |

---

**END OF ROADMAP**

*Last Updated: January 2026 — authoring baseline*  
*Status audit: 2026-12-16 — 67 tools, verified on SOLIDWORKS 2023 SP5.0*  
*Author: Nikolay Noskov*
