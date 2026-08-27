"""Render output/MSF_Mission_Material_Requirements_Plan.xlsx from core.LINES."""
import collections
import datetime as dt
import os

import xlsxwriter
from xlsxwriter.utility import xl_col_to_name

from .core import (ROOT, LINES, unmatched_inventory, MATCH_WARNINGS,
                   HORIZONS, PRIORITIES, ITEM_TYPES, ACTIVITIES, DEPTS, VALIDATORS,
                   VSTATUS, SSTATUS, CONFIDENCE, YESNO, CONSUM, PROC, STORAGE, UOMS,
                   WS_NAMES, H0, H1, H2, H5, CR, HI, ME, LO, TECH, MED, REG, TBC)

OUT = os.path.join(ROOT, "output", "MSF_Mission_Material_Requirements_Plan.xlsx")

RED, DGREY, MGREY, LGREY = "#D71920", "#3C3C3B", "#58595B", "#F2F2F2"

# (header, line-dict key, width, kind)  kind: t=text, w=wrapped text, n=number, f=formula
COLS = [
    ("Requirement ID", "id", 9.5, "t"), ("Workstream", "wsname", 21, "t"),
    ("Subcategory", "sub", 17, "t"), ("Item Code", "code", 15, "t"),
    ("Item Description", "desc", 46, "w"),
    ("Minimum Technical Specification", "spec", 22, "w"),
    ("Item Type", "itype", 13, "t"), ("Unit of Measure", "uom", 8, "t"),
    ("Current Team Requirement (11 staff)", "req11", 9, "n"),
    ("Future Requirement (50 staff)", "req50", 9, "n"),
    ("Existing Confirmed Usable Quantity", "ex", 9, "n"),
    ("Grey Stock Quantity", "grey", 8.5, "n"),
    ("Unusable or Unconfirmed Quantity", "unus", 9, "n"),
    ("Immediate Shortage", "imm", 9, "f"), ("Future Shortage", "fut", 9, "f"),
    ("Contingency Quantity", "cont", 9, "n"),
    ("Final Proposed Quantity", "final", 9.5, "f"),
    ("Implementation Horizon", "horizon", 15.5, "t"),
    ("Operational Priority", "prio", 10.5, "t"),
    ("Activity Supported", "activity", 12, "t"),
    ("TB Required", "tb", 6.5, "t"), ("PHC Required", "phc", 6.5, "t"),
    ("Mobile Clinic Required", "mob", 7, "t"), ("Pediatric Required", "ped", 7, "t"),
    ("Maternity Required", "mat", 7, "t"), ("Winter Critical", "winter", 7, "t"),
    ("Consumable or Reusable", "consum", 11, "t"),
    ("Expected Replacement Cycle", "cycle", 11, "t"),
    ("Estimated Lead Time", "lead", 11, "t"),
    ("Preferred Procurement Level", "proc", 17, "t"),
    ("Storage Requirement", "storage", 15, "t"),
    ("Hazardous Material", "hazmat", 7.5, "t"),
    ("Special Transport Requirement", "transport", 20, "w"),
    ("Responsible Department", "dept", 12, "t"), ("Validator", "validator", 18, "t"),
    ("Validation Status", "vstatus", 24, "t"), ("Source Status", "sstatus", 17, "t"),
    ("Source File", "srcfile", 26, "w"), ("Source Sheet", "srcsheet", 13, "t"),
    ("Source Row", "srcrow", 13, "t"), ("Calculation Basis", "basis", 55, "w"),
    ("Assumption", "assum", 34, "w"), ("Confidence Level", "conf", 9, "t"),
    ("Comments", "comments", 48, "w"),
]
KEY_COL = {k: i for i, (_h, k, _w, _k2) in enumerate(COLS)}
FORMULAS = {
    "imm": "=MAX(0,N([@[Current Team Requirement (11 staff)]])-N([@[Existing Confirmed Usable Quantity]]))",
    "fut": "=MAX(0,N([@[Future Requirement (50 staff)]])-N([@[Existing Confirmed Usable Quantity]]))",
    "final": "=MAX([@[Immediate Shortage]],[@[Future Shortage]])+N([@[Contingency Quantity]])",
}
DV_LISTS = {  # key -> named range
    "horizon": "HorizonList", "prio": "PriorityList", "itype": "ItemTypeList",
    "uom": "UomList", "activity": "ActivityList", "dept": "DeptList",
    "validator": "ValidatorList", "vstatus": "VStatusList", "sstatus": "SStatusList",
    "conf": "ConfList", "consum": "ConsumList", "proc": "ProcList",
    "storage": "StorageList",
    "tb": "YesNoList", "phc": "YesNoList", "mob": "YesNoList", "ped": "YesNoList",
    "mat": "YesNoList", "winter": "YesNoList", "hazmat": "YesNoList",
}
VIEW_KEYS = ["id", "wsname", "sub", "code", "desc", "itype", "uom", "req11", "req50",
             "ex", "grey", "imm", "fut", "cont", "final", "horizon", "prio",
             "vstatus", "basis", "comments"]

HDR_NOTES = {
    "Item Code": "Blank = no MSF code available yet ('Code required' in Comments). Codes shown come from the inventory files only.",
    "Existing Confirmed Usable Quantity": "Sum of matching LOG warehouse stock. Grey stock is NEVER counted here (rule 14).",
    "Grey Stock Quantity": "Matching Grey Stock quantity - usability pending inspection/medical validation. Not netted against shortages.",
    "Immediate Shortage": "Formula: MAX(0, Req11 - Existing usable). Recalculates when you edit.",
    "Future Shortage": "Formula: MAX(0, Req50 - Existing usable).",
    "Final Proposed Quantity": "Formula: MAX(Immediate, Future shortage) + Contingency.",
    "Contingency Quantity": "Only on critical items, with the rule named in Calculation Basis (rule 15).",
    "Source Status": "Confirmed from source / Calculated / Planning assumption / To be confirmed.",
    "Calculation Basis": "Every quantity must keep its justification here (rule 6).",
}


def _fmts(wb):
    def f(**kw):
        base = {"border": 1, "border_color": "#D9D9D9", "valign": "top"}
        base.update(kw)
        return wb.add_format(base)
    return {
        "title": wb.add_format({"bold": True, "font_size": 16, "font_color": RED}),
        "h2": wb.add_format({"bold": True, "font_size": 12, "font_color": RED,
                             "bottom": 2, "border_color": RED}),
        "note": wb.add_format({"font_color": MGREY, "italic": True, "text_wrap": True,
                               "valign": "top"}),
        "bold": wb.add_format({"bold": True}),
        "banner": wb.add_format({"bold": True, "font_color": "white", "bg_color": MGREY,
                                 "valign": "vcenter", "indent": 1}),
        "hdr": wb.add_format({"bold": True, "bg_color": DGREY, "font_color": "white",
                              "border": 1, "border_color": MGREY, "text_wrap": True,
                              "valign": "vcenter", "align": "center", "font_size": 9}),
        "t": f(font_size=9),
        "w": f(font_size=9, text_wrap=True),
        "n": f(font_size=9, num_format="#,##0"),
        "fml": f(font_size=9, num_format="#,##0", bg_color=LGREY, bold=True),
        "kpi_l": f(bold=True, bg_color=LGREY), "kpi_n": f(num_format="#,##0"),
        "kpi_t": f(),
        "crit": wb.add_format({"bg_color": "#C00000", "font_color": "white", "bold": True}),
        "high": wb.add_format({"bg_color": "#ED7D31", "font_color": "white", "bold": True}),
        "med": wb.add_format({"bg_color": "#FFD966"}),
        "low": wb.add_format({"bg_color": "#C6EFCE", "font_color": "#006100"}),
        "blue": wb.add_format({"bg_color": "#DDEBF7", "font_color": "#1F4E79"}),
        "greyf": wb.add_format({"bg_color": "#E7E6E6", "font_color": "#595959"}),
        "fill": f(bg_color="#FFF2CC", font_size=9),
    }


def _write_table(ws, F, cols, rows, name, start=0, formulas=None, hdr_notes=None):
    """Generic Excel-table writer. cols=(header,key,width,kind); rows=list of dicts."""
    nrows, ncols = len(rows), len(cols)
    ws.add_table(start, 0, start + max(nrows, 1), ncols - 1, {
        "name": name, "style": "Table Style Light 15",
        "columns": [{"header": h} for h, _k, _w, _kk in cols],
    })
    for c, (h, _k, w, _kk) in enumerate(cols):
        ws.set_column(c, c, w)
        ws.write(start, c, h, F["hdr"])
        if hdr_notes and h in hdr_notes:
            ws.write_comment(start, c, hdr_notes[h], {"x_scale": 2.2, "y_scale": 1.6})
    ws.set_row(start, 42)
    for r, rec in enumerate(rows, start + 1):
        for c, (_h, k, _w, kind) in enumerate(cols):
            if formulas and k in formulas:
                ws.write_formula(r, c, formulas[k], F["fml"], rec.get(k, 0))
                continue
            v = rec.get(k)
            fmt = F["n"] if kind in ("n",) else (F["w"] if kind == "w" else F["t"])
            if v is None or v == "":
                ws.write_blank(r, c, None, fmt)
            else:
                ws.write(r, c, v, fmt)
    return start + 1, start + max(nrows, 1)


def _prio_cf(ws, F, col, r1, r2):
    letter = xl_col_to_name(col)
    rng = "%s%d:%s%d" % (letter, r1 + 1, letter, r2 + 1)
    for val, fmt in ((CR, F["crit"]), (HI, F["high"]), (ME, F["med"]), (LO, F["low"])):
        ws.conditional_format(rng, {"type": "cell", "criteria": "==",
                                    "value": '"%s"' % val, "format": fmt})


def _vstatus_cf(ws, F, col, r1, r2):
    letter = xl_col_to_name(col)
    rng = "%s%d:%s%d" % (letter, r1 + 1, letter, r2 + 1)
    ws.conditional_format(rng, {"type": "text", "criteria": "containing",
                                "value": "validation required", "format": F["blue"]})


def _sstatus_cf(ws, F, col, r1, r2):
    letter = xl_col_to_name(col)
    rng = "%s%d:%s%d" % (letter, r1 + 1, letter, r2 + 1)
    ws.conditional_format(rng, {"type": "cell", "criteria": "==",
                                "value": '"%s"' % TBC, "format": F["greyf"]})


def render():
    wb = xlsxwriter.Workbook(OUT, {"constant_memory": False})
    F = _fmts(wb)

    # ---------------- 21_Lists first (named ranges used by validations) ------
    lists = [("Horizon", HORIZONS, "HorizonList"), ("Priority", PRIORITIES, "PriorityList"),
             ("Item Type", ITEM_TYPES, "ItemTypeList"), ("Activity", ACTIVITIES, "ActivityList"),
             ("Department", DEPTS, "DeptList"), ("Validator", VALIDATORS, "ValidatorList"),
             ("Validation Status", VSTATUS, "VStatusList"),
             ("Source Status", SSTATUS, "SStatusList"),
             ("Confidence", CONFIDENCE, "ConfList"), ("Yes/No", YESNO, "YesNoList"),
             ("Consumable/Reusable", CONSUM, "ConsumList"),
             ("Procurement Level", PROC, "ProcList"), ("Storage", STORAGE, "StorageList"),
             ("UoM", UOMS, "UomList")]
    wsl = wb.add_worksheet("21_Lists")
    wsl.hide_gridlines(2)
    wsl.write(0, 0, "Validation lists (dropdown sources). Extend lists here; "
                    "named ranges must be updated if rows are added.", F["note"])
    for c, (title, vals, rname) in enumerate(lists):
        wsl.set_column(c, c, 24)
        wsl.write(1, c, title, F["hdr"])
        for r, v in enumerate(vals, 2):
            wsl.write(r, c, v, F["t"])
        wb.define_name(rname, "='21_Lists'!$%s$3:$%s$%d"
                       % (xl_col_to_name(c), xl_col_to_name(c), 2 + len(vals)))

    # ---------------- 02_Master_Requirements --------------------------------
    ws = wb.add_worksheet("02_Master_Requirements")
    r1, r2 = _write_table(ws, F, COLS, LINES, "Master", formulas=FORMULAS,
                          hdr_notes=HDR_NOTES)
    ws.freeze_panes(1, 5)
    for key, rname in DV_LISTS.items():
        letter = xl_col_to_name(KEY_COL[key])
        ws.data_validation("%s2:%s1500" % (letter, letter),
                           {"validate": "list", "source": "=%s" % rname,
                            "ignore_blank": True, "error_type": "warning",
                            "error_message": "Pick from the list on 21_Lists (warning only)."})
    _prio_cf(ws, F, KEY_COL["prio"], 1, len(LINES))
    _vstatus_cf(ws, F, KEY_COL["vstatus"], 1, len(LINES))
    _sstatus_cf(ws, F, KEY_COL["sstatus"], 1, len(LINES))

    # ---------------- view sheets -------------------------------------------
    vcols = [c for c in COLS if c[1] in VIEW_KEYS]

    def view(sheet, rows, tname, extra_note=""):
        w = wb.add_worksheet(sheet)
        w.set_row(0, 20)
        w.merge_range(0, 0, 0, len(vcols) - 1,
                      "VIEW ONLY - static snapshot. Edit lines in 02_Master_Requirements. " + extra_note,
                      F["banner"])
        _write_table(w, F, vcols, rows, tname, start=1)
        w.freeze_panes(2, 2)
        pk = [i for i, c in enumerate(vcols) if c[1] == "prio"][0]
        vk = [i for i, c in enumerate(vcols) if c[1] == "vstatus"][0]
        _prio_cf(w, F, pk, 2, 1 + len(rows))
        _vstatus_cf(w, F, vk, 2, 1 + len(rows))
        return w

    view("03_Immediate_Needs", [x for x in LINES if x["horizon"] == H0], "Tbl03",
         "Horizon: Immediate (0-3m).")
    view("04_Within_1_Year", [x for x in LINES if x["horizon"] == H1], "Tbl04",
         "Horizon: Within 1 year.")
    view("05_Within_2-3_Years", [x for x in LINES if x["horizon"] == H2], "Tbl05",
         "Horizon: Within 2-3 years.")
    view("06_Within_5_Years", [x for x in LINES if x["horizon"] == H5], "Tbl06",
         "Horizon: Within 5 years.")

    # ---------------- 07_Inventory_Gap --------------------------------------
    ws7 = wb.add_worksheet("07_Inventory_Gap")
    ws7.hide_gridlines(2)
    ws7.set_column(0, 0, 2)
    ws7.set_column(1, 1, 30)
    ws7.set_column(2, 6, 13)
    ws7.write(1, 1, "Inventory Gap Analysis", F["title"])
    ws7.write(2, 1, "Static snapshot at build time - live figures are in 01_Executive_Summary "
                    "(formula-driven) and 02_Master_Requirements.", F["note"])
    r = 4
    ws7.write(r, 1, "Requirement lines with a shortage, by workstream and horizon", F["h2"]); r += 1
    hdrs = ["Workstream", "Lines", "Imm. shortage lines", "Future shortage lines",
            "Critical lines", "Grey-only coverage lines"]
    for c, h in enumerate(hdrs):
        ws7.write(r, c + 1, h, F["hdr"])
    r += 1
    for wskey in sorted(WS_NAMES):
        g = [x for x in LINES if x["ws"] == wskey]
        ws7.write(r, 1, WS_NAMES[wskey], F["kpi_l"])
        ws7.write(r, 2, len(g), F["kpi_n"])
        ws7.write(r, 3, sum(1 for x in g if x["imm"] > 0), F["kpi_n"])
        ws7.write(r, 4, sum(1 for x in g if x["fut"] > 0), F["kpi_n"])
        ws7.write(r, 5, sum(1 for x in g if x["prio"] == CR), F["kpi_n"])
        ws7.write(r, 6, sum(1 for x in g if x["grey"] > 0 and x["ex"] == 0), F["kpi_n"])
        r += 1
    r += 1
    ws7.write(r, 1, "All lines with an immediate or future shortage", F["h2"]); r += 1
    short = [x for x in LINES if x["imm"] > 0 or x["fut"] > 0]
    short.sort(key=lambda x: (PRIORITIES.index(x["prio"]), HORIZONS.index(x["horizon"]), x["id"]))
    _write_table(ws7, F, vcols, short, "Tbl07", start=r)
    pk = [i for i, c in enumerate(vcols) if c[1] == "prio"][0]
    _prio_cf(ws7, F, pk, r + 1, r + len(short))
    r += len(short) + 3
    ws7.write(r, 1, "Existing inventory NOT linked to any requirement line", F["h2"]); r += 1
    um = unmatched_inventory()
    ws7.write(r, 1, "%d stock lines unlinked (of 965). Grouped by code prefix:" % len(um),
              F["note"]); r += 1
    for c, h in enumerate(["Prefix", "Warehouse", "Lines", "Qty", "Value EUR", "Example"]):
        ws7.write(r, c + 1, h, F["hdr"])
    r += 1
    g = collections.defaultdict(lambda: [0, 0, 0.0, ""])
    for x in um:
        key = (x["code"][:4], x["wh"])
        a = g[key]
        a[0] += 1; a[1] += x["qty"]; a[2] += x["val"]
        a[3] = a[3] or x["desc"][:60]
    for (pfx, wh), a in sorted(g.items(), key=lambda kv: -kv[1][2]):
        ws7.write(r, 1, pfx, F["kpi_t"]); ws7.write(r, 2, wh, F["kpi_t"])
        ws7.write(r, 3, a[0], F["kpi_n"]); ws7.write(r, 4, a[1], F["kpi_n"])
        ws7.write(r, 5, round(a[2], 2), F["kpi_n"]); ws7.write(r, 6, a[3], F["kpi_t"])
        r += 1

    # ---------------- workstream sheets 08-17 -------------------------------
    view("08_Energy_Generator", [x for x in LINES if x["ws"] == "A"], "Tbl08",
         "Workstream A.")
    view("09_Solar_Electrical", [x for x in LINES if x["ws"] in "BC"], "Tbl09",
         "Workstreams B + C.")
    view("10_Winterisation", [x for x in LINES if x["ws"] == "D"], "Tbl10", "Workstream D.")
    view("11_WASH", [x for x in LINES if x["ws"] == "E"], "Tbl11", "Workstream E.")
    view("12_Waste_IPC_Vector", [x for x in LINES if x["ws"] in "FGH"], "Tbl12",
         "Workstreams F + G + H.")
    view("13_Fleet_Workshop", [x for x in LINES if x["ws"] == "I"], "Tbl13", "Workstream I.")
    view("14_Tools_Construction", [x for x in LINES if x["ws"] == "J"], "Tbl14",
         "Workstream J.")
    view("15_Office_Accommodation", [x for x in LINES if x["ws"] == "K"], "Tbl15",
         "Workstream K.")
    view("16_Medical_Biomed", [x for x in LINES if x["ws"] == "L"], "Tbl16",
         "Workstream L - every line requires Medical/Biomed validation.")
    view("17_Safety_Emergency", [x for x in LINES if x["ws"] == "M"], "Tbl17",
         "Workstream M.")

    # ---------------- 19_Validation_Required --------------------------------
    ws19 = wb.add_worksheet("19_Validation_Required")
    need = [x for x in LINES if x["vstatus"] not in ("Not required", "Validated")]
    need.sort(key=lambda x: (x["vstatus"], x["ws"], x["id"]))
    ws19.set_row(0, 20)
    vcols19 = vcols + [("Validated By (fill in)", "_vb", 16, "t"),
                       ("Validation Date (fill in)", "_vd", 13, "t"),
                       ("Validation Result (fill in)", "_vr", 22, "t")]
    ws19.merge_range(0, 0, 0, len(vcols19) - 1,
                     "VALIDATION REGISTER - technical/medical/regulatory sign-off. "
                     "Yellow columns are for the validators. Edit requirement data in "
                     "02_Master_Requirements.", F["banner"])
    _write_table(ws19, F, vcols19, need, "Tbl19", start=1)
    ws19.freeze_panes(2, 2)
    for r in range(2, 2 + len(need)):
        for c in range(len(vcols), len(vcols19)):
            ws19.write_blank(r, c, None, F["fill"])
    pk = [i for i, c in enumerate(vcols19) if c[1] == "prio"][0]
    _prio_cf(ws19, F, pk, 2, 1 + len(need))
    _vstatus_cf(ws19, F, [i for i, c in enumerate(vcols19) if c[1] == "vstatus"][0],
                2, 1 + len(need))

    return wb, F
