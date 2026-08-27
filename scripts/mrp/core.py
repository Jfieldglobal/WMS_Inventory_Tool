"""Core for the Mission Material Requirements Plan build:
inventory loading, requirement-line factory, stock matching.

Inventory ground truth = output/WMS_master_data_prep_2026-08-25.xlsx (sheet 02),
itself built read-only from the two input/ exports. input/ is never touched.
"""
import os
import collections
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WMS_XLSX = os.path.join(ROOT, "output", "WMS_master_data_prep_2026-08-25.xlsx")

# ---- dropdown vocabularies (sheet 21_Lists) -------------------------------
H0, H1, H2, H5 = "Immediate (0-3m)", "Within 1 year", "Within 2-3 years", "Within 5 years"
HORIZONS = [H0, H1, H2, H5]
CR, HI, ME, LO = "Critical", "High", "Medium", "Low"
PRIORITIES = [CR, HI, ME, LO]
ITEM_TYPES = ["Asset", "Equipment", "Tool", "Spare part", "Consumable",
              "Construction material", "Chemical", "PPE", "Service/Contract"]
ACTIVITIES = ["Base support", "TB", "PHC", "Mobile clinic", "Pediatric", "Maternity", "Multiple"]
DEPTS = ["Logistics", "Supply", "Medical", "Biomed", "Pharmacy", "ICT", "HR", "Finance", "Coordination"]
VALIDATORS = ["Log Manager", "TechLog/Energy referent", "WASH referent", "Fleet referent",
              "ICT/Radio referent", "Medical referent (PMR)", "Biomed referent",
              "Pharmacy referent", "Project Coordinator", "HQ Supply"]
TECH = "Technical validation required"
MED = "Medical/Biomed validation required"
REG = "Regulatory validation required"
NOTREQ = "Not required"
VSTATUS = [NOTREQ, TECH, MED, REG, "Validated"]
CONF_SRC = "Confirmed from source"
CALC = "Calculated"
ASSUM = "Planning assumption"
TBC = "To be confirmed"
SSTATUS = [CONF_SRC, CALC, ASSUM, TBC]
CONFIDENCE = ["High", "Medium", "Low"]
YESNO = ["Yes", "No"]
CONSUM = ["Consumable", "Reusable", "Mixed"]
PROC = ["International (MSF supply)", "Regional", "Local purchase", "TBC"]
STORAGE = ["Ambient", "Dry/ventilated", "Heated (frost-free)", "Cold chain 2-8C",
           "Flammable store", "Chemical store", "Secure/controlled"]
UOMS = ["PCE", "SET", "KIT", "PAIR", "L", "M", "KG", "ROLL", "BOX"]

WS_NAMES = {
    "A": "A. Energy & Generators",
    "B": "B. Solar & Backup Power",
    "C": "C. Electrical Installation",
    "D": "D. Winterisation",
    "E": "E. WASH",
    "F": "F. Waste Management",
    "G": "G. IPC",
    "H": "H. Vector Control",
    "I": "I. Fleet & Workshop",
    "J": "J. Tools & Construction",
    "K": "K. Office & Accommodation",
    "L": "L. Medical Activity Support",
    "M": "M. Safety & Emergency",
}

# ---- inventory ------------------------------------------------------------
def load_inventory():
    """Return list of stock-line dicts from the WMS prep workbook (read-only)."""
    wb = openpyxl.load_workbook(WMS_XLSX, read_only=True)
    ws = wb["02_Stock_On_Hand"]
    hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
    ix = {h.split("\n")[0]: i for i, h in enumerate(hdr)}
    inv = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        inv.append({
            "wh": r[ix["Warehouse"]],
            "code": r[ix["Item Code"]],
            "desc": r[ix["Description"]],
            "qty": r[ix["Quantity"]],
            "val": r[ix["Line Value"]],
            "srow": r[ix["Src Row"]],
            "sfile": r[ix["Source File"]],
        })
    wb.close()
    return inv

INV = load_inventory()
_CONSUMED = set()          # inventory codes already assigned to a requirement line
MATCH_WARNINGS = []


def match_stock(spec):
    """spec: list of 'CODE' (exact), 'PFX*' (prefix), '~TEXT' (description contains),
    '!CODE' (exclude exact code from this spec's matches).
    Each inventory code is assigned to at most one requirement line (first wins).
    Returns (ex_qty LOG, grey_qty GREY, files, row_summary, matched_codes)."""
    if not spec:
        return 0, 0, "", "", []
    excludes = {s[1:] for s in spec if s.startswith("!")}
    spec = [s for s in spec if not s.startswith("!")]
    hits = []
    for x in INV:
        code, desc = x["code"], x["desc"].upper()
        if code in excludes:
            continue
        for s in spec:
            if s.startswith("~"):
                ok = s[1:].upper() in desc
            elif s.endswith("*"):
                ok = code.startswith(s[:-1])
            else:
                ok = code == s
            if ok:
                hits.append(x)
                break
    fresh, dupes = [], set()
    for x in hits:
        if x["code"] in _CONSUMED:
            dupes.add(x["code"])
        else:
            fresh.append(x)
    for x in fresh:
        _CONSUMED.add(x["code"])
    if dupes:
        MATCH_WARNINGS.append("spec %s skipped already-assigned codes: %s"
                              % (spec, sorted(dupes)[:6]))
    ex = sum(x["qty"] for x in fresh if x["wh"] == "LOG")
    grey = sum(x["qty"] for x in fresh if x["wh"] == "GREY")
    files = " | ".join(sorted({x["sfile"] for x in fresh}))
    rows = sorted(x["srow"] for x in fresh)
    if not rows:
        rtxt = ""
    elif len(rows) <= 6:
        rtxt = ",".join(map(str, rows))
    else:
        rtxt = "%d rows (%d-%d)" % (len(rows), rows[0], rows[-1])
    return ex, grey, files, rtxt, sorted({x["code"] for x in fresh})


# ---- requirement-line factory ---------------------------------------------
LINES = []
_COUNTER = collections.Counter()


def R(ws, sub, desc, spec="", itype="Equipment", uom="PCE",
      req11=None, req50=None, match=None, unus=0, cont=0,
      horizon=H1, prio=ME, activity="Base support",
      tb="No", phc="No", mob="No", ped="No", mat="No", winter="No",
      consum="Reusable", cycle="", lead="", proc="TBC",
      storage="Dry/ventilated", hazmat="No", transport="",
      dept="Logistics", validator="Log Manager", vstatus=TECH,
      sstatus=ASSUM, basis="", assum="", conf="Medium", comments="", code=None):
    """Add one requirement line. `match` pulls existing/grey qty from inventory.
    `code` defaults to the first matched code, else blank (=Code required)."""
    _COUNTER[ws] += 1
    rid = "%s-%03d" % (ws, _COUNTER[ws])
    ex, grey, files, rows, codes = match_stock(match)
    if code is None:
        code = codes[0] if len(codes) == 1 else ("" if not codes else "(multiple - see basis)")
    imm = max(0, (req11 or 0) - ex)
    fut = max(0, (req50 or 0) - ex)
    LINES.append({
        "id": rid, "ws": ws, "wsname": WS_NAMES[ws], "sub": sub,
        "code": code, "desc": desc, "spec": spec, "itype": itype, "uom": uom,
        "req11": req11, "req50": req50, "ex": ex, "grey": grey, "unus": unus,
        "imm": imm, "fut": fut, "cont": cont, "final": max(imm, fut) + cont,
        "horizon": horizon, "prio": prio, "activity": activity,
        "tb": tb, "phc": phc, "mob": mob, "ped": ped, "mat": mat,
        "winter": winter, "consum": consum, "cycle": cycle, "lead": lead,
        "proc": proc, "storage": storage, "hazmat": hazmat, "transport": transport,
        "dept": dept, "validator": validator, "vstatus": vstatus, "sstatus": sstatus,
        "srcfile": files, "srcsheet": "Export Inv. Level" if files else "",
        "srcrow": rows, "basis": basis, "assum": assum, "conf": conf,
        "comments": (comments + (" Grey stock pending physical inspection - not counted as usable."
                                 if grey and "Grey stock" not in comments else "")).strip(),
        "codes": codes,
    })
    return LINES[-1]


def unmatched_inventory():
    """Inventory lines whose code was never assigned to any requirement."""
    return [x for x in INV if x["code"] not in _CONSUMED]
