"""Sheets 01, 18, 20 + workbook finalisation (sheet ordering is set in build)."""
import datetime as dt

from .core import (LINES, WS_NAMES, HORIZONS, PRIORITIES, H0, CR, HI, MED, TECH, REG, TBC)
from .render import COLS

MASTER = "Master"


def exec_summary(wb, F):
    ws = wb.add_worksheet("01_Executive_Summary")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 2)
    ws.set_column(1, 1, 52)
    ws.set_column(2, 4, 14)
    ws.set_column(5, 5, 64)
    r = 1
    ws.write(r, 1, "MSF Mission Material Requirements Plan", F["title"]); r += 1
    ws.write(r, 1, "GBAO / Dushanbe (TJ_DUSH_OCA) - needs assessment and phased "
                   "procurement plan. Built %s from the 2026-08-25 stock snapshot. "
                   "KPI cells are live formulas over the Master table."
             % dt.date.today().isoformat(), F["note"]); r += 2

    def kpi(label, formula_or_val, note=""):
        nonlocal r
        ws.write(r, 1, label, F["kpi_l"])
        if isinstance(formula_or_val, str) and formula_or_val.startswith("="):
            ws.write_formula(r, 2, formula_or_val, F["kpi_n"])
        else:
            ws.write(r, 2, formula_or_val, F["kpi_n"])
        ws.write(r, 5, note, F["note"])
        r += 1

    ws.write(r, 1, "Mission parameters", F["h2"]); r += 1
    kpi("Current team", 11, "PC, LogMgr, HRMgr, FinMgr, PMR, 3 drivers, 3 cleaner/cooks.")
    kpi("Future planning capacity", 50, "Interpretation A6 - includes patient-facing growth. Confirm.")
    kpi("Winter design temperature (C)", -25, "Below -20 C stated; -25 C used for specs (A4).")
    r += 1

    ws.write(r, 1, "Plan size and status (live formulas)", F["h2"]); r += 1
    kpi("Total proposed line items", "=ROWS(%s[Requirement ID])" % MASTER)
    kpi("Immediate (0-3m) CRITICAL lines",
        '=COUNTIFS(%s[Implementation Horizon],"%s",%s[Operational Priority],"%s")'
        % (MASTER, H0, MASTER, CR), "Procure before winter / before operation.")
    kpi("Immediate (0-3m) HIGH lines",
        '=COUNTIFS(%s[Implementation Horizon],"%s",%s[Operational Priority],"%s")'
        % (MASTER, H0, MASTER, HI))
    kpi("Lines requiring technical validation",
        '=COUNTIF(%s[Validation Status],"%s")' % (MASTER, TECH))
    kpi("Lines requiring Medical/Biomed validation",
        '=COUNTIF(%s[Validation Status],"%s")' % (MASTER, MED),
        "Every workstream-L line plus medical items elsewhere.")
    kpi("Lines requiring regulatory validation",
        '=COUNTIF(%s[Validation Status],"%s")' % (MASTER, REG),
        "Radio licences, insecticides, incinerator emissions, internet licensing.")
    kpi("Winter-critical lines", '=COUNTIF(%s[Winter Critical],"Yes")' % MASTER)
    kpi("Hazardous-material lines", '=COUNTIF(%s[Hazardous Material],"Yes")' % MASTER,
        "Fuel, oils, chemicals, batteries, pressurised, chlorine - special storage/transport.")
    kpi("Lines with any confirmed usable stock",
        "=SUMPRODUCT((%s[Existing Confirmed Usable Quantity]>0)*1)" % MASTER)
    kpi("Lines with Grey stock only (usability TBC)",
        "=SUMPRODUCT((%s[Grey Stock Quantity]>0)*(%s[Existing Confirmed Usable Quantity]=0))"
        % (MASTER, MASTER))
    kpi("Quantified lines fully covered by existing stock",
        "=SUMPRODUCT((%s[Current Team Requirement (11 staff)]>0)*(%s[Immediate Shortage]=0))"
        % (MASTER, MASTER), "Existing stock coverage where calculable (11-staff need).")
    kpi("Lines with an immediate shortage",
        "=SUMPRODUCT((%s[Immediate Shortage]>0)*1)" % MASTER)
    kpi("Lines with a future (50-staff) shortage",
        "=SUMPRODUCT((%s[Future Shortage]>0)*1)" % MASTER)
    r += 1

    ws.write(r, 1, "Gap by workstream (live)", F["h2"]); r += 1
    for c, h in enumerate(["Workstream", "Lines", "Imm. shortage", "Future shortage"]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for wskey in sorted(WS_NAMES):
        nm = WS_NAMES[wskey]
        ws.write(r, 1, nm, F["kpi_l"])
        ws.write_formula(r, 2, '=COUNTIF(%s[Workstream],"%s")' % (MASTER, nm), F["kpi_n"])
        ws.write_formula(r, 3, '=SUMPRODUCT((%s[Workstream]="%s")*(%s[Immediate Shortage]>0))'
                         % (MASTER, nm, MASTER), F["kpi_n"])
        ws.write_formula(r, 4, '=SUMPRODUCT((%s[Workstream]="%s")*(%s[Future Shortage]>0))'
                         % (MASTER, nm, MASTER), F["kpi_n"])
        r += 1
    r += 1

    ws.write(r, 1, "Gap by implementation horizon / by priority (live)", F["h2"]); r += 1
    for c, h in enumerate(["Horizon", "Lines", "Shortage lines", ""]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for hz in HORIZONS:
        ws.write(r, 1, hz, F["kpi_l"])
        ws.write_formula(r, 2, '=COUNTIF(%s[Implementation Horizon],"%s")' % (MASTER, hz), F["kpi_n"])
        ws.write_formula(r, 3, '=SUMPRODUCT((%s[Implementation Horizon]="%s")*(%s[Immediate Shortage]+%s[Future Shortage]>0))'
                         % (MASTER, hz, MASTER, MASTER), F["kpi_n"])
        r += 1
    for pr in PRIORITIES:
        ws.write(r, 1, "Priority: " + pr, F["kpi_l"])
        ws.write_formula(r, 2, '=COUNTIF(%s[Operational Priority],"%s")' % (MASTER, pr), F["kpi_n"])
        ws.write_formula(r, 3, '=SUMPRODUCT((%s[Operational Priority]="%s")*(%s[Immediate Shortage]+%s[Future Shortage]>0))'
                         % (MASTER, pr, MASTER, MASTER), F["kpi_n"])
        r += 1
    r += 1

    ws.write(r, 1, "Top 20 immediate shortages (Critical first; static snapshot)", F["h2"]); r += 1
    top = [x for x in LINES if x["horizon"] == H0 and x["imm"] > 0]
    top.sort(key=lambda x: (PRIORITIES.index(x["prio"]), -x["imm"]))
    for c, h in enumerate(["ID", "Item", "Shortage", "Priority", "", "Basis"]):
        if h:
            ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for x in top[:20]:
        ws.write(r, 1, x["id"] + "  " + x["desc"][:70], F["kpi_t"])
        ws.write(r, 2, x["imm"], F["kpi_n"])
        ws.write(r, 3, x["prio"], F["crit"] if x["prio"] == CR else F["high"])
        ws.write(r, 5, x["basis"][:160], F["note"])
        r += 1
    r += 1

    ws.write(r, 1, "Major information gaps", F["h2"]); r += 1
    for t in [
        "No asset register: installed generators, vehicles, heaters and furniture are invisible to the stock files (SDMO spares + EUR 24.5k of Land Cruiser parts prove such assets exist).",
        "Fleet composition unconfirmed - blocks oil/fluid/parts specifications (I lines carry per-model validation fields).",
        "Premises survey missing: building count, areas, heating type, electrical state drive C/D/E/K quantities.",
        "No consumption history (snapshot data only) - replenishment quantities are planning assumptions.",
        "Grey Stock (EUR 281k) condition/ownership/release process unknown - never counted as usable here.",
        "76% of stock lines have no batch/expiry; 34 Grey drug lines expire within 180 days of the snapshot.",
        "TB project scale (beds, ambulatory, on-site lab?) undefined - workstream L is placeholder-level.",
    ]:
        ws.write(r, 1, "- " + t, F["note"]); r += 1
    r += 1
    ws.write(r, 1, "Decisions required from coordination", F["h2"]); r += 1
    for t in [
        "Approve winter-critical Immediate lines for procurement before the heating season (heaters, PPE, fire/CO safety, fuel storage).",
        "Commission premises electrical + winterisation survey (C-001/D-003 trigger).",
        "Confirm fleet + generator asset list (unblocks I and A workstreams).",
        "Decide Grey Stock inspection/release process with the medical team.",
        "Confirm whether the 15 kVA 60 Hz generator (A-002) is usable or should be re-exported.",
        "Confirm 50-person growth profile (offices vs medical facilities) - drives K and L scaling.",
        "Nominate validators per 19_Validation_Required and set a validation deadline.",
    ]:
        ws.write(r, 1, "- " + t, F["note"]); r += 1
    return ws


def assumptions(wb, F):
    ws = wb.add_worksheet("18_Assumptions")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 2); ws.set_column(1, 1, 14); ws.set_column(2, 2, 70)
    ws.set_column(3, 3, 46)
    r = 1
    ws.write(r, 1, "Assumption Register & Global Parameters", F["title"]); r += 2
    ws.write(r, 1, "Global planning parameters (edit here; quantities in the master cite them)", F["h2"]); r += 1
    for c, h in enumerate(["Ref", "Parameter", "Value / note"]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for ref, p, v in [
        ("P1", "Staff now / future", "11 / 50 (given)"),
        ("P2", "Premises now / at 50 staff", "2 / 5 buildings (assumption A1)"),
        ("P3", "Vehicles now / at 50 staff", "3 / 8 (assumption A2)"),
        ("P4", "Generators now / at 50 staff", "2 / 4 (assumption A3)"),
        ("P5", "Winter design temperature", "-25 C (assumption A4)"),
        ("P6", "Fuel autonomy target", "2 weeks (planning rule)"),
        ("P7", "Sizing spare on PPE/clothing", "+10% (planning rule)"),
    ]:
        ws.write(r, 1, ref, F["kpi_l"]); ws.write(r, 2, p, F["kpi_t"])
        ws.write(r, 3, v, F["fill"]); r += 1
    r += 1
    ws.write(r, 1, "Key assumptions (from the approved pre-build analysis)", F["h2"]); r += 1
    for c, h in enumerate(["Ref", "Assumption", "Basis / consequence if wrong"]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for ref, a, b in [
        ("A1", "2 premises now (office + accommodation); 4-6 buildings at 50 staff",
         "Stated rented office + accommodation; growth extrapolated. Drives C/D/E/K per-building lines."),
        ("A2", "Vehicle fleet >= 3 Land Cruiser-class",
         "3 drivers employed; HZJ78/79 parts dominate stock. If wrong, workstream I respecifies."),
        ("A3", "At least 1 installed SDMO generator besides the boxed 6 kVA",
         "T6/T9/T16 spare parts exist in stock. If wrong, A-001 becomes 2 new purchases."),
        ("A4", "Winter design temperature -25 C",
         "User states below -20 C; margin added. Equipment specs follow it."),
        ("A5", "TB opens in horizon 1; PHC + mobile clinic in horizon 2; ped/maternity in horizon 3+",
         "User priority order; no dates given. Horizons shift with medical planning."),
        ("A6", "50-person capacity includes patient-facing facilities, not 50 office staff",
         "Interpretation - to confirm. Changes K (office/accommodation) vs L (facility) split."),
        ("A7", "Grey stock is physically present and inspectable at Dushanbe",
         "Same DB instance; to confirm. If not, all Grey coverage lines lapse."),
    ]:
        ws.write(r, 1, ref, F["kpi_l"]); ws.write(r, 2, a, F["kpi_t"])
        ws.write(r, 3, b, F["note"]); r += 1
    r += 1
    ws.write(r, 1, "Method rules applied to every line", F["h2"]); r += 1
    for t in [
        "Grey Stock is never counted as usable (rule 14) - it appears in its own column with validation required.",
        "No MSF codes, prices or specifications were invented (rule 2). Blank code = 'Code required'.",
        "Every quantity carries its calculation basis (rule 6); assumptions are labelled (rules 3/5).",
        "Contingency only on critical items with the rule named - N+1, 2-week autonomy, +10% sizing (rule 15).",
        "Prices appear nowhere: source files price existing stock only; no procurement budget data exists (user rule).",
        "Shortage columns are live formulas: MAX(0, requirement - existing usable).",
        "Hazardous lines are flagged with storage + transport requirements (rule 16).",
    ]:
        ws.write(r, 1, "-", F["kpi_l"]); ws.write(r, 2, t, F["note"]); r += 1
    return ws


def traceability(wb, F):
    ws = wb.add_worksheet("20_Source_Traceability")
    ws.hide_gridlines(2)
    ws.set_column(0, 0, 2); ws.set_column(1, 1, 16); ws.set_column(2, 2, 58)
    ws.set_column(3, 3, 22); ws.set_column(4, 4, 44)
    r = 1
    ws.write(r, 1, "Source Traceability & Data Dictionary", F["title"]); r += 2
    ws.write(r, 1, "Source files (read-only, unmodified)", F["h2"]); r += 1
    for c, h in enumerate(["Role", "File", "SHA-256 (first 32)", "Content"]):
        ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for role, fn, sha, note in [
        ("Input", "input/LOG stock_inventory_location_view_2026_08_25_16_27.xlsx",
         "0147a18beba61b1a85d3bc8a001e6200", "LOG warehouse snapshot, 471 lines, EUR 87,037"),
        ("Input", "input/GREY stock_inventory_location_view_2026_08_25_16_28.xlsx",
         "124574fecb158f2e43c45e4567ae79c5", "Grey Stock snapshot, 494 lines, EUR 280,965"),
        ("Intermediate", "output/WMS_master_data_prep_2026-08-25.xlsx", "-",
         "Cleaned union (965 lines) used as matching ground truth"),
        ("Report", "reports/WMS_input_inspection_report.md / .html", "-",
         "Data-quality inspection underlying all source caveats"),
    ]:
        ws.write(r, 1, role, F["kpi_l"]); ws.write(r, 2, fn, F["kpi_t"])
        ws.write(r, 3, sha, F["kpi_t"]); ws.write(r, 4, note, F["note"]); r += 1
    r += 1
    ws.write(r, 1, "Requirement-to-stock matching", F["h2"]); r += 1
    ws.write(r, 1, "Each inventory item code is assigned to at most one requirement line "
                   "(no double counting). 'Source Row' on the master refers to rows of the "
                   "original export sheet 'Export Inv. Level'.", F["note"]); r += 2
    for c, h in enumerate(["Req ID", "Matched item codes", "", ""]):
        if h:
            ws.write(r, c + 1, h, F["hdr"])
    r += 1
    for x in LINES:
        if x["codes"]:
            ws.write(r, 1, x["id"], F["kpi_l"])
            ws.merge_range(r, 2, r, 4, ", ".join(x["codes"])[:250], F["kpi_t"])
            r += 1
    r += 1
    ws.write(r, 1, "Data dictionary (02_Master_Requirements columns)", F["h2"]); r += 1
    DD = {
        "Requirement ID": "Stable key <Workstream>-<nnn>. Do not renumber.",
        "Item Code": "MSF code from inventory only. Blank = Code required.",
        "Current Team Requirement (11 staff)": "Quantity needed for today's team/premises.",
        "Future Requirement (50 staff)": "Quantity at full 50-person capacity.",
        "Existing Confirmed Usable Quantity": "Matched LOG stock. Grey never counted (rule 14).",
        "Grey Stock Quantity": "Matched Grey stock - usability to be confirmed.",
        "Unusable or Unconfirmed Quantity": "Stock excluded from usable (e.g. 60 Hz generator).",
        "Immediate Shortage": "Formula MAX(0, Req11 - Existing).",
        "Future Shortage": "Formula MAX(0, Req50 - Existing).",
        "Contingency Quantity": "Only with a named rule in Calculation Basis.",
        "Final Proposed Quantity": "Formula MAX(shortages) + contingency = procurement proposal.",
        "Implementation Horizon": "Immediate (0-3m) / 1 y / 2-3 y / 5 y.",
        "Validation Status": "Blue = validation required before procurement.",
        "Source Status": "Confirmed from source / Calculated / Planning assumption / To be confirmed.",
        "Source File / Sheet / Row": "Traceability to the original export rows.",
        "Calculation Basis": "Justification for every quantity (rule 6).",
        "Confidence Level": "High = source-confirmed; Low = placeholder pending information.",
    }
    for k, v in DD.items():
        ws.write(r, 1, "", F["kpi_l"]); ws.write(r, 2, k, F["kpi_l"])
        ws.merge_range(r, 3, r, 4, v, F["note"]); r += 1
    return ws
