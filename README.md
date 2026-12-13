# SolidWorks MCP Server 🔧

> Automate SolidWorks using natural language through Claude AI and the Model Context Protocol (MCP)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![SolidWorks 2023-2025](https://img.shields.io/badge/SolidWorks-2023--2025-red.svg)](https://www.solidworks.com/)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)

## 📑 Table of Contents

- [What is This?](#-what-is-this)
- [Features](#-features)
- [Available Tools (61 total)](#-available-tools-61-total)
- [Requirements](#-requirements)
- [Quick Start](#-quick-start)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Install Dependencies](#2-install-dependencies)
  - [3. Configure Your MCP Client](#3-configure-your-mcp-client)
  - [4. Launch](#4-launch)
- [Project Structure](#-project-structure)
- [Configuration](#-configuration)
  - [Environment Variables (`.env`)](#environment-variables-env)
- [Using the Server from Another Project](#-using-the-server-from-another-project)
  - [Option A — Per-project `.mcp.json`](#option-a--per-project-mcpjson)
  - [Option B — User-level configuration](#option-b--user-level-configuration)
  - [Overriding settings per project](#overriding-settings-per-project)
  - [Things to keep in mind](#things-to-keep-in-mind)
- [SolidWorks 2025 Compatibility](#-solidworks-2025-compatibility)
  - [Known SW COM Limitations](#known-sw-com-limitations)
- [Contributing](#-contributing)
- [License](#-license)
- [Authors](#-authors)

---

## 🎯 What is This?

**SolidWorks MCP Server** is a [Model Context Protocol](https://modelcontextprotocol.io/) server that lets Claude AI control SolidWorks through natural language. Instead of manually clicking through menus, you simply tell Claude what to design — and it builds it for you.

**Example prompts:**
- *"Create a new part, draw an airfoil sketch, and loft it into a wing"*
- *"Import this XYZ curve file and convert it to a sketch"*
- *"Assemble these two parts with coincident and concentric mates"*
- *"Export the active document as STEP and take a screenshot"*
- *"Run a self-review: check bounding box and export preview images"*

---

## ✨ Features

- ✅ **61 Tools** — sketches, features, curves, assemblies, analysis, export, review
- ✅ **SolidWorks 2023–2025 Compatible** with version-aware API fallbacks
- ✅ **Auto-detects SolidWorks** installation via Windows registry
- ✅ **Airfoil import** — download UIUC airfoils, import DAT/XYZ curves
- ✅ **Multi-unit support** — mm, cm, inch, meter, foot
- ✅ **Assembly automation** — add components, mates, interference check
- ✅ **Self-review system** — automated screenshot + pass/fail evaluation
- ✅ **Modular architecture** — 17 automation modules, clean separation of concerns
- ✅ **Robust error handling** — cascading fallback chains for COM API
- ✅ **JSON configuration** — easy to customize without touching code

---

## 🛠 Available Tools (61 total)

| Category | Tools |
|----------|-------|
| **Connection** (2) | `connect_solidworks`, `get_solidworks_info` |
| **Documents** (6) | `create_new_part`, `create_new_assembly`, `open_document`, `save_document`, `close_document`, `get_document_info`, `list_open_documents` |
| **Sketches** (8) | `create_sketch`, `create_sketch_on_face`, `close_sketch`, `get_sketch_status`, `draw_line`, `draw_circle`, `draw_rectangle`, `draw_arc`, `draw_polygon`, `draw_spline` |
| **Sketch Tools** (3) | `add_dimension`, `add_relation`, `rotate_sketch` |
| **Features** (6) | `extrude_sketch`, `cut_extrude`, `revolve`, `sweep`, `loft`, `shell` |
| **Feature Modifiers** (4) | `fillet_edges`, `chamfer_edges`, `draft`, `mirror`, `linear_pattern` |
| **Reference Geometry** (2) | `create_reference_plane`, `create_axis` |
| **Curves** (4) | `import_curve_xyz`, `translate_curve`, `copy_curve`, `curve_to_surface` |
| **Airfoil** (4) | `download_airfoil`, `download_airfoil_via_browser`, `import_airfoil_dat`, `save_airfoil_xyz` |
| **Assembly** (4) | `add_component`, `add_mate`, `add_mate_from_selection`, `list_mates` |
| **Selection** (2) | `select_by_name`, `get_selection` |
| **Analysis** (4) | `get_mass_properties`, `get_bounding_box`, `measure_distance`, `interference_check` |
| **Export & Review** (3) | `export_document`, `take_screenshot`, `run_review` |
| **Appearance** (1) | `set_appearance_enhanced` |
| **Utilities** (3) | `set_units`, `execute_python`, `list_features`, `get_feature_tree` |

---

## 📋 Requirements

- **OS:** Windows 10 or Windows 11
- **SolidWorks:** 2023, 2024, or 2025 (must be installed and licensed)
- **Python:** 3.10 or higher
- **Claude:** Claude Desktop app or Claude Code

---

## ⚡ Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/XD4REAL/solidworks-mcp.git
cd solidworks-mcp
```

### 2. Install Dependencies

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> Requires Python 3.10+. `mcp` is pinned below 2.0 because `solidworks_mcp/server.py` uses the MCP 1.x low-level `Server` API.

### 3. Configure Your MCP Client

Copy `.mcp.json.example` to `.mcp.json` in the project root and replace the placeholder paths:

```json
{
  "mcpServers": {
    "solidworks": {
      "type": "stdio",
      "command": "D:\\path\\to\\solidworks-mcp\\.venv\\Scripts\\python.exe",
      "args": ["D:\\path\\to\\solidworks-mcp\\solidworks_mcp_server.py"],
      "tools": ["*"],
      "env": {
        "PYTHONUNBUFFERED": "1",
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

`.mcp.json` is git-ignored because it contains machine-specific paths. VS Code picks up the workspace `.mcp.json` automatically — run **MCP: List Servers** → `solidworks` → **Start**.

> Working in a different project? See [Using the Server from Another Project](#-using-the-server-from-another-project) for multi-server setups and user-level configuration.

**Claude**

**Claude Code** (`C:\Users\YOUR_NAME\.claude\.mcp.json`):

```json
{
  "mcpServers": {
    "solidworks": {
      "command": "python",
      "args": ["D:\\path\\to\\solidworks-mcp\\solidworks_mcp_server.py"]
    }
  }
}
```

**Claude Desktop** (`C:\Users\YOUR_NAME\AppData\Roaming\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "solidworks": {
      "command": "python",
      "args": ["C:\\path\\to\\solidworks-mcp\\solidworks_mcp_server.py"]
    }
  }
}
```

### 4. Launch

1. Open **SolidWorks** first
2. Start the MCP server in **VS Code**, or restart **Claude Desktop** / **Claude Code**
3. Start designing! 🎉

---

## 📁 Project Structure

```
solidworks-mcp/
├── solidworks_mcp_server.py          # Entry point
├── solidworks_com.py                 # Raw COM helpers (legacy)
├── solidworks_simulation.py          # Simulation module
├── solidworks_mcp/                   # Main package
│   ├── __init__.py                  # Package exports (v3.0.0)
│   ├── server.py                    # MCP server & tool definitions (61 tools)
│   ├── config.py                    # Configuration management
│   ├── config.json                  # Default settings
│   ├── constants.py                 # SolidWorks constants & enums
│   ├── automation/                  # Core automation (17 modules)
│   │   ├── base.py                 # Connection management
│   │   ├── documents.py            # Document operations
│   │   ├── sketches.py             # Sketch primitives
│   │   ├── sketches_advanced.py    # Advanced sketch (airfoil import, splines)
│   │   ├── features.py             # Basic features (extrude, cut, fillet, etc.)
│   │   ├── features_advanced.py    # Advanced features (loft, sweep, mirror, etc.)
│   │   ├── curves.py               # XYZ curve import & manipulation
│   │   ├── airfoil.py              # Airfoil download & DAT import
│   │   ├── assembly.py             # Assembly operations & mates
│   │   ├── reference.py            # Reference geometry (planes, axes)
│   │   ├── selection.py            # Entity selection utilities
│   │   ├── analysis.py             # Mass properties & measurements
│   │   ├── export.py               # File export (STEP, STL, IGES)
│   │   ├── screenshot.py           # View capture
│   │   └── review.py               # Self-review & evaluation
│   └── utils/                       # Utility modules
│       ├── units.py                # Unit conversion system
│       ├── sw_finder.py            # Auto-detect SolidWorks
│       └── com.py                  # COM property/method access helpers
├── scripts/                         # VBA helper scripts
│   └── *.vbs                       # VBScript examples
├── requirements.txt
├── .gitignore
├── .env.example
├── .mcp.json.example                # MCP client config template
└── DEVELOPMENT_ROADMAP.md
```

---

## ⚙ Configuration

Edit `solidworks_mcp/config.json`:

```json
{
  "exe_path": "auto",
  "default_unit": "mm",
  "startup_timeout": 120,
  "log_level": "INFO",
  "default_extrude_depth": 10.0,
  "default_fillet_radius": 2.0
}
```

| Setting | Default | Description |
|---------|---------|-------------|
| `exe_path` | `"auto"` | Path to SLDWORKS.exe or auto-detect |
| `default_unit` | `"mm"` | Default unit for all dimensions |
| `startup_timeout` | `120` | Seconds to wait for SW startup |
| `log_level` | `"INFO"` | Logging verbosity |

### Environment Variables (`.env`)

Copy `.env.example` to `.env` in the project root and configure. These values override `solidworks_mcp/config.json`; real process environment variables take precedence over `.env`.

| Variable | Description |
|----------|-------------|
| `SOLIDWORKS_EXE_PATH` | Full path to `SLDWORKS.exe` (overrides auto-detection) |
| `DEFAULT_UNIT` | Default unit (mm, cm, m, inch, ft) |
| `LOG_LEVEL` | Logging level (DEBUG, INFO, WARNING, ERROR) |

---

## 🔗 Using the Server from Another Project

The server is self-contained: it adds its own directory to `sys.path` and resolves `config.json`, `.env`, and the log file relative to the package. The working directory of the MCP client does not matter, so a project can reference this repository by absolute path.

### Option A — Per-project `.mcp.json`

Create `.mcp.json` in the root of the project you are working on. List every MCP server you need as a separate entry:

```json
{
  "mcpServers": {
    "solidworks": {
      "type": "stdio",
      "command": "D:\\path\\to\\solidworks-mcp\\.venv\\Scripts\\python.exe",
      "args": ["D:\\path\\to\\solidworks-mcp\\solidworks_mcp_server.py"],
      "env": {
        "PYTHONUNBUFFERED": "1",
        "PYTHONIOENCODING": "utf-8"
      }
    },
    "some-other-server": {
      "type": "stdio",
      "command": "D:\\path\\to\\other-server\\.venv\\Scripts\\python.exe",
      "args": ["D:\\path\\to\\other-server\\main.py"]
    }
  }
}
```

VS Code picks up the workspace `.mcp.json` automatically — run **MCP: List Servers** → `solidworks` → **Start**.

Keep `.mcp.json` out of version control in projects that contain machine-specific paths:

```gitignore
.mcp.json
```

### Option B — User-level configuration

To make the server available in every workspace without copying files, run **MCP: Open User Configuration** and add the same `mcpServers` block there. Project-level `.mcp.json` entries take precedence over user-level ones with the same name.

### Overriding settings per project

`env` in the client configuration has higher priority than the server's own `.env`, so a project can point the server at a different SolidWorks build or unit system without touching this repository:

```json
{
  "env": {
    "SOLIDWORKS_EXE_PATH": "D:\\SW2024\\SLDWORKS.exe",
    "DEFAULT_UNIT": "inch",
    "LOG_LEVEL": "DEBUG"
  }
}
```

### Things to keep in mind

- **One instance at a time.** Endpoints connect to the same running SolidWorks COM session, so avoid starting the `solidworks` server from two configs at once (for example user-level *and* project-level) — concurrent calls will fight over the same documents.
- **Restart after updating.** The server process holds the code in memory; after `git pull` in this repository, restart it via **MCP: List Servers** in every workspace that uses it.
- **Single SolidWorks instance.** A server always attaches to the active SolidWorks application, so running a separate instance per project is not supported.
- **Claude Code:** `claude mcp add --scope user solidworks -- "D:\path\to\solidworks-mcp\.venv\Scripts\python.exe" "D:\path\to\solidworks-mcp\solidworks_mcp_server.py"` registers the server for all projects; `--scope project` writes it to the project's `.mcp.json` instead.

---

## 🔧 SolidWorks 2025 Compatibility

This server includes special handling for SolidWorks 2025 API changes:

- **Extrusion fallback chain:** `FeatureExtrusion3` → `FeatureExtrusion2` → `FeatureBossSimple`
- **Late-binding COM support** for SW 2024 (some advanced features require manual execution)
- **Safe property access** for `feat.Name`, `feat.GetTypeName2()`, `IsSuppressed2()`
- **Registry-based** SolidWorks auto-detection

### Known SW COM Limitations

| API | Status | Alternative |
|-----|--------|-------------|
| `InsertProtrusionBlend2` | Returns None | Manual loft |
| `InsertMirrorFeature` | Returns None | Manual mirror |
| `CreateSpline` | Not available | XYZ curve import + Convert Entities |
| `InsertDome` | Not available | Manual dome |
| `SketchUseEdge2` | ✅ Available | — |
| `CreateLine2` | ✅ Available | — |

---

## 🤝 Contributing

Contributions welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Authors

- **Original author:** Samsaam Ali Baig ([@alisamsam](https://github.com/alisamsam))
- **Enhanced by:** XD4REAL — added 39 tools (airfoil, curves, assembly, analysis, review, advanced features)

---

⭐ **If this project helps you, please give it a star!**
