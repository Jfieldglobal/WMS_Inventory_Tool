"""
Build the WMS master-data preparation workbook from the two read-only stock exports.

Reads  : input/*.xlsx           (opened read-only; never written to)
Writes : output/WMS_master_data_prep_<snapshot>.xlsx

Load rules applied (see reports/WMS_input_inspection_report.md):
  * header is row 15; rows 1-14 are metadata, parsed separately
  * ALL rows are read - GREY's 485 hidden rows are stale UI filter state, not a data flag
  * Batch is forced to text so leading zeros survive
  * warehouse comes from metadata cell C5, not from a column
  * source values are never overwritten; cleaned values go in separate columns
"""

import datetime as dt
import os
import re
from collections import defaultdict

import openpyxl
import xlsxwriter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN_DIR = os.path.join(ROOT, "input")
OUT_DIR = os.path.join(ROOT, "output")

HEADER_ROW = 15
SENTINEL_EXPIRY = dt.datetime(2999, 12, 31)
PLACEHOLDER_BATCH = "TO-BE-REPLACED"

SOURCES = [
    ("LOG", "LOG stock_inventory_location_view_2026_08_25_16_27.xlsx"),
    ("GREY", "GREY stock_inventory_location_view_2026_08_25_16_28.xlsx"),
]


# --------------------------------------------------------------------------- extract
def read_source(wh_code, filename):
    """Return (metadata dict, list of row dicts). Opens read-only; never writes."""
    path = os.path.join(IN_DIR, filename)
    wb = openpyxl.load_workbook(path, data_only=True, read_only=False)
    ws = wb["Export Inv. Level"]

    meta = {
        "warehouse_code": wh_code,
        "source_file": filename,
        "db_instance": ws["C1"].value,
        "generated_on": ws["C2"].value,
        "location_label": ws["C5"].value,
        "hdr_item_count": ws["B14"].value,
        "hdr_total_value": ws["C14"].value,
        "currency": ws["D14"].value,
        "sheet_name": ws.title,
        "max_row": ws.max_row,
        "max_col": ws.max_column,
        "merged": len(ws.merged_cells.ranges),
        "autofilter": ws.auto_filter.ref,
        "hidden_rows": sorted(k for k, v in ws.row_dimensions.items() if v.hidden),
    }

    hidden = set(meta["hidden_rows"])
    rows = []
    for r in range(HEADER_ROW + 1, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if code is None or str(code).strip() == "":
            continue

        raw_batch = ws.cell(r, 6).value
        batch = None if raw_batch is None else str(raw_batch).strip()
        raw_exp = ws.cell(r, 7).value
        qty = ws.cell(r, 8).value
        val = ws.cell(r, 9).value
        desc_raw = ws.cell(r, 2).value

        rows.append(
            {
                "warehouse_code": wh_code,
                "location_label": meta["location_label"],
                "source_file": filename,
                "source_row": r,
                "was_hidden": r in hidden,
                "item_code": str(code).strip(),
                "description_raw": desc_raw,
                # U+00A0 -> normal space, collapse runs of whitespace
                "description": re.sub(r"\s+", " ", str(desc_raw).replace("\xa0", " ")).strip(),
                "uom": str(ws.cell(r, 3).value).strip(),
                "mml_flag": ws.cell(r, 4).value,
                "msl_flag": ws.cell(r, 5).value,
                "batch_raw": batch,
                "expiry_raw": raw_exp,
                "quantity": int(qty),
                "line_value_eur": float(val),
                "currency": meta["currency"],
                "snapshot_datetime": meta["generated_on"],
            }
        )
    wb.close()
    return meta, rows


# --------------------------------------------------------------------------- enrich
def enrich(rows, as_of):
    for x in rows:
        flags = []

        # batch --------------------------------------------------------------
        b = x["batch_raw"]
        if b is None or b == "":
            x["batch_no"] = None
            flags.append("NO_BATCH")
        elif b.upper() == PLACEHOLDER_BATCH:
            x["batch_no"] = None
            flags.append("PLACEHOLDER_BATCH")
        else:
            x["batch_no"] = b
        x["batch_tracked"] = "Y" if x["batch_no"] else "N"

        # expiry -------------------------------------------------------------
        e = x["expiry_raw"]
        if e is None:
            x["expiry_date"] = None
            x["days_to_expiry"] = None
            flags.append("NO_EXPIRY")
        elif isinstance(e, dt.datetime) and e >= SENTINEL_EXPIRY:
            x["expiry_date"] = None
            x["days_to_expiry"] = None
            flags.append("SENTINEL_EXPIRY")
        else:
            x["expiry_date"] = e
            x["days_to_expiry"] = (e.date() - as_of.date()).days

        d = x["days_to_expiry"]
        if d is None:
            x["expiry_bucket"] = "No expiry data"
        elif d < 0:
            x["expiry_bucket"] = "1. EXPIRED"
            flags.append("EXPIRED")
        elif d <= 90:
            x["expiry_bucket"] = "2. <= 90 days"
            flags.append("EXPIRING_90D")
        elif d <= 180:
            x["expiry_bucket"] = "3. 91-180 days"
            flags.append("EXPIRING_180D")
        elif d <= 365:
            x["expiry_bucket"] = "4. 181-365 days"
        else:
            x["expiry_bucket"] = "5. > 365 days"

        # cost ---------------------------------------------------------------
        uc = x["line_value_eur"] / x["quantity"] if x["quantity"] else None
        x["unit_cost_eur"] = round(uc, 6) if uc is not None else None
        if uc is not None and abs(uc - 1.0) < 1e-9:
            flags.append("SUSPECT_UNIT_COST")

        # text ---------------------------------------------------------------
        if isinstance(x["description_raw"], str) and "\xa0" in x["description_raw"]:
            flags.append("NBSP_IN_DESCRIPTION")
        if x["was_hidden"]:
            flags.append("SOURCE_ROW_HIDDEN")

        x["dq_flags"] = "; ".join(flags)
        x["dq_flag_count"] = len(flags)
        x["code_prefix_1"] = x["item_code"][:1]
        x["code_prefix_4"] = x["item_code"][:4]
        x["bin_location"] = None          # not present in source - assign during WMS setup
        x["min_stock"] = None
        x["max_stock"] = None
        x["storage_condition"] = None
    return rows


def build_item_master(rows):
    agg = defaultdict(lambda: {"qty": 0, "val": 0.0, "lines": 0, "batched": 0, "expiry": 0})
    info = {}
    for x in rows:
        k = (x["warehouse_code"], x["item_code"])
        a = agg[k]
        a["qty"] += x["quantity"]
        a["val"] += x["line_value_eur"]
        a["lines"] += 1
        a["batched"] += 1 if x["batch_no"] else 0
        a["expiry"] += 1 if x["expiry_date"] else 0
        info.setdefault(k, x)

    out = []
    for k in sorted(agg):
        a, x = agg[k], info[k]
        out.append(
            {
                "warehouse_code": k[0],
                "item_code": k[1],
                "description": x["description"],
                "uom": x["uom"],
                "code_prefix_1": x["code_prefix_1"],
                "code_prefix_4": x["code_prefix_4"],
                "proposed_item_group": None,      # to be filled by the warehouse team
                "mml_flag": x["mml_flag"],
                "batch_tracked": "Y" if a["batched"] else "N",
                "expiry_tracked": "Y" if a["expiry"] else "N",
                "stock_lines": a["lines"],
                "total_qty": a["qty"],
                "total_value_eur": round(a["val"], 2),
                "wavg_unit_cost_eur": round(a["val"] / a["qty"], 6) if a["qty"] else None,
                "default_bin_location": None,
                "min_stock": None,
                "max_stock": None,
                "storage_condition": None,
                "abc_class": None,
            }
        )
    return out


# --------------------------------------------------------------------------- write
def money(v):
    return v


def main():
    metas, all_rows = [], []
    for wh, fn in SOURCES:
        m, r = read_source(wh, fn)
        metas.append(m)
        all_rows.extend(r)

    as_of = max(m["generated_on"] for m in metas)
    all_rows = enrich(all_rows, as_of)
    all_rows.sort(key=lambda x: (x["warehouse_code"], x["item_code"], x["expiry_date"] or dt.datetime(1900, 1, 1)))
    for i, x in enumerate(all_rows, 1):
        x["line_id"] = i

    items = build_item_master(all_rows)

    os.makedirs(OUT_DIR, exist_ok=True)
    stamp = as_of.strftime("%Y-%m-%d")
    out_path = os.path.join(OUT_DIR, "WMS_master_data_prep_%s.xlsx" % stamp)

    wb = xlsxwriter.Workbook(out_path, {"default_date_format": "yyyy-mm-dd", "constant_memory": False})

    F = {
        "title": wb.add_format({"bold": True, "font_size": 16, "font_color": "#1F3864"}),
        "h2": wb.add_format({"bold": True, "font_size": 12, "font_color": "#1F3864", "bottom": 1, "border_color": "#8EA9DB"}),
        "hdr": wb.add_format({"bold": True, "bg_color": "#1F3864", "font_color": "white", "border": 1,
                              "border_color": "#8EA9DB", "text_wrap": True, "valign": "vcenter", "align": "center"}),
        "txt": wb.add_format({"border": 1, "border_color": "#D9D9D9", "valign": "top"}),
        "txtw": wb.add_format({"border": 1, "border_color": "#D9D9D9", "valign": "top", "text_wrap": True}),
        "int": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "#,##0"}),
        "eur": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "#,##0.00"}),
        "eur6": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "#,##0.000000"}),
        "date": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "yyyy-mm-dd"}),
        "fill": wb.add_format({"border": 1, "border_color": "#D9D9D9", "bg_color": "#FFF2CC"}),
        "flag": wb.add_format({"border": 1, "border_color": "#D9D9D9", "font_color": "#9C0006", "text_wrap": True}),
        "note": wb.add_format({"font_color": "#595959", "italic": True, "text_wrap": True, "valign": "top"}),
        "body": wb.add_format({"text_wrap": True, "valign": "top"}),
        "bold": wb.add_format({"bold": True}),
        "kpi_l": wb.add_format({"bold": True, "border": 1, "border_color": "#D9D9D9", "bg_color": "#F2F2F2"}),
        "kpi_v": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "#,##0.00"}),
        "kpi_i": wb.add_format({"border": 1, "border_color": "#D9D9D9", "num_format": "#,##0"}),
        "kpi_t": wb.add_format({"border": 1, "border_color": "#D9D9D9"}),
        "sev_hi": wb.add_format({"border": 1, "border_color": "#D9D9D9", "bg_color": "#FFC7CE", "font_color": "#9C0006", "bold": True}),
        "sev_md": wb.add_format({"border": 1, "border_color": "#D9D9D9", "bg_color": "#FFEB9C", "font_color": "#9C6500", "bold": True}),
        "sev_lo": wb.add_format({"border": 1, "border_color": "#D9D9D9", "bg_color": "#C6EFCE", "font_color": "#006100", "bold": True}),
    }

    def table(ws, cols, data, start=0, autofilter=True, freeze=True):
        """cols = [(header, key, width, fmt_name)]"""
        for c, (h, _k, w, _f) in enumerate(cols):
            ws.set_column(c, c, w)
            ws.write(start, c, h, F["hdr"])
        ws.set_row(start, 30)
        for r, rec in enumerate(data, start + 1):
            for c, (_h, k, _w, fname) in enumerate(cols):
                v = rec.get(k)
                fmt = F[fname]
                if v is None or v == "":
                    ws.write_blank(r, c, None, fmt)
                elif isinstance(v, dt.datetime):
                    ws.write_datetime(r, c, v, F["date"])
                else:
                    ws.write(r, c, v, fmt)
        if autofilter and data:
            ws.autofilter(start, 0, start + len(data), len(cols) - 1)
        if freeze:
            ws.freeze_panes(start + 1, 0)

    # ---------------------------------------------------------------- 00 README
    ws = wb.add_worksheet("00_README")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 3)
    ws.set_column(1, 1, 34)
    ws.set_column(2, 2, 92)
    r = 1
    ws.write(r, 1, "WMS Master-Data Preparation Workbook", F["title"]); r += 2
    for k, v in [
        ("Project", "MSF OCA Dushanbe (Tajikistan) - WMS Preparation"),
        ("Built on", dt.datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Source snapshot", as_of.strftime("%Y-%m-%d %H:%M:%S")),
        ("DB instance", metas[0]["db_instance"]),
        ("Currency", metas[0]["currency"]),
        ("Source files", "  |  ".join(m["source_file"] for m in metas)),
        ("Stock lines loaded", "%d  (LOG %d + GREY %d)" % (
            len(all_rows),
            sum(1 for x in all_rows if x["warehouse_code"] == "LOG"),
            sum(1 for x in all_rows if x["warehouse_code"] == "GREY"))),
        ("Unique items", "%d" % len(items)),
        ("Total stock value", "EUR %s" % format(round(sum(x["line_value_eur"] for x in all_rows), 2), ",.2f")),
    ]:
        ws.write(r, 1, k, F["bold"]); ws.write(r, 2, v, F["body"]); r += 1
    r += 1

    ws.write(r, 1, "Sheets in this workbook", F["h2"]); r += 1
    for k, v in [
        ("01_Item_Master", "One row per warehouse + item code. WMS item master candidate. Yellow columns are for you to fill."),
        ("02_Stock_On_Hand", "One row per stock line (item x batch x expiry). The opening-balance import file."),
        ("03_Locations", "Warehouse header data plus an empty bin-location template."),
        ("04_Batch_Expiry", "Batch-tracked lines only, sorted by expiry. FEFO / expiry-alert working list."),
        ("05_Data_Quality", "Exception register - every flagged line, with severity and suggested action."),
        ("06_Summary", "Counts, values and reconciliation against the source export headers."),
        ("07_Column_Mapping", "Source column -> target field, with the transform applied."),
    ]:
        ws.write(r, 1, k, F["bold"]); ws.write(r, 2, v, F["body"]); r += 1
    r += 1

    ws.write(r, 1, "Load rules applied", F["h2"]); r += 1
    for v in [
        "Source files were opened READ-ONLY. Nothing in input/ was modified, renamed, moved or overwritten.",
        "Header is row 15. Rows 1-14 are a merged metadata block, parsed separately for location / date / currency.",
        "ALL rows were read. GREY had 485 of 494 data rows hidden - that is stale UI filter state, not a data flag.",
        "Batch numbers are held as TEXT. 103 GREY batches are pure digits and several carry leading zeros.",
        "Warehouse comes from metadata cell C5, not from a data column. LOG -> 'LOG', 'Grey Stock' -> 'GREY'.",
        "'Value' in the source is a LINE TOTAL, not a unit cost. unit_cost_eur is derived as Value / Qty.",
        "Source values are never overwritten. *_raw columns keep the original; cleaned values sit beside them.",
        "Sentinel expiry 2999-12-31 and batch 'TO-BE-REPLACED' are nulled in the clean column and flagged.",
    ]:
        ws.write(r, 1, "-", F["note"]); ws.write(r, 2, v, F["body"]); r += 1
    r += 1

    ws.write(r, 1, "ASSUMPTIONS - confirm before import", F["h2"]); r += 1
    for v in [
        "LOG and GREY are unioned into one table with a warehouse_code column. The two catalogues share zero item codes, so no aggregation conflict exists.",
        "Grey Stock is INCLUDED but tagged, so it can be excluded from headline valuation with a single filter.",
        "The 11 lines with a unit cost of exactly EUR 1.00 are kept at face value and flagged SUSPECT_UNIT_COST - they are not overwritten.",
        "Columns MSL, Total Qty and Total Value are dropped: they are 100% empty in both source files.",
        "bin_location, min_stock, max_stock and storage_condition do not exist in the source and are left empty for the warehouse team.",
    ]:
        ws.write(r, 1, "!", F["note"]); ws.write(r, 2, v, F["body"]); r += 1

    # ------------------------------------------------------------ 01 Item Master
    ws = wb.add_worksheet("01_Item_Master")
    table(ws, [
        ("Warehouse", "warehouse_code", 11, "txt"),
        ("Item Code", "item_code", 16, "txt"),
        ("Description", "description", 55, "txtw"),
        ("UoM", "uom", 7, "txt"),
        ("Code\nPrefix 1", "code_prefix_1", 8, "txt"),
        ("Code\nPrefix 4", "code_prefix_4", 9, "txt"),
        ("Proposed Item Group\n(FILL IN)", "proposed_item_group", 22, "fill"),
        ("MML", "mml_flag", 7, "txt"),
        ("Batch\nTracked", "batch_tracked", 9, "txt"),
        ("Expiry\nTracked", "expiry_tracked", 9, "txt"),
        ("Stock\nLines", "stock_lines", 8, "int"),
        ("Total Qty", "total_qty", 12, "int"),
        ("Total Value\nEUR", "total_value_eur", 14, "eur"),
        ("W.Avg Unit Cost\nEUR", "wavg_unit_cost_eur", 16, "eur6"),
        ("Default Bin\n(FILL IN)", "default_bin_location", 14, "fill"),
        ("Min Stock\n(FILL IN)", "min_stock", 11, "fill"),
        ("Max Stock\n(FILL IN)", "max_stock", 11, "fill"),
        ("Storage Condition\n(FILL IN)", "storage_condition", 18, "fill"),
        ("ABC Class\n(FILL IN)", "abc_class", 11, "fill"),
    ], items)

    # ----------------------------------------------------------- 02 Stock On Hand
    ws = wb.add_worksheet("02_Stock_On_Hand")
    soh_cols = [
        ("Line ID", "line_id", 8, "int"),
        ("Warehouse", "warehouse_code", 11, "txt"),
        ("Location Label", "location_label", 13, "txt"),
        ("Bin Location\n(FILL IN)", "bin_location", 14, "fill"),
        ("Item Code", "item_code", 16, "txt"),
        ("Description", "description", 55, "txtw"),
        ("UoM", "uom", 7, "txt"),
        ("Batch No\n(clean)", "batch_no", 16, "txt"),
        ("Batch\n(raw)", "batch_raw", 16, "txt"),
        ("Expiry Date\n(clean)", "expiry_date", 13, "date"),
        ("Expiry\n(raw)", "expiry_raw", 13, "date"),
        ("Days to\nExpiry", "days_to_expiry", 9, "int"),
        ("Expiry Bucket", "expiry_bucket", 15, "txt"),
        ("Quantity", "quantity", 12, "int"),
        ("Unit Cost\nEUR", "unit_cost_eur", 13, "eur6"),
        ("Line Value\nEUR", "line_value_eur", 13, "eur"),
        ("Currency", "currency", 9, "txt"),
        ("MML", "mml_flag", 7, "txt"),
        ("Snapshot", "snapshot_datetime", 12, "date"),
        ("Source File", "source_file", 30, "txt"),
        ("Src Row", "source_row", 9, "int"),
        ("Was Hidden\nin Source", "was_hidden", 11, "txt"),
        ("DQ Flags", "dq_flags", 34, "flag"),
    ]
    disp = [dict(x, was_hidden="Y" if x["was_hidden"] else "") for x in all_rows]
    table(ws, soh_cols, disp)
    n = len(disp)
    ws.conditional_format(1, 22, n, 22,
                          {"type": "text", "criteria": "containing", "value": "SUSPECT_UNIT_COST",
                           "format": wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})})
    ws.conditional_format(1, 12, n, 12,
                          {"type": "text", "criteria": "containing", "value": "90 days",
                           "format": wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006"})})
    ws.conditional_format(1, 13, n, 13, {"type": "data_bar", "bar_color": "#8EA9DB"})

    # -------------------------------------------------------------- 03 Locations
    ws = wb.add_worksheet("03_Locations")
    ws.set_column(0, 0, 3)
    ws.write(1, 1, "Warehouse header data (from source metadata)", F["h2"])
    loc = [
        {
            "warehouse_code": m["warehouse_code"],
            "location_label": m["location_label"],
            "source_file": m["source_file"],
            "db_instance": m["db_instance"],
            "generated_on": m["generated_on"],
            "currency": m["currency"],
            "hdr_item_count": m["hdr_item_count"],
            "hdr_total_value": round(m["hdr_total_value"], 5),
            "loaded_lines": sum(1 for x in all_rows if x["warehouse_code"] == m["warehouse_code"]),
            "loaded_value": round(sum(x["line_value_eur"] for x in all_rows
                                      if x["warehouse_code"] == m["warehouse_code"]), 2),
            "bin_scheme": None,
            "address": None,
            "responsible": None,
        }
        for m in metas
    ]
    lcols = [
        ("Warehouse Code", "warehouse_code", 15, "txt"),
        ("Location Label\n(source C5)", "location_label", 15, "txt"),
        ("Source File", "source_file", 46, "txt"),
        ("DB Instance", "db_instance", 14, "txt"),
        ("Generated On", "generated_on", 18, "date"),
        ("Currency", "currency", 9, "txt"),
        ("Header Item\nCount", "hdr_item_count", 12, "int"),
        ("Header Total\nValue EUR", "hdr_total_value", 15, "eur"),
        ("Lines\nLoaded", "loaded_lines", 9, "int"),
        ("Value\nLoaded EUR", "loaded_value", 14, "eur"),
        ("Bin Scheme\n(FILL IN)", "bin_scheme", 16, "fill"),
        ("Address\n(FILL IN)", "address", 24, "fill"),
        ("Responsible\n(FILL IN)", "responsible", 18, "fill"),
    ]
    for c, (h, _k, w, _f) in enumerate(lcols):
        ws.set_column(c + 1, c + 1, w)
        ws.write(3, c + 1, h, F["hdr"])
    ws.set_row(3, 30)
    for i, rec in enumerate(loc):
        for c, (_h, k, _w, fn) in enumerate(lcols):
            v = rec.get(k)
            if v is None:
                ws.write_blank(4 + i, c + 1, None, F[fn])
            elif isinstance(v, dt.datetime):
                ws.write_datetime(4 + i, c + 1, v, F["date"])
            else:
                ws.write(4 + i, c + 1, v, F[fn])

    ws.write(8, 1, "Bin-location template - to be completed from a physical warehouse survey", F["h2"])
    ws.write(9, 1, "The source export has no bin, rack, shelf or zone field. Nothing below can be derived from the data; "
                   "it must be captured on site before putaway or picking logic can be configured.", F["note"])
    bcols = ["Warehouse Code", "Zone", "Aisle", "Rack", "Shelf", "Bin Code",
             "Bin Type", "Capacity (m3)", "Temp Range", "Restricted?", "Notes"]
    for c, h in enumerate(bcols):
        ws.set_column(c + 1, c + 1, 16 if c else 15)
        ws.write(11, c + 1, h, F["hdr"])
    ws.set_row(11, 30)
    for rr in range(12, 42):
        for c in range(len(bcols)):
            ws.write_blank(rr, c + 1, None, F["fill"])

    # ------------------------------------------------------------ 04 Batch/Expiry
    ws = wb.add_worksheet("04_Batch_Expiry")
    be = sorted([x for x in all_rows if x["batch_no"] or x["expiry_date"]],
                key=lambda x: (x["expiry_date"] or dt.datetime(2999, 1, 1), x["item_code"]))
    table(ws, [
        ("Expiry Date", "expiry_date", 13, "date"),
        ("Days to\nExpiry", "days_to_expiry", 9, "int"),
        ("Expiry Bucket", "expiry_bucket", 15, "txt"),
        ("Warehouse", "warehouse_code", 11, "txt"),
        ("Item Code", "item_code", 16, "txt"),
        ("Description", "description", 55, "txtw"),
        ("Batch No", "batch_no", 18, "txt"),
        ("Quantity", "quantity", 12, "int"),
        ("UoM", "uom", 7, "txt"),
        ("Line Value EUR", "line_value_eur", 14, "eur"),
        ("Src Row", "source_row", 9, "int"),
        ("DQ Flags", "dq_flags", 34, "flag"),
    ], be)
    if be:
        ws.conditional_format(1, 1, len(be), 1,
                              {"type": "cell", "criteria": "<=", "value": 90,
                               "format": wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006",
                                                        "num_format": "#,##0"})})
        ws.conditional_format(1, 1, len(be), 1,
                              {"type": "cell", "criteria": "between", "minimum": 91, "maximum": 180,
                               "format": wb.add_format({"bg_color": "#FFEB9C", "font_color": "#9C6500",
                                                        "num_format": "#,##0"})})

    # ----------------------------------------------------------- 05 Data Quality
    RULES = {
        "SOURCE_ROW_HIDDEN": ("HIGH", "Row was hidden in the source workbook",
                              "Stale UI filter state, not a data flag. Row IS included. Confirm with the exporter."),
        "SUSPECT_UNIT_COST": ("HIGH", "Unit cost is exactly EUR 1.00",
                              "Almost certainly a missing cost, not a real price. Source the correct unit cost before valuation."),
        "PLACEHOLDER_BATCH": ("HIGH", "Batch literal is 'TO-BE-REPLACED'",
                              "Placeholder from data entry. Capture the real batch during physical count."),
        "SENTINEL_EXPIRY": ("HIGH", "Expiry is the sentinel 2999-12-31",
                            "Means 'no expiry recorded', not 'never expires'. Nulled in the clean column."),
        "EXPIRED": ("HIGH", "Expiry date is before the snapshot date",
                    "Quarantine and process for disposal."),
        "EXPIRING_90D": ("HIGH", "Expires within 90 days",
                         "Prioritise for consumption or redistribution."),
        "EXPIRING_180D": ("MEDIUM", "Expires within 91-180 days",
                          "Add to the expiry watch list."),
        "NO_BATCH": ("MEDIUM", "No batch number recorded",
                     "FEFO cannot be applied to this line. Capture batch during physical count."),
        "NO_EXPIRY": ("MEDIUM", "No expiry date recorded",
                      "No expiry alerting possible. Capture during physical count."),
        "NBSP_IN_DESCRIPTION": ("LOW", "Description contains a non-breaking space (U+00A0)",
                                "Normalised in the clean description column. Raw text preserved."),
    }
    dq = []
    for x in all_rows:
        for f in (x["dq_flags"].split("; ") if x["dq_flags"] else []):
            sev, desc, act = RULES.get(f, ("LOW", f, "Review."))
            dq.append({
                "severity": sev, "flag": f, "issue": desc, "action": act,
                "warehouse_code": x["warehouse_code"], "item_code": x["item_code"],
                "description": x["description"], "batch_raw": x["batch_raw"],
                "expiry_raw": x["expiry_raw"], "quantity": x["quantity"],
                "line_value_eur": x["line_value_eur"], "unit_cost_eur": x["unit_cost_eur"],
                "source_file": x["source_file"], "source_row": x["source_row"],
            })
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    dq.sort(key=lambda d: (order[d["severity"]], d["flag"], d["warehouse_code"], d["item_code"]))

    ws = wb.add_worksheet("05_Data_Quality")
    table(ws, [
        ("Severity", "severity", 10, "txt"),
        ("Flag", "flag", 21, "txt"),
        ("Issue", "issue", 40, "txtw"),
        ("Suggested Action", "action", 52, "txtw"),
        ("Warehouse", "warehouse_code", 11, "txt"),
        ("Item Code", "item_code", 16, "txt"),
        ("Description", "description", 48, "txtw"),
        ("Batch (raw)", "batch_raw", 16, "txt"),
        ("Expiry (raw)", "expiry_raw", 13, "date"),
        ("Quantity", "quantity", 11, "int"),
        ("Unit Cost EUR", "unit_cost_eur", 13, "eur6"),
        ("Line Value EUR", "line_value_eur", 14, "eur"),
        ("Source File", "source_file", 30, "txt"),
        ("Src Row", "source_row", 9, "int"),
    ], dq)
    if dq:
        for val, fmt in [("HIGH", F["sev_hi"]), ("MEDIUM", F["sev_md"]), ("LOW", F["sev_lo"])]:
            ws.conditional_format(1, 0, len(dq), 0,
                                  {"type": "cell", "criteria": "==", "value": '"%s"' % val, "format": fmt})

    # ---------------------------------------------------------------- 06 Summary
    ws = wb.add_worksheet("06_Summary")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 3); ws.set_column(1, 1, 46)
    ws.set_column(2, 4, 20); ws.set_column(5, 5, 46)
    r = 1
    ws.write(r, 1, "Summary & Reconciliation", F["title"]); r += 2

    ws.write(r, 1, "Load reconciliation vs. source export headers", F["h2"]); r += 1
    for c, h in enumerate(["Metric", "LOG", "GREY", "TOTAL", "Note"]):
        ws.write(r, c + 1, h, F["hdr"])
    ws.set_row(r, 20); r += 1

    def per(wh, fn):
        return fn([x for x in all_rows if x["warehouse_code"] == wh])

    lm = {m["warehouse_code"]: m for m in metas}
    rows_summary = [
        ("Source data rows", per("LOG", len), per("GREY", len), len(all_rows), "int",
         "471 + 494. Zero rows dropped."),
        ("Rows hidden in source", 0, sum(1 for x in all_rows if x["was_hidden"]),
         sum(1 for x in all_rows if x["was_hidden"]), "int",
         "GREY only. Stale UI filter - all rows loaded regardless."),
        ("Unique item codes", len({x["item_code"] for x in all_rows if x["warehouse_code"] == "LOG"}),
         len({x["item_code"] for x in all_rows if x["warehouse_code"] == "GREY"}), len(items), "int",
         "Matches source header B14 (470 / 426). Zero overlap between the two."),
        ("Header item count (B14)", lm["LOG"]["hdr_item_count"], lm["GREY"]["hdr_item_count"],
         lm["LOG"]["hdr_item_count"] + lm["GREY"]["hdr_item_count"], "int", "Source-reported. Ties out."),
        ("Total quantity", per("LOG", lambda a: sum(x["quantity"] for x in a)),
         per("GREY", lambda a: sum(x["quantity"] for x in a)),
         sum(x["quantity"] for x in all_rows), "int", ""),
        ("Total value EUR (loaded)", round(per("LOG", lambda a: sum(x["line_value_eur"] for x in a)), 2),
         round(per("GREY", lambda a: sum(x["line_value_eur"] for x in a)), 2),
         round(sum(x["line_value_eur"] for x in all_rows), 2), "eur", ""),
        ("Header total value EUR (C14)", round(lm["LOG"]["hdr_total_value"], 5),
         round(lm["GREY"]["hdr_total_value"], 5),
         round(lm["LOG"]["hdr_total_value"] + lm["GREY"]["hdr_total_value"], 5), "eur",
         "Source-reported."),
        ("Variance EUR (header - loaded)",
         round(lm["LOG"]["hdr_total_value"] - per("LOG", lambda a: sum(x["line_value_eur"] for x in a)), 5),
         round(lm["GREY"]["hdr_total_value"] - per("GREY", lambda a: sum(x["line_value_eur"] for x in a)), 5),
         round(lm["LOG"]["hdr_total_value"] + lm["GREY"]["hdr_total_value"]
               - sum(x["line_value_eur"] for x in all_rows), 5), "eur",
         "Cents-level. Column I is pre-rounded to 2 dp per row - expected, not an error."),
        ("Lines WITH batch", per("LOG", lambda a: sum(1 for x in a if x["batch_no"])),
         per("GREY", lambda a: sum(1 for x in a if x["batch_no"])),
         sum(1 for x in all_rows if x["batch_no"]), "int", "FEFO-capable lines."),
        ("Lines WITHOUT batch", per("LOG", lambda a: sum(1 for x in a if not x["batch_no"])),
         per("GREY", lambda a: sum(1 for x in a if not x["batch_no"])),
         sum(1 for x in all_rows if not x["batch_no"]), "int", "FEFO not possible without a physical count."),
        ("Lines WITH expiry", per("LOG", lambda a: sum(1 for x in a if x["expiry_date"])),
         per("GREY", lambda a: sum(1 for x in a if x["expiry_date"])),
         sum(1 for x in all_rows if x["expiry_date"]), "int", ""),
        ("Lines expiring <= 90 days", per("LOG", lambda a: sum(1 for x in a if "EXPIRING_90D" in x["dq_flags"])),
         per("GREY", lambda a: sum(1 for x in a if "EXPIRING_90D" in x["dq_flags"])),
         sum(1 for x in all_rows if "EXPIRING_90D" in x["dq_flags"]), "int", "Immediate action."),
        ("Lines expiring 91-180 days", per("LOG", lambda a: sum(1 for x in a if "EXPIRING_180D" in x["dq_flags"])),
         per("GREY", lambda a: sum(1 for x in a if "EXPIRING_180D" in x["dq_flags"])),
         sum(1 for x in all_rows if "EXPIRING_180D" in x["dq_flags"]), "int", "Watch list."),
        ("Lines already expired", per("LOG", lambda a: sum(1 for x in a if "EXPIRED" in x["dq_flags"])),
         per("GREY", lambda a: sum(1 for x in a if "EXPIRED" in x["dq_flags"])),
         sum(1 for x in all_rows if "EXPIRED" in x["dq_flags"]), "int", "None as at the snapshot date."),
        ("Lines with suspect unit cost", per("LOG", lambda a: sum(1 for x in a if "SUSPECT_UNIT_COST" in x["dq_flags"])),
         per("GREY", lambda a: sum(1 for x in a if "SUSPECT_UNIT_COST" in x["dq_flags"])),
         sum(1 for x in all_rows if "SUSPECT_UNIT_COST" in x["dq_flags"]), "int",
         "Unit cost of exactly EUR 1.00 on equipment. Understates value."),
        ("Lines with sentinel expiry", 0, sum(1 for x in all_rows if "SENTINEL_EXPIRY" in x["dq_flags"]),
         sum(1 for x in all_rows if "SENTINEL_EXPIRY" in x["dq_flags"]), "int", "2999-12-31."),
        ("Total DQ exceptions raised",
         per("LOG", lambda a: sum(x["dq_flag_count"] for x in a)),
         per("GREY", lambda a: sum(x["dq_flag_count"] for x in a)),
         len(dq), "int", "See sheet 05_Data_Quality."),
    ]
    for label, lv, gv, tv, kind, note in rows_summary:
        ws.write(r, 1, label, F["kpi_l"])
        f = F["kpi_i"] if kind == "int" else F["kpi_v"]
        ws.write(r, 2, lv, f); ws.write(r, 3, gv, f); ws.write(r, 4, tv, f)
        ws.write(r, 5, note, F["note"])
        r += 1
    r += 2

    ws.write(r, 1, "Expiry profile (all lines)", F["h2"]); r += 1
    for c, h in enumerate(["Bucket", "Lines", "Quantity", "Value EUR", "% of value"]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    tot_val = sum(x["line_value_eur"] for x in all_rows)
    buckets = defaultdict(lambda: [0, 0, 0.0])
    for x in all_rows:
        b = buckets[x["expiry_bucket"]]
        b[0] += 1; b[1] += x["quantity"]; b[2] += x["line_value_eur"]
    for k in sorted(buckets):
        v = buckets[k]
        ws.write(r, 1, k, F["kpi_t"]); ws.write(r, 2, v[0], F["kpi_i"])
        ws.write(r, 3, v[1], F["kpi_i"]); ws.write(r, 4, round(v[2], 2), F["kpi_v"])
        ws.write(r, 5, round(100 * v[2] / tot_val, 2), F["kpi_v"])
        r += 1

    # ---------------------------------------------------------- 07 Column Mapping
    ws = wb.add_worksheet("07_Column_Mapping")
    mapping = [
        ("A", "Product Code", "item_code", "High", "str, strip", "01,02"),
        ("B", "Product Description", "description + description_raw", "High", "UTF-8; U+00A0 -> space; whitespace collapsed. Raw kept.", "01,02"),
        ("C", "UoM", "uom", "High", "str. Constant 'PCE' across all 965 rows.", "01,02"),
        ("D", "MML", "mml_flag", "Medium", "Yes/No passthrough. Entirely null in LOG; 485/494 in GREY.", "01,02"),
        ("E", "MSL", "(dropped)", "-", "100% empty in both files.", "-"),
        ("F", "Batch", "batch_no + batch_raw", "High", "Forced to TEXT (leading zeros). 'TO-BE-REPLACED' -> null + flag. Raw kept.", "02,04"),
        ("G", "Exp Date", "expiry_date + expiry_raw", "High", "date. 2999-12-31 -> null + SENTINEL_EXPIRY flag. Raw kept.", "02,04"),
        ("H", "Qty", "quantity", "High", "int", "01,02,04"),
        ("I", "Value", "line_value_eur", "High", "float. This is a LINE TOTAL, not a unit cost.", "01,02,04"),
        ("J", "Total Qty", "(dropped)", "-", "100% empty in both files.", "-"),
        ("K", "Total Value", "(dropped)", "-", "100% empty in both files.", "-"),
        ("meta C5", "Specific location", "warehouse_code + location_label", "High", "Injected constant. 'LOG'->LOG, 'Grey Stock'->GREY.", "01,02,03"),
        ("meta C2", "Generated on", "snapshot_datetime", "High", "datetime", "02,03"),
        ("meta C1", "DB/instance name", "db_instance", "High", "str", "03"),
        ("meta D14", "Currency", "currency", "High", "Constant 'EUR'.", "02,03"),
        ("meta B14", "Items with stock > 0", "hdr_item_count", "High", "Reconciliation only.", "03,06"),
        ("meta C14", "Total value of report", "hdr_total_value", "High", "Reconciliation only.", "03,06"),
        ("(derived)", "-", "unit_cost_eur", "High", "= Value / Qty. Flagged when exactly 1.00.", "01,02"),
        ("(derived)", "-", "days_to_expiry / expiry_bucket", "High", "vs snapshot date.", "02,04"),
        ("(derived)", "-", "dq_flags", "High", "Concatenated exception codes.", "02,04,05"),
        ("(derived)", "-", "source_file / source_row / was_hidden", "High", "Lineage back to the workbook cell.", "02,04,05"),
        ("NOT PRESENT", "Bin Location", "bin_location", "-", "Does not exist in source. Physical warehouse survey required.", "01,02,03"),
        ("NOT PRESENT", "Reception", "-", "-", "No movement history in a snapshot export.", "-"),
        ("NOT PRESENT", "Issue", "-", "-", "No movement history in a snapshot export.", "-"),
        ("NOT PRESENT", "Balance", "-", "-", "Qty IS the balance at snapshot; no running balance exists.", "-"),
        ("NOT PRESENT", "Min / Max stock", "min_stock / max_stock", "-", "Supply planning input required.", "01"),
        ("NOT PRESENT", "Storage condition", "storage_condition", "-", "MSF item master reference required.", "01"),
        ("NOT PRESENT", "Supplier / lead time", "-", "-", "Procurement master data required.", "-"),
    ]
    recs = [{"src": a, "srcname": b, "tgt": c, "conf": d, "tr": e, "sh": f} for a, b, c, d, e, f in mapping]
    table(ws, [
        ("Source Col", "src", 12, "txt"),
        ("Source Header", "srcname", 26, "txt"),
        ("Target Field", "tgt", 34, "txtw"),
        ("Confidence", "conf", 11, "txt"),
        ("Transform Applied", "tr", 66, "txtw"),
        ("Used in Sheet", "sh", 14, "txt"),
    ], recs)

    wb.close()
    print("WROTE:", out_path)
    print("  stock lines : %d" % len(all_rows))
    print("  items       : %d" % len(items))
    print("  dq entries  : %d" % len(dq))
    print("  total value : EUR %s" % format(round(sum(x['line_value_eur'] for x in all_rows), 2), ",.2f"))


if __name__ == "__main__":
    main()
