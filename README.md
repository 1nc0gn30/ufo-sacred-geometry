<h1 align="center">UFO Sacred Geometry Studio</h1>

<p align="center">Parametric sacred geometry, agro-glyph, star polyhedron, and cymatic CAD engine with SVG, DXF, OBJ export, local HTTP workstation, and Model Context Protocol server. Zero Python runtime dependencies.</p>

<p align="center">
  <img src="assets/hero-banner.svg" alt="UFO Sacred Geometry Studio Banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-2.5.0-blue?style=flat-square" alt="version" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="license" />
  <img src="https://img.shields.io/badge/python-%3E%3D3.9-3776AB?style=flat-square" alt="python" />
  <img src="https://img.shields.io/badge/tests-110_passing-brightgreen?style=flat-square" alt="tests" />
</p>

| Presets | MCP tools | Export formats | Tests |
| :---: | :---: | :---: | :---: |
| 29 | 9 | 4 (`svg`, `dxf`, `obj`, `json`) | 110 collected, `pytest tests/` |

## What It Does

Builds exact geometry ASTs (`Circle`, `Arc`, `LineSegment`, `Polygon`, `Spline`) in `src/ufo_sacred_geometry/` and renders them to CAD/3D files and an interactive HTML5 Canvas workstation (`public/index.html`, design influenced by Google Material 3):

- **Sacred generators** — Flower of Life, Seed/Egg/Fruit of Life, Vesica Piscis, Metatron's Cube, Sri Yantra, Merkaba, Tree of Life, Golden Ratio spirals, rectangles, triangles, and tori.
- **Agro-glyphs and phyllotaxis** — Milk Hill 409-circle Julia set, Barbury Castle tetrahedron, Chilbolton binary glyph, triskele vortices, and Golden-Angle (`137.507764°`) Fibonacci phyllotaxis discs.
- **Star polyhedra and cymatics** (`star_polyhedra.py`) — Kepler-Poinsot and Archimedean projections (`cuboctahedron`, `small_stellated_dodecahedron`, `great_stellated_dodecahedron`, `icosidodecahedron`, `truncated_icosahedron`) plus Chladni nodal plates across Solfeggio (`174–963 Hz`) and Schumann (`7.83 Hz`) frequencies.
- **Exporters** (`exporters/`) — Themed `SVG` (`gold`, `blueprint`, `neon_matrix`, `obsidian_dark`, `light_minimal`), AutoCAD `DXF` (R12/2000, CNC/laser/waterjet), CNC G-Code (`.gcode`, G0/G1 moves), and extruded/beveled Wavefront `OBJ` relief meshes.

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/ufo-sacred-geometry.git
cd ufo-sacred-geometry
python3 -m pip install -e ".[dev]"
ufogeom serve --host 127.0.0.1 --port 8083
curl -s http://127.0.0.1:8083/health
ufogeom generate metatrons_cube --radius 120 --iterations 2 --theme blueprint -f svg -o metatron.svg
```

Or via the Node wrapper (`bin/ufo-geometry.js`): `node bin/ufo-geometry.js web` starts the same workstation on `http://127.0.0.1:8083`, and any other arguments pass through to the Python CLI.

```mermaid
flowchart LR
    CLI["ufogeom CLI"] --> GEN["generators/"]
    GEN --> AST["Geometry AST"]
    AST --> SVG["SVG / DXF / OBJ"]
    AST --> SRV["ui_server :8083"]
    AST --> MCP["mcp_server (stdio)"]
    SRV --> WEB["public/index.html workstation"]
```

## CLI & API

Entry points `ufo-sacred-geometry`, `sacred-geometry`, `ufogeom`, and `node bin/ufo-geometry.js` share the same subcommands:

| Command | Purpose |
| :--- | :--- |
| `ufogeom generate <preset> [--radius] [--iterations] [--theme] [-f svg\|dxf\|obj\|json] [-o file] [--json]` | Generate a pattern AST or CAD file |
| `ufogeom presets --category all\|sacred\|crop_circle\|spiral\|yantra\|field\|platonic [--json]` | List built-in presets |
| `ufogeom export <preset> -f svg\|dxf\|obj --radius 100 [-o file]` | Direct CAD/3D export |
| `ufogeom serve --host 127.0.0.1 --port 8083 [--open]` | Launch web workstation and REST API |
| `ufogeom mcp` | Run Model Context Protocol server over stdio (JSON-RPC 2.0, `2024-11-05`) |
| `ufogeom doctor` / `diagnostics` / `platform` | System diagnostics and math precision checks |
| `ufogeom test` | Internal self-verification runner |
| `ufogeom --status --json` / `--version` | Status telemetry / version (`2.5.0`) |

REST API (`127.0.0.1:8083`, `GET` unless noted):

| Path | Description |
| :--- | :--- |
| `/health`, `/api/health` | Service health and uptime |
| `/api/presets`, `/presets` | Full preset catalog |
| `/api/stats`, `/stats` | Version, generation count, preset count, exporters |
| `/api/diagnostics`, `/diagnostics` | Platform info, constants (`phi`, `sqrt(3)`, Golden Angle), endpoint list |
| `/api/generate` (`GET`, `POST`) | Pattern AST, latency, stats, `svg_preview` |
| `/api/export-svg` (`GET`, `POST`) | Vector `.svg` download |
| `/api/export-dxf` (`GET`, `POST`) | AutoCAD `.dxf` download |
| `/api/export-obj` (`GET`, `POST`) | Wavefront `.obj` mesh download |

Model Context Protocol tools (9), resources (`geometry://presets`, `geometry://catalog`), prompts (`geometry_create_crop_circle`, `geometry_create_mandala`): `geometry_generate`, `geometry_export_svg`, `geometry_export_dxf`, `geometry_export_obj`, `geometry_presets`, `geometry_phyllotaxis`, `geometry_diagnostics`, `geometry_star_polyhedron`, `geometry_sacred_resonance`.

## Examples

```bash
ufogeom presets --category all --json
ufogeom generate crop_circle --glyph-type julia_set --radius 140 -f dxf -o milk_hill.dxf
ufogeom generate phyllotaxis --seed-count 400 --divergence-angle 137.507764 --json
ufogeom export flower_of_life -f dxf --radius 100 --iterations 3 -o flower.dxf
ufogeom export merkaba -f obj --radius 120 --extrusion 5.0 --bevel --base-plate -o merkaba.obj
```

## Testing & Verification

```bash
python3 -m pytest -q
node bin/ufo-geometry.js --status --json
gitleaks detect --source . --no-banner --redact
```

## Project Tree

<details>
<summary>Full layout</summary>

```text
ufo-sacred-geometry/
├── assets/hero-banner.svg                  # Studio vector banner
├── server.py                               # Server launcher (127.0.0.1:8083)
├── bin/ufo-geometry.js                     # Unified CLI, web, and Electron launcher
├── public/index.html                       # Interactive HTML5 Canvas CAD workstation
├── src/ufo_sacred_geometry/
│   ├── models.py                           # GeometryAST, Point2D/3D, Circle, Arc, Polygon, Spline
│   ├── catalog.py                          # Preset catalog, category filters, & harmonic metadata
│   ├── generators/                         # Sacred geometry, agro-glyph, star polyhedra, & cymatics
│   ├── exporters/                          # SVG, AutoCAD DXF R12/2000, & Wavefront OBJ exporters
│   ├── ui_server.py                        # ThreadingHTTPServer REST API & static host (:8083)
│   ├── mcp_server.py                       # JSON-RPC 2.0 stdio MCP server (2024-11-05, 9 tools)
│   └── cli.py                              # Subcommand CLI (ufo-sacred-geometry / ufogeom)
└── tests/                                  # Pytest AST, generator, exporter, CLI, MCP, & HTTP suite
```

</details>

## Support

UFO Sacred Geometry Studio is 100% free and open source with zero paywalls.

- Optional community support: [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- Solana Tip Address: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK` (`solana:GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`)
- Zoth Studio v2 Dossier: [https://zoth.nullai.tech/tools/ufo-sacred-geometry](https://zoth.nullai.tech/tools/ufo-sacred-geometry)

## License & Attribution

Released under the [MIT License](LICENSE). Engineered by **Neal Frazier Tech** (`@1nc0gn30`, [github.com/1nc0gn30/ufo-sacred-geometry](https://github.com/1nc0gn30/ufo-sacred-geometry)) • [NullAI Platform](https://nullai.tech) • Cataloged in [Zoth Studio](https://zoth.nullai.tech).
