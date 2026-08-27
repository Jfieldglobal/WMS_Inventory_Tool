# WMS Inventory Tool

Python tooling that turns raw warehouse stock exports (MSF `stock_inventory_location_view`
Excel files) into three deliverables for mission material planning:

1. **Inventory prep workbook** — a cleaned, batch-level stock-on-hand workbook with an
   item master, expiry watch list, data-quality exception register, and reconciliation
   against the source export headers.
2. **Inspection report** (Markdown + HTML) — a read-only audit of the source files:
   structure, hidden rows, sentinel values, suspect unit costs, encoding traps.
3. **Mission Material Requirements Plan** — a 21-sheet Excel plan (~190 requirement
   lines across 13 workstreams: energy, electrical, winterisation, WASH, waste/IPC,
   fleet, tools, office, medical support, safety) with live shortage formulas,
   dropdown validation lists, a validation register, and full source traceability.

## Ground rules

- **Originals are read-only.** Files in `input/` are immutable evidence. Scripts open
  them read-only and never write into that directory. Integrity is verified by SHA-256
  before and after every processing step.
- **No operational data in the repository.** `input/`, `output/`, and `reports/` are
  git-ignored (only `.gitkeep` placeholders are committed). The repo holds code and
  documentation only.
- **Nothing is invented.** Item codes, quantities, and values come only from the source
  files. Requirement lines without a source code are marked "Code required"; every
  proposed quantity carries its calculation basis; planning assumptions are labelled.
- **Grey stock is never auto-counted as usable.** It is tracked in its own column with
  usability pending inspection/validation.

## Folder structure

| Path       | Purpose                                                              |
|------------|----------------------------------------------------------------------|
| `input/`   | Original WMS exports, unmodified. Read-only. Never committed.        |
| `output/`  | Generated workbooks (prep workbook, requirements plan). Not committed. |
| `reports/` | Inspection reports and scan outputs. Not committed.                  |
| `scripts/` | All build code (see Usage).                                          |
| `config/`  | Schemas / column mappings / parameters (currently empty).            |

## Installation

Requires Python 3.13+ (developed on 3.13.14, Windows 11).

```powershell
git clone https://github.com/Jfieldglobal/WMS_Inventory_Tool.git
cd WMS_Inventory_Tool
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Dependencies (pinned in `requirements.txt`): `pandas`, `openpyxl` (read .xlsx),
`xlsxwriter` (write formatted .xlsx), `duckdb`, `frictionless`, `plotly`.

## Usage

Place the two warehouse exports in `input/` (file names are configured at the top of
`scripts/build_wms_workbook.py`), then run the pipeline in order:

```powershell
# 1. Clean + profile the raw exports -> output/WMS_master_data_prep_<date>.xlsx
python scripts/build_wms_workbook.py

# 2. Optional: workstream keyword/prefix scan -> reports/inv_scan.txt
python scripts/categorize_inventory.py

# 3. Build the 21-sheet requirements plan
#    -> output/MSF_Mission_Material_Requirements_Plan.xlsx
python scripts/build_mrp.py
```

### How the requirements plan is structured

- `scripts/mrp/core.py` — inventory loader, stock-to-requirement matcher (each
  inventory code is assigned to at most one requirement line; `CODE`, `PFX*`, `~DESC`,
  and `!EXCLUDE` match specs), and the requirement-line factory.
- `scripts/mrp/data_a_f.py`, `data_g_m.py` — the requirement lines themselves,
  workstreams A–M. **Edit these to change the plan**, then re-run `build_mrp.py`.
- `scripts/mrp/render.py`, `render2.py` — Excel rendering: master table with
  structured-reference formulas (shortages recalculate live and auto-fill on new
  rows), horizon/workstream views, executive summary driven by COUNTIFS/SUMPRODUCT,
  assumption register, source traceability, validation lists.

**Warning:** re-running `build_mrp.py` regenerates the plan workbook and overwrites
manual edits made in Excel. Persistent changes belong in the `data_*.py` files.

## Known environment quirk (Windows Smart App Control)

On machines with Smart App Control, the first import of a freshly installed package
with compiled extensions can fail with a bogus `ImportError: DLL load failed`. It is a
one-time reputation check — just re-run; do not reinstall the package.

## Status

Pipeline complete and verified against the 2026-08-25 snapshot (965 stock lines,
LOG + Grey Stock locations). Requirement data reflects the initial mission needs
assessment and awaits technical / medical validation.
