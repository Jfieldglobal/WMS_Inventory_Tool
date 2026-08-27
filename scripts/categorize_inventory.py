"""Read-only scan: group existing stock by code prefix + keyword, map to workstreams."""
import io, sys, collections, openpyxl

out = io.open(sys.argv[1] if len(sys.argv)>1 else "reports/inv_scan.txt", "w", encoding="utf-8")
def P(*a): print(*a, file=out)

wb = openpyxl.load_workbook("output/WMS_master_data_prep_2026-08-25.xlsx", read_only=True)
ws = wb["02_Stock_On_Hand"]
rows = []
hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
ix = {h.split("\n")[0]: i for i, h in enumerate(hdr)}
for r in ws.iter_rows(min_row=2, values_only=True):
    rows.append({
        "wh": r[ix["Warehouse"]], "code": r[ix["Item Code"]], "desc": r[ix["Description"]],
        "qty": r[ix["Quantity"]], "val": r[ix["Line Value"]],
    })
P("total lines:", len(rows))

# ---- prefix groups (4-char) per warehouse
P("\n===== PREFIX GROUPS =====")
for wh in ("LOG", "GREY"):
    P("\n--- %s ---" % wh)
    g = collections.defaultdict(lambda: [0,0,0.0,[]])
    for x in rows:
        if x["wh"] != wh: continue
        p = x["code"][:4]
        a = g[p]; a[0]+=1; a[1]+=x["qty"]; a[2]+=x["val"]
        if len(a[3])<3: a[3].append(x["desc"][:55])
    for p in sorted(g, key=lambda k:-g[k][2]):
        a=g[p]
        P("%-6s lines=%3d qty=%8d val=%10.2f | %s" % (p,a[0],a[1],a[2]," ;; ".join(a[3])))

# ---- keyword scan mapped to workstreams
KW = {
 "A Energy/Generator": ["GENERATOR","GENER.","ATS ","AVR","ENGINE OIL","COOLANT","FUEL","JERRYCAN","FILTER, OIL","FILTER, FUEL","FILTER, AIR","SPARK"],
 "B Solar/Backup": ["SOLAR","PHOTOVOLT","INVERTER","CHARGE","BATTERY","MPPT","REGULATOR"],
 "C Electrical": ["CABLE","BREAKER","SOCKET","PLUG","LAMP","BULB","LIGHT","MULTIMETER","CLAMP","EARTH","FUSE","EXTENSION","TORCH","VOLTAGE","TRANSFORMER","STABILIZ","UPS","COMMONING","FERRULE","WIRE"],
 "D Winterisation": ["HEATER","HEATING","STOVE","INSULAT","BLANKET","SLEEPING BAG","MATTRESS","ANTIFREEZE","SNOW","THERMOMETER","THERMO"],
 "E WASH": ["WATER","PUMP","TANK","TAP","CHLORI","DPD","PH ","POOL TESTER","MEMBRANE FILTER","HOSE","PIPE","PLUMB","TOILET","SHOWER","SOAP","BUCKET","HYGIENE","BLADDER"],
 "F Waste": ["WASTE","SHARPS","INCINERAT","BIN ","BAG, PLASTIC","SAFETY BOX","ASH"],
 "G IPC/Cleaning": ["DISINFECT","DETERGENT","CHLORINE","ALCOHOL","GLOVES, CLEANING","MOP","BROOM","LAUNDRY","APRON","SPRAYER"],
 "H Vector control": ["MOSQUITO","NET,","INSECTICID","REPELLENT","RODENT","RAT ","TRAP"],
 "I Fleet/Workshop": ["LAND CRUISER","VEHICLE","TYRE","TIRE","JACK","WRENCH","SPANNER","GREASE","BRAKE","TOW","RECOVERY","WINCH","CAR ","MECHANIC","GARAGE"],
 "J Tools/Construction": ["TOOL","DRILL","SAW","HAMMER","SCREW","NAIL","LADDER","WELD","GRINDER","TAPE MEASURE","CHISEL","PLIER","SHOVEL","PICKAXE","WHEELBARROW","PADLOCK","ROPE","TARPAULIN","PLASTIC SHEETING","TIMBER","CEMENT"],
 "K Office/Accom/ICT": ["COMPUTER","LAPTOP","PRINTER","PHONE","ETHERNET","ROUTER","WIFI","ACCESS POINT","SATELLITE","VHF","HF ","CODAN","ANTENNA","RADIO","OFFICE","DESK","CHAIR","SAFE","STATIONERY","KITCHEN","FRIDGE","FREEZER","STARLINK","PROJECTOR","BACKPACK","MEGAPHONE","WHITEBOARD"],
 "M Safety/Fire": ["EXTINGUISH","SMOKE","FIRE","FIRST AID","CO ALARM","CARBON MONOX","EMERGENCY","HELMET","GOGGLES","HARNESS","EAR ","MASK","BOOTS","HI-VIS","VEST","SIGNAG"],
 "L/Med ColdChain": ["COLD CHAIN","ICEPACK","ICE PACK","COOL BOX","VACCINE CARRIER","FREEZE TAG","LOG TAG","TEMPERATURE INDICATOR","REFRIGERAT"],
 "L/Med Oxygen": ["OXYGEN","CONCENTRAT","FLOWMETER","CYLINDER"],
}
P("\n===== KEYWORD SCAN (workstream hits) =====")
for wsname, kws in KW.items():
    hits = []
    for x in rows:
        d = x["desc"].upper()
        if any(k in d for k in kws): hits.append(x)
    P("\n### %s : %d lines, qty=%d, val=%.2f" % (wsname, len(hits), sum(h["qty"] for h in hits), sum(h["val"] for h in hits)))
    for h in sorted(hits, key=lambda z: -z["val"])[:14]:
        P("   [%s] %-15s q=%-7d v=%9.2f %s" % (h["wh"], h["code"], h["qty"], h["val"], h["desc"][:58]))
out.close()
print("written")
