**English** | [Deutsch](README.de.md)

# Punktwolken-Prüfer (Point Cloud Inspector)

An offline, browser-based quality inspection tool for terrestrial laser scanning point clouds (**E57**, **Leica LGSX**) ranging from **10 to 80 GB** in Microsoft Edge (Chromium) — packaged as a **single self-contained HTML file** with zero external libraries, no build step, and no installation.

**Status:** Version **0.9 beta** (December 2026) · **License:** [GNU GPL v3.0](LICENSE) (`GPL-3.0-or-later`)  
> **UI Language Notice:** The application UI, PDF reports, and in-app manual (<kbd>F1</kbd> / *„Anleitung“*) are currently in **German**.

---

## Table of Contents

- [Quick Start for Users](#quick-start-for-users)
- [Key Features](#key-features)
- [1. Core Architecture Principles](#1-core-architecture-principles)
- [2. Repository Contents](#2-repository-contents)
- [3. Running & Testing](#3-running--testing)
- [4. Structure of `pointcloud-tool.html`](#4-structure-of-pointcloud-toolhtml)
- [5. Implemented Inspection Methods](#5-implemented-inspection-methods)
- [6. Known Limitations & Roadmap](#6-known-limitations--roadmap)
- [7. Development Notes](#7-development-notes)
- [License & Trademarks](#license--trademarks)

---

## Quick Start for Users

1. Download [`pointcloud-tool.html`](pointcloud-tool.html) and open it directly in **Microsoft Edge** (or a Chromium-based browser) via double-click.
2. Under **Laden → Gespeicherte Projekte** (*Load → Saved Projects*), choose a cache location:
   - **„Ordner wählen …“** (*Choose folder…*) on a fast SSD for real-world projects (10–80 GB; working cache requires roughly 30–72 GB).
   - **„Browser-intern“** (OPFS) for small test datasets only.
3. Under **Laden → E57 laden** or **LGSX laden**, select your scan files or drag & drop them onto the window. Once imported into the LOD octree cache, reopening the project is instant.

> All processing happens locally on your machine. Input files (`.e57`, `.lgsx`) are opened read-only and are never modified.

---

## Key Features

- **Data Loading:** Custom E57 reader (Bitpack, CRC-32C, RFC 8878 zstd decompression, single or multi-file scans) and direct Leica LGSX import (points, SQLite project database, station poses, cloud-to-cloud links, control points, cube panoramas, embedded Cyclone PDF report).
- **3D Visualization & Measurement:** WebGL2 priority LOD renderer (RGB, Intensity, Elevation, Scan/Station, Point Spacing Heatmap, Model Deviation), height clipping, per-station radius cropping, and 3D/2D measurements (Point, Distance, Polyline, Area).
- **Quality Checks:**
  - **Point Density:** Estimated point spacing per point, distribution histogram, and polygonal/rectangular region analysis.
  - **Registration Check:** Voxel-wise PCA plane comparison across scans (2σ, translation/rotation per scan pair) and slab thickness / double-wall detection.
  - **Model Comparison (OBJ / IFC):** Exact point-to-triangle distance, per-element deviation statistics, and surface coverage.
  - **Control Points (CSV/TXT):** Automated surface elevation checks plus manual point picking for targets.
  - **Inspection Notes (*Prüfvermerke*):** Georeferenced issues/notes with captured viewport snapshots.
- **Point Cloud Editing:** Screen-space or top-down orthographic fence selection (rectangle/polygon), delete, subsampling/thinning, translation, and color/brightness harmonization with a persistent undo stack.
- **Exports & Reporting:** Thinned E57 export, Surface Nets meshing (OBJ / IFC4), inspection exports (CSV / E57 / OBJ / IFC4), and a multi-chapter **PDF inspection report** built with a custom dependency-free PDF writer.

---

## 1. Core Architecture Principles

| Rule | Rationale |
|---|---|
| **Single file** `pointcloud-tool.html` (HTML + CSS + JS + Blob Worker) | Easy distribution by copying one file; no build toolchain or install. |
| **100% offline, zero external libraries, zero network calls** | Data stays on the workstation; works in air-gapped environments. Custom implementations for E57 reader/writer, zstd, SQLite reader, IFC STEP parser, and PDF writer. |
| **Target browser: Edge (Chromium)** | Uses File System Access API, OPFS, WebGL2, Web Workers, and `CompressionStream`. |
| **German UI & code comments** | Built for German-speaking surveying / BIM workflows. |
| **Vendor- and client-neutral tool** | No hardcoded client specifications or mandatory thresholds; users configure all tolerances themselves. |
| **Input files are never modified** | Reads E57/LGSX strictly read-only; writes only to its own cache and user-triggered exports. |

---

## 2. Repository Contents

```text
pointcloud-tool.html        the application (~8,200 lines)
README.md                      this file (English)
README.de.md                   German documentation
LICENSE                        GNU General Public License v3.0
.gitignore                     excludes large binary/project datasets
tools/make_test_e57.py         synthetic E57 generator (room, 3 stations, scan 3 with 2 cm pose error)
tools/make_demo_stationen.py   8 stations with intentional defects (ghost points, offset, tilt)
tools/e57_sample.py            extracts a subset from a large single-scan E57 file
testdata/ifc_test.ifc          small sample IFC file for model comparison testing
```

Large binary and project datasets (`*.e57`, `*.lgsx`, `*.obj`, large `*.ifc`) are excluded via `.gitignore`. You can generate synthetic test E57 files locally using pure Python (`tools/make_test_e57.py`) or `pye57` + `numpy` (`tools/make_demo_stationen.py`):

```powershell
python tools\make_test_e57.py testdata\test_raum.e57
```

---

## 3. Running & Testing

**For end users:** Open `pointcloud-tool.html` directly in Microsoft Edge (double-click).

**For development:** Serve the directory via a local HTTP server so test datasets can be auto-loaded via URL parameters:

```powershell
python -m http.server 8765 --bind 127.0.0.1
```

Then open `http://localhost:8765/pointcloud-tool.html`.

URL parameters (for testing only):

| Parameter | Effect |
|---|---|
| `?url=testdata/test_raum.e57` | directly imports the specified file(s) (comma-separated for multiple) |
| `?cap=1000000` | smaller cache chunk files (default: 50M points per `.bin`) |
| `?maxchunk=20000` | smaller read blocks to test E57 page/packet boundaries |

**Cache storage options:**
- **„Browser-intern“ (OPFS):** convenient for small test datasets, limited to a few GB.
- **„Ordner wählen …“ (Folder):** local SSD directory; required for multi-GB datasets (full import needs ~30–72 GB).

**Recommended test workflow:**
1. Load a test file via `?url=`.
2. Trigger inspection/edit features via UI or DevTools console.
3. Verify results against the known synthetic defects in `tools/make_test_e57.py` / `tools/make_demo_stationen.py`.
4. Clean up test caches afterwards (*Gespeicherte Projekte → Verwalten → Cache entfernen*).

**Optional external cross-checks (dev):**
- Validate exported E57 files with `pye57`/`libE57`.
- Validate exported IFC meshes with `ifcopenshell`.
- Validate generated PDF reports with `pypdf` and Edge's PDF viewer.

---

## 4. Structure of `pointcloud-tool.html`

Major and minor sections are delimited by `// ====` and `// ----` comments for fast navigation.

| Section | Contents |
|---|---|
| `<style>` | Complete dark-theme CSS, sidebar group colors (`.grp.g-load/g-view/g-check/g-edit/g-out`), SVG overlays (`#areaSvg`, `#measSvg`, `#lgsxSvg`, `#qaSvg`) |
| `<aside>` | Sidebar controls grouped into **Laden** (Load), **Ansehen** (View), **Prüfen** (Inspect), **Bearbeiten** (Edit), **Ausgeben** (Export) |
| `<main id="view">` | WebGL2 canvas `#cv`, station labels, SVG overlays (incl. `#editSvg`), `#topBar`, `#quickBar`, `#edMenu`, in-app manual `#help`, panorama viewer, progress modal |
| `<script id="workerSrc" type="text/plain">` | **Blob Worker code**: E57 decoder (Bitpack, CRC pages), zstd decoder (RFC 8878), LGSX tile decoder, Import Pass 1 (partitioner) & Pass 2 (octree + point spacing), proxy nodes, registration check, Surface Nets meshing, thinning + E57 writer |
| Main Script | Cache storage (OPFS/Folder), E57 header/XML parser, import controller, 4×4 matrix math, WebGL2 LOD renderer, registration, polygon area selection, measurements, meshing, regional density, LGSX (SQLite & panoramas), OBJ/IFC model comparison, station menu, PDF report generator, float-texture picking, camera controls, UI wiring |

### 4.1 Import Data Flow & Cache Format

1. **Read E57:** Parse E57 header & XML (`readE57Info`) for scans, poses, fields, and device metadata (`meta.e57head`).
2. **Pass 1 (Worker):** Decode points, transform to global coordinates, quantize, and distribute to subtrees.
3. **Pass 2 (Worker):** Build octree leaves ≤ `LEAF_MAX` (32,768 points). Optionally compute point spacing (`IMPORT_SPACING`).
4. **Pass 3:** Generate upper-level proxy nodes (`nodes.x = 1`).
5. Write `meta.json` and open the project immediately from cache.

**On-demand point spacing:** Computed via *Punktabstand berechnen* (`runSpacing`, worker role `sp-job`) and stored in separate `spacing_<n>.bin` files (`meta.spIdx`) without modifying point `.bin` files.

**Binary point record (`REC = 20` bytes):**

```text
int32 x, y, z   quantized relative to meta.rootMin, unit meta.scale (m)
u8  r, g, b, i  color + intensity
u16 scan        index in meta.scans; 65535 = deleted (point cloud editing)
u16 spacing     estimated point spacing in 0.1 mm
```

Every point belongs to **exactly one** real node (`realNodes(m)`, excluding proxy nodes). `CACHE_FORMAT` (currently `'0.3'`) should only be bumped when breaking the binary/meta schema, as it forces re-imports.

### 4.2 Project Cache Folder

```text
meta.json             project metadata & inspection state
<prefix>_<n>.bin      point data chunks (up to capPts points each)
spacing_<n>.bin       on-demand point spacing values (u16 per point)
edit_<id>.bin         undo buffer for point cloud edits
reg_vox.bin           voxel visualization data for registration check
report_shot_*.jpg     viewport screenshots for the PDF report
note_*.jpg            screenshots for inspection notes
(LGSX)                cube panorama JPEGs and Cyclone PDF report (if imported)
exporte/              staging folder for OPFS exports
```

---

## 5. Implemented Inspection Methods

These algorithms reflect development assumptions rather than formal standards:

| Topic | Implementation |
|---|---|
| Point spacing | Estimated from point counts in 3×3×3 neighbor cells (6 cm cell size; 24/96 cm in sparse areas), not an exact k-NN search. |
| Density traffic light | Green: ≥ 95% of points ≤ target spacing; yellow: ≥ 80%; otherwise red. |
| Registration check | PCA plane per voxel & scan; compares co-planar neighbor scans; 95th percentile of \|d\| as "2σ" per scan pair; robust 6-DOF adjustment. Slab thickness 2σ per voxel; kurtosis < 1.6 flags double walls. |
| LGSX metrics | Extracted 1:1 from the Cyclone project SQLite database. |
| Model comparison | Exact point-to-triangle distance; summary metrics sampled up to 4M points; green ≤ tolerance, yellow ≤ 2× tolerance. |
| Control points (Surface) | ΔZ = median of densest elevation cluster within search radius r; < 3 points marked "unsicher" (uncertain). |
| Control points (Point) | Manual click on target (7 px pick radius) → ΔX, ΔY, ΔZ, horizontal position error. |
| General tolerance colors | Green ≤ tolerance, yellow ≤ 2× tolerance, red above. |

---

## 6. Known Limitations & Roadmap

- **OPFS quota:** Multi-GB projects require selecting a local SSD folder instead of browser-internal OPFS.
- **LGSX point import:** LGSX files do not store a scan ID per point; each point is assigned to its nearest station (`scan.assigned = 'nearest'`). JPEG XR images (HDR/depth) are not supported by Edge; only JPEG cube faces are displayed.
- **Control points:** No coordinate system transformation (only swapped X/Y axis detection).
- **Scale tested:** Tested on real datasets up to 30 GB (1.56 billion points, ~5.5 min import). Registration check and meshing were partially tested at 30 GB scale.
- **Planned / potential enhancements:**
  - Top-down density and gap map in the PDF report
  - Station coordinate list appendix
  - Comparison against a previous inspection of the same delivery
  - Coordinate transformation support for control points
  - English UI localization

---

## 7. Development Notes

- `pointcloud-tool.html` is ~540 KB; navigate directly via `// ====` and `// ----` section markers.
- Test every change in Edge via the local HTTP server (`?url=`) and check DevTools console for errors.
- Keep `<div id="help">` (the in-app manual) up to date whenever features change.
- Update `TOOL_VERSION` and the sidebar header subtitle for releases; only change `APP_VERSION` (E57 writer) and `CACHE_FORMAT` when genuinely required.

---

## License & Trademarks

This project is licensed under the **GNU General Public License v3.0 (GPL-3.0-or-later)** — see [`LICENSE`](LICENSE).  
Provided "AS IS" without warranty of any kind.

**Trademark Notice:** *Leica*, *Cyclone REGISTER 360*, and *LGSX* are trademarks or formats of Leica Geosystems. This project is an independent open-source tool and is not affiliated with Leica Geosystems.
