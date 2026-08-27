"""Requirement lines, workstreams G-M."""
from .core import (R, H0, H1, H2, H5, CR, HI, ME, LO, TECH, MED, REG, NOTREQ,
                   CONF_SRC, CALC, ASSUM, TBC)

INTL = "International (MSF supply)"
LOCAL = "Local purchase"


def build():
    # ================= G. IPC =================
    R("G", "Environmental IPC", "UVC germicidal fixtures + lamps (TB airborne IPC)",
      itype="Equipment", match=["EHOEGLIG25-", "EHOEGLIG30900", "EHOEGLIG55-"],
      horizon=H1, prio=HI, tb="Yes", activity="TB",
      dept="Medical", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="373 fixtures/lamps in Grey stock - a deliberate TB-IPC package. Deployment count follows TB facility design.",
      comments="Medical/Biomed validation required. UV output verification before use (G-002).")
    R("G", "Environmental IPC", "UV radiometer 254 nm (UVC output check)",
      itype="Equipment", match=["EHOEGLIGE1-"], horizon=H1, prio=ME, tb="Yes", activity="TB",
      dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="1 in Grey stock.", comments="Medical/Biomed validation required.")
    R("G", "Hand hygiene", "Alcohol-based hand rub (ABHR), bottles",
      itype="Consumable", match=["DEXTALCO5S-", "DEXTALCO1G-"], horizon=H0, prio=HI,
      activity="Multiple", tb="Yes", phc="Yes", consum="Consumable",
      dept="Medical", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      hazmat="Yes", storage="Flammable store",
      basis="351 bottles in Grey stock. Consumption-driven once clinical activity starts - pharmacy to quantify.",
      comments="Medical/Biomed validation required. Flammable - segregated storage.")
    R("G", "Hand hygiene", "Alcohol 70% wipes, sachets",
      itype="Consumable", match=["SDISALCI7W-"], horizon=H1, prio=ME, activity="Multiple",
      consum="Consumable", dept="Medical", validator="Pharmacy referent", vstatus=MED,
      sstatus=CONF_SRC, basis="7988 sachets in Grey stock.",
      comments="Medical/Biomed validation required.")
    R("G", "Surface disinfection", "Detergent/disinfectant for medical devices, 5 l",
      itype="Chemical", match=["SDISMDQA1T5"], horizon=H1, prio=ME, activity="Multiple",
      consum="Consumable", storage="Chemical store", hazmat="Yes",
      dept="Medical", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      basis="21 tins in Grey stock.", comments="Medical/Biomed validation required.")
    R("G", "Surface disinfection", "Chlorine tablets NaDCC for IPC solutions",
      itype="Chemical", uom="BOX", req11=5, req50=20, horizon=H0, prio=HI,
      activity="Multiple", tb="Yes", phc="Yes", consum="Consumable",
      storage="Chemical store", hazmat="Yes", dept="Medical",
      validator="Pharmacy referent", vstatus=MED, proc=INTL,
      basis="0.1%/0.5% solution prep - none in stock (HTH E-003 is for water treatment).",
      comments="Code required. Medical/Biomed validation required.")
    R("G", "Cleaning", "Colour-coded cleaning set (mops, buckets, cloths) per zone",
      itype="Equipment", uom="SET", req11=4, req50=12, match=["PHYG*"],
      horizon=H0, prio=ME, consum="Mixed", validator="WASH referent", proc=LOCAL,
      basis="2 zones per premises; partial stock (brushes, gloves, bins ~65 pcs LOG).",
      comments="Code required for complete sets.")
    R("G", "Laundry", "Washing machine, semi-industrial + drying racks",
      itype="Equipment", req11=1, req50=3, horizon=H1, prio=HI, tb="Yes",
      validator="Log Manager", proc=LOCAL,
      basis="1 for accommodation/office linen now; +2 with clinical linen at TB/PHC (IPC laundering).",
      comments="Code required.")
    R("G", "PPE", "Apron protection PVC reusable / plastic disposable",
      itype="PPE", match=["ELINAPRP1P-", "ELINAPRP2P-"], horizon=H1, prio=ME,
      activity="Multiple", consum="Mixed", dept="Medical",
      validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="3550 aprons in Grey stock.", comments="Medical/Biomed validation required.")
    R("G", "PPE", "Procedure masks type IIR",
      itype="PPE", match=["ELINMASS5--"], horizon=H1, prio=ME, activity="Multiple",
      consum="Consumable", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      sstatus=CONF_SRC, basis="7045 masks in Grey stock.",
      comments="Medical/Biomed validation required.")
    R("G", "PPE", "FFP2/N95 respirators + fit-test kit (TB airborne precaution)",
      itype="PPE", uom="BOX", req50=None, horizon=H1, prio=CR, tb="Yes", activity="TB",
      consum="Consumable", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      proc=INTL,
      basis="NONE in stock - critical TB IPC gap. Surgical IIR masks do not protect staff against TB. Quantity per TB staffing plan.",
      comments="Code required. Medical/Biomed validation required. Flag to medical team immediately.")
    R("G", "PPE", "Face splash shields, reusable",
      itype="PPE", match=["ELINFSSHR01", "~FACE SHIELD"], horizon=H1, prio=LO,
      activity="Multiple", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      sstatus=CONF_SRC, basis="396 in Grey stock (150 ELIN + 246 PSAF).",
      comments="Medical/Biomed validation required.")
    R("G", "Training", "Hand-hygiene training box (UV) + control solution",
      itype="Equipment", match=["ETMEHADC1--", "~SOLUTION, CONTROL HAND HYGIENE"],
      horizon=H1, prio=LO, activity="Multiple", dept="Medical",
      validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="3 boxes + solution in Grey stock.", comments="Medical/Biomed validation required.")
    R("G", "Sterilization support", "Autoclave 24 l + sterilization drums",
      itype="Equipment", match=["ESTE*"], horizon=H1, prio=HI, tb="Yes", phc="Yes",
      activity="Multiple", dept="Biomed", validator="Biomed referent", vstatus=MED,
      sstatus=CONF_SRC,
      basis="1 autoclave (All American 24 l, w/o burner) + drums in Grey stock. Needs heat source + validation before service.",
      comments="Medical/Biomed validation required. Burner/hotplate to procure - code required.")

    # ================= H. VECTOR CONTROL =================
    R("H", "Bed nets", "Mosquito net LLIN, 1 person",
      itype="Equipment", req11=15, req50=60, match=["CWATBEDN1--"], horizon=H1, prio=ME,
      validator="WASH referent", proc=INTL, sstatus=CALC,
      basis="1 per bed incl. guests; 3 confirmed in LOG stock. Note: GBAO altitude = low mosquito pressure; confirm local vector profile before bulk order.",
      conf="Low")
    R("H", "Screening", "Window/door insect screening mesh + fixing",
      itype="Construction material", uom="ROLL", req11=2, req50=6, horizon=H1, prio=LO,
      validator="Log Manager", proc=LOCAL, basis="~10 openings per premises.",
      comments="Code required.")
    R("H", "Application", "Insecticide sprayer 10 l (Hudson X-pert)",
      itype="Equipment", req11=2, req50=3, match=["CWATSPRAHX-"], horizon=H1, prio=ME,
      validator="WASH referent", sstatus=CONF_SRC, conf="High",
      basis="1 confirmed in LOG stock; +1 so disinfection (G) and vector use do not share a sprayer.",
      comments="Code required for second unit.")
    R("H", "Chemicals", "Insecticide, WHO-approved (placeholder)",
      itype="Chemical", horizon=H1, prio=ME, hazmat="Yes", storage="Chemical store",
      transport="Pesticide class - segregate", consum="Consumable",
      validator="WASH referent", vstatus=REG, proc=INTL,
      basis="Product + quantity only after vector assessment and national registration check.",
      conf="Low", comments="Code required. Regulatory validation required - do not procure before approval.")
    R("H", "Rodent control", "Rodent traps, professional",
      itype="Equipment", req11=6, req50=15, match=["CWATZTJ0018"], horizon=H0, prio=ME,
      validator="WASH referent", sstatus=CALC,
      basis="Food store + kitchen + waste zone coverage; 1 confirmed in LOG stock.",
      comments="Code required for balance. Prefer traps over rodenticide (see H-006).")
    R("H", "Rodent control", "Rodenticide (placeholder - only if traps insufficient)",
      itype="Chemical", horizon=H1, prio=LO, hazmat="Yes", storage="Chemical store",
      consum="Consumable", validator="WASH referent", vstatus=REG,
      basis="Escalation option only; national registration + safe-use protocol first.",
      conf="Low", comments="Code required. Regulatory validation required.")
    R("H", "Environmental", "Drainage/standing-water elimination tools (see E-012, J tools)",
      itype="Tool", uom="SET", req11=0, req50=0, horizon=H2, prio=LO,
      vstatus=NOTREQ, basis="Covered by WASH drainage + tool lines; tracking cross-reference only.")
    R("H", "PPE", "Spraying PPE set (respirator, coverall, gloves, goggles)",
      itype="PPE", uom="SET", req11=2, req50=3, horizon=H1, prio=ME, hazmat="No",
      validator="WASH referent", proc=INTL,
      basis="2 sets per spray operator team; Tychem coveralls exist in Grey (medical) - dedicated vector sets required.",
      comments="Code required.")

    # ================= I. FLEET & WORKSHOP =================
    R("I", "Fleet baseline", "Fleet composition confirmation (models, engines, VINs)",
      itype="Service/Contract", uom="SET", req11=1, horizon=H0, prio=CR,
      validator="Fleet referent", sstatus=TBC, conf="Low",
      basis="3 drivers employed; LOG stock is dominated by HZJ78/79 parts + LH202 + AURIS/Corolla items => mixed fleet likely. Every fluid/parts line below depends on this.",
      comments="Decision/action line, no purchase. Blocks I-010..I-016 spec confirmation.")
    R("I", "Vehicle spare parts", "Land Cruiser HZJ78/79 service parts holding",
      itype="Spare part", match=["YTOY*"], horizon=H1, prio=HI,
      validator="Fleet referent", sstatus=CONF_SRC, conf="High", proc=INTL,
      basis="219 stock lines / 2202 pcs / EUR 24.5k confirmed in LOG - substantial holding. Action: reconcile against actual fleet (I-001) before any new parts order.",
      comments="Includes brake, suspension, filter, electrical groups. LH202 + Corolla parts present too.")
    R("I", "Workshop tools", "General mechanic tool set (socket + spanner + drivers)",
      itype="Tool", uom="SET", req11=1, req50=2, horizon=H0, prio=HI,
      validator="Fleet referent", proc=INTL,
      basis="No mechanic tool set in stock despite EUR 24.5k of parts - parts cannot be fitted. 1 set per workshop bay.",
      comments="Code required.")
    R("I", "Workshop tools", "Land Cruiser special tools (hub sockets, ball-joint press)",
      itype="Tool", uom="SET", req50=1, horizon=H1, prio=ME,
      validator="Fleet referent", proc=INTL,
      basis="Follows fleet confirmation (I-001).", comments="Code required.")
    R("I", "Lifting", "Hydraulic bottle jack 4-6 t + axle stands",
      itype="Tool", uom="SET", req11=2, req50=3, match=["PTOOZTJ0004"], horizon=H0, prio=HI,
      validator="Fleet referent", sstatus=CALC,
      basis="2 jack stands confirmed in LOG stock; jacks themselves not found - safety-critical for wheel/brake work.",
      comments="Code required for jacks.")
    R("I", "Tyres", "Tyre repair: levers, patches, valves + compressor",
      itype="Tool", uom="SET", req11=1, req50=2,
      match=["KPROKTOO311", "TTYR*"], horizon=H0, prio=HI,
      validator="Fleet referent", sstatus=CALC, conf="Medium",
      basis="Compressor 50 l + 8 inner tubes/flaps confirmed in LOG; patch/lever kit missing.",
      comments="Code required for repair kit.")
    R("I", "Battery service", "Booster cables + battery tester",
      itype="Tool", uom="SET", req11=2, req50=3, match=["~BOOSTER CABLES"], horizon=H0, prio=HI,
      winter="Yes", validator="Fleet referent", sstatus=CALC,
      basis="Booster cables confirmed in LOG stock; tester missing. Winter-critical at -20 C.",
      comments="Code required for tester.")
    R("I", "Diagnostics", "OBD-II diagnostic scanner (Toyota-capable)",
      itype="Tool", req50=1, horizon=H1, prio=ME, validator="Fleet referent", proc=INTL,
      basis="Needed once fleet includes common-rail engines (I-001 dependent).",
      comments="Code required.")
    R("I", "Recovery", "Car recovery kit (strap, shackles, plates)",
      itype="Equipment", uom="KIT", req11=3, req50=8,
      match=["KTRAKVEH13-", "TVEABELTT05R", "TVEABELTT025"], horizon=H0, prio=HI,
      winter="Yes", validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="3 recovery kits + 12 tow belts + 7 ratchet straps confirmed in LOG - covers 3-vehicle fleet; scale with fleet.")
    R("I", "Fluids", "Engine oil per vehicle model - SPEC PER MANUAL",
      itype="Chemical", uom="L", req11=100, req50=250, horizon=H0, prio=CR, winter="Yes",
      consum="Consumable", storage="Flammable store", hazmat="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="~30 l/vehicle/y (2 services) x 3 vehicles + winter-grade change. NONE in stock.",
      assum="Viscosity/spec per model manual - Min Spec column carries per-model fields; do NOT buy one grade for all (rule).",
      comments="Code required. Fill vehicle-model/spec fields after I-001.")
    R("I", "Fluids", "Gear oil / differential oil per model - SPEC PER MANUAL",
      itype="Chemical", uom="L", req11=40, req50=100, horizon=H0, prio=HI,
      consum="Consumable", storage="Flammable store", hazmat="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="Diff + gearbox + transfer volumes ~13 l/LC service cycle. None in stock.",
      comments="Code required. Spec validation per model.")
    R("I", "Fluids", "ATF / transfer-case fluid per model - SPEC PER MANUAL",
      itype="Chemical", uom="L", req11=10, req50=30, horizon=H1, prio=ME,
      consum="Consumable", storage="Flammable store", hazmat="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="Only if automatic/part-time-4WD units confirmed in fleet (I-001).",
      conf="Low", comments="Code required.")
    R("I", "Fluids", "Brake fluid DOT-4",
      itype="Chemical", uom="L", req11=10, req50=20, horizon=H0, prio=HI,
      consum="Consumable", storage="Chemical store", hazmat="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="Extensive brake parts in stock (I-002) imply brake overhauls due - fluid required to commission them. None in stock.",
      comments="Code required.")
    R("I", "Fluids", "Grease multipurpose, cartridges + gun",
      itype="Chemical", req11=15, req50=30, match=["TVECGREA04-", "~GREASE NIPPLE"],
      horizon=H0, prio=ME, consum="Consumable", storage="Flammable store", hazmat="Yes",
      validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="13 cartridges + nipples confirmed in LOG; grease gun not found - code required for gun.")
    R("I", "Filters", "Vehicle filter stock (Fleetguard + Toyota OEM)",
      itype="Spare part", match=["TVECFILTF1-"], horizon=H1, prio=ME,
      validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="16 Fleetguard FS1000 + Toyota filters (inside I-002 holding) confirmed. Reconcile vs fleet before ordering.")
    R("I", "Fuel quality", "Water-detecting paste for fuel",
      itype="Consumable", match=["TVECPASTWT-"], horizon=H1, prio=LO, consum="Consumable",
      validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="10 tubes confirmed in LOG stock - covers need.")
    R("I", "Vehicle electrical", "Vehicle bulbs + fuses stock",
      itype="Spare part", match=["TVEC*"], horizon=H1, prio=LO,
      validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="Bulb/electrical lines confirmed in LOG stock (remaining TVEC group).")
    R("I", "Protection", "Radiator protection net HZJ7#",
      itype="Spare part", match=["TVEASCRER2-"], horizon=H1, prio=LO,
      validator="Fleet referent", sstatus=CONF_SRC, conf="High",
      basis="10 confirmed in LOG stock.")
    R("I", "Workshop safety", "Workshop PPE + oil drain pan, funnels, spill mat",
      itype="PPE", uom="SET", req11=2, req50=3, horizon=H0, prio=ME,
      validator="Fleet referent", proc=LOCAL,
      basis="Per mechanic/driver doing service work; none in stock. Spill kit under F-011.",
      comments="Code required.")
    R("I", "Records", "Vehicle logbooks + fuel cards + service files",
      itype="Consumable", uom="SET", req11=3, req50=8, horizon=H0, prio=ME,
      consum="Consumable", vstatus=NOTREQ, proc=LOCAL,
      basis="1 per vehicle.", comments="Print from MSF fleet library.")

    # ================= J. TOOLS & CONSTRUCTION =================
    R("J", "Hand tools", "General hand tool kit (carpentry + masonry + general)",
      itype="Tool", uom="KIT", req11=2, req50=4, horizon=H0, prio=HI,
      validator="Log Manager", proc=INTL,
      basis="1 kit per premises for winterisation works; none in stock.", comments="Code required.")
    R("J", "Power tools", "Power tool set: drill/driver, angle grinder, jigsaw + consumables",
      itype="Tool", uom="SET", req11=1, req50=2, horizon=H0, prio=HI,
      validator="Log Manager", proc=INTL,
      basis="Winterisation carpentry/fixing works; none in stock.", comments="Code required.")
    R("J", "Measuring", "Measuring set: tapes, spirit level, laser measure",
      itype="Tool", uom="SET", req11=1, req50=2, horizon=H0, prio=ME,
      validator="Log Manager", proc=LOCAL, basis="1 per works team.", comments="Code required.")
    R("J", "Welding", "Welding machine 200 A + electrodes + welding PPE",
      itype="Tool", uom="SET", req50=1, horizon=H1, prio=ME,
      validator="Log Manager", proc=LOCAL, hazmat="Yes",
      basis="Metalwork repairs (gates, grilles, stands) once workshop established.",
      comments="Code required.")
    R("J", "Access", "Ladders: step 3 m + extension 6 m",
      itype="Tool", req11=2, req50=4, horizon=H0, prio=HI,
      validator="Log Manager", proc=LOCAL,
      basis="Roof/ceiling insulation works (D-003) need safe access; none in stock.",
      comments="Code required.")
    R("J", "Construction PPE", "Construction PPE set: helmet, boots, gloves, hi-vis, goggles",
      itype="PPE", uom="SET", req11=4, req50=8, horizon=H0, prio=HI,
      validator="Log Manager", proc=LOCAL,
      basis="Works team + daily workers during winterisation.", comments="Code required.")
    R("J", "Fasteners", "Fastener assortment: screws, nails, anchors, bolts",
      itype="Consumable", uom="SET", req11=1, req50=2, match=["PPACZTJ0009", "PHDW*"],
      horizon=H0, prio=ME, consum="Consumable", validator="Log Manager", proc=LOCAL,
      basis="1 assortment per site; only padlocks/rope/glue oddments in stock.",
      comments="Code required.")
    R("J", "Plumbing tools", "Plumbing tool set: wrenches, cutter, crimper, freeze spray",
      itype="Tool", uom="SET", req11=1, req50=2, horizon=H0, prio=HI, winter="Yes",
      validator="WASH referent", proc=INTL,
      basis="Winter burst-pipe response (E-009 materials need tools).", comments="Code required.")
    R("J", "Workshop fit-out", "Workbench + vice + wall storage",
      itype="Equipment", uom="SET", req50=2, horizon=H1, prio=ME,
      validator="Log Manager", proc=LOCAL,
      basis="1 log workshop + 1 fleet workshop.", comments="Code required.")
    R("J", "Materials", "Timber + plywood winterisation stock",
      itype="Construction material", uom="SET", req11=1, req50=2, horizon=H0, prio=ME,
      winter="Yes", validator="Log Manager", proc=LOCAL,
      basis="Door/window framing, boxing-in of pipes (D lines). Local market purchase by m3 - set = planning unit.",
      conf="Low", comments="Code required (local).")
    R("J", "Materials", "Cement, sand, aggregates (minor works)",
      itype="Construction material", uom="SET", req50=1, horizon=H1, prio=LO,
      validator="Log Manager", proc=LOCAL,
      basis="Soak pits, bases, repairs - buy per works order, not stockpiled.", conf="Low",
      comments="Code required (local).")
    R("J", "Materials", "Tarpaulin / plastic sheeting rolls",
      itype="Construction material", uom="ROLL", req11=2, req50=4, horizon=H0, prio=ME,
      validator="Log Manager", proc=INTL,
      basis="Weather protection of stores/works; none in stock.", comments="Code required.")

    # ================= K. OFFICE & ACCOMMODATION =================
    R("K", "ICT", "Laptop, business grade",
      itype="Asset", req11=8, req50=35, match=["ADAPLAPEH48Q5", "~BACKPACK, 16"],
      horizon=H0, prio=HI, validator="ICT/Radio referent", proc=INTL, cycle="4 y",
      basis="1 per office-based staff (PC, Log, HR, Fin, PMR + shared) = 8 now; 2 confirmed in LOG stock.",
      comments="ICT standards per MSF OCA - confirm model list with ICT referent.")
    R("K", "ICT", "Office multifunction printer A4",
      itype="Equipment", req11=2, req50=6, horizon=H0, prio=ME,
      validator="ICT/Radio referent", proc=LOCAL,
      basis="1 per premises. Stock barcode/label printers (Zebra, Dymo) are not office printers.",
      comments="Code required.")
    R("K", "Connectivity", "Primary internet (VSAT/Starlink class) + backup link",
      itype="Service/Contract", req11=2, req50=3, horizon=H0, prio=CR,
      validator="ICT/Radio referent", proc="Regional",
      basis="1 primary + 1 backup - mission comms lifeline; nothing in stock.",
      comments="Code required. Licensing in Tajikistan to verify (REG).", vstatus=REG)
    R("K", "Radio comms", "HF kit (Codan NGT VR) mobile + base",
      itype="Equipment", uom="KIT", req11=3, req50=5,
      match=["KCOMKHFMVRC", "KCOMMHFBSRT", "KCOMMANTFU-", "PCOMRHF*", "PCOMCOAX*"],
      horizon=H0, prio=HI, validator="ICT/Radio referent", sstatus=CONF_SRC, conf="High",
      basis="3 mobile kits + 2 base modules + antenna/cable accessories confirmed in LOG - covers 3-vehicle fleet + base. Installation pending.",
      comments="Frequency licence required (REG).", vstatus=REG)
    R("K", "Radio comms", "VHF handheld radios + charger bank + base/repeater",
      itype="Equipment", req11=8, req50=25, horizon=H0, prio=HI,
      validator="ICT/Radio referent", proc=INTL,
      basis="1 per staff on movement + base; NONE in stock.",
      comments="Code required. Licence check (REG).", vstatus=REG)
    R("K", "Satellite phone", "Thuraya handsets (accessories already in stock)",
      itype="Equipment", req11=2, req50=4, match=["PCOMSAT*"], horizon=H0, prio=HI,
      validator="ICT/Radio referent", sstatus=CALC,
      basis="Batteries + chargers for Thuraya XT/SO in LOG stock but NO handsets found - either handsets exist as assets (TBC) or accessories are orphaned.",
      comments="Code required if handsets not located.")
    R("K", "Network", "Office network: router, switch, AP, cabling",
      itype="Equipment", uom="SET", req11=2, req50=4, match=["~ETHERNET CABLE", "ADAPZTJ0020",
      "ADAPLAPA0LK", "~CABLE TESTER"], horizon=H0, prio=ME,
      validator="ICT/Radio referent", sstatus=CALC,
      basis="Ethernet cables (38), HDD backup (2), laptop locks (40) confirmed; active equipment (router/switch/AP) missing.",
      comments="Code required for active equipment.")
    R("K", "Security", "Document/cash safe",
      itype="Equipment", req11=2, req50=3, match=["AOFFSAFES23"], horizon=H0, prio=HI,
      storage="Secure/controlled", validator="Project Coordinator", sstatus=CALC,
      basis="1 finance + 1 PC office; 1 confirmed in LOG stock (suspect EUR 1 book value).",
      comments="Code required for second unit.")
    R("K", "Office equipment", "Office equipment set: laminator, label maker, shredder",
      itype="Equipment", uom="SET", req11=1, req50=2, match=["AOFF*", "AFUR*"],
      horizon=H1, prio=LO, validator="Log Manager", sstatus=CONF_SRC, conf="Medium",
      basis="Laminator, label maker + vacuum confirmed in LOG (safe tracked on its own line); shredder missing (finance/HR need).",
      comments="Code required for shredder.")
    R("K", "Furniture", "Desk + office chair set",
      itype="Equipment", uom="SET", req11=8, req50=30, horizon=H0, prio=HI,
      validator="Log Manager", proc=LOCAL,
      basis="1 per office staff + meeting; rented premises furnishing level unknown (gap #3) - assume unfurnished.",
      conf="Low", comments="Code required (local).")
    R("K", "Furniture", "Bed + mattress + storage set (accommodation)",
      itype="Equipment", uom="SET", req11=8, req50=40, horizon=H0, prio=HI, winter="Yes",
      validator="Log Manager", proc=LOCAL,
      basis="Expat + visitor beds; assume unfurnished (gap #3). Bedding under D-008.",
      conf="Low", comments="Code required (local).")
    R("K", "Kitchen", "Kitchen equipment set: cooker, fridge, utensils, cookware",
      itype="Equipment", uom="SET", req11=2, req50=5, horizon=H0, prio=HI,
      validator="Log Manager", proc=LOCAL,
      basis="1 per premises; 3 cooks employed and no kitchen equipment in stock.",
      comments="Code required. Domestic fridge separate from cold-chain fridge (L-010) - never shared.")
    R("K", "Domestic appliances", "Water heater/boiler per washroom + kitchen",
      itype="Equipment", req11=3, req50=8, horizon=H0, prio=HI, winter="Yes",
      validator="Log Manager", proc=LOCAL,
      basis="Hot water is winter-essential; premises fit-out unknown (gap #3).",
      comments="Code required.")
    R("K", "Stationery", "Office stationery stock (existing holding)",
      itype="Consumable", match=["ASTA*", "!ASTASCISS7B"], horizon=H1, prio=LO, consum="Consumable",
      vstatus=NOTREQ, sstatus=CONF_SRC, conf="High",
      basis="30 stationery lines confirmed in LOG stock - run down before reordering.")
    R("K", "Visibility", "MSF visibility: flags, stickers, vests (existing holding)",
      itype="Consumable", match=["PIDE*"], horizon=H1, prio=ME, consum="Mixed",
      vstatus=NOTREQ, sstatus=CONF_SRC, conf="High",
      basis="27 visibility lines confirmed in LOG stock (flags, armbands, vehicle stickers, vests).")
    R("K", "Supply/packing", "Packing + labelling consumables (existing holding)",
      itype="Consumable", match=["PPAC*", "!PPACLABEC5O"], horizon=H1, prio=LO, consum="Consumable",
      vstatus=NOTREQ, sstatus=CONF_SRC, conf="High",
      basis="Labels, tape, dispenser confirmed in LOG stock.")
    R("K", "ICT tools", "ICT tool set (Bernstein) + cable tester (existing)",
      itype="Tool", req11=1, match=["ADAPSETST--", "~CABLE MARKERS"], horizon=H1, prio=LO,
      validator="ICT/Radio referent", sstatus=CONF_SRC, conf="High",
      basis="1 confirmed in LOG stock - covers need.")
    R("K", "Welfare", "Staff welfare set: common-room, sports, recreation",
      itype="Equipment", uom="SET", req11=1, req50=3, horizon=H1, prio=LO,
      validator="Project Coordinator", proc=LOCAL,
      basis="1 per accommodation site - retention/wellbeing in remote posting.",
      comments="Code required (local).")

    # ================= L. MEDICAL ACTIVITY SUPPORT =================
    R("L", "TB diagnostics", "X-ray ultraportable (Delft Light) + CAD4TB + stand + solar",
      itype="Asset", uom="SET", match=["EDIMXRUE11-", "EDIMXRSE01-", "EDIMXRUA1101",
      "EDIMXRUA1102", "EDIMXRUA1103", "EDIMXRUA1106", "EDIMZTJ0009"],
      horizon=H1, prio=CR, tb="Yes", activity="TB",
      dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="Complete TB screening package in Grey stock (EUR ~104k incl. CAD4TB licence). Commissioning + radiation safety plan required.",
      comments="Medical/Biomed validation required. 800 W solar panel line shows suspect EUR 1 value.")
    R("L", "TB radiation safety", "Lead apron + lead sheeting (radiation protection)",
      itype="PPE", match=["EDIMAPRF1M-", "EDIMRPSH4R-"], horizon=H1, prio=HI, tb="Yes",
      activity="TB", dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      transport="Heavy - surface freight",
      basis="1 apron + 2 lead sheeting rolls in Grey stock. Radiation protection assessment to size the gap.",
      comments="Medical/Biomed validation required.")
    R("L", "TB laboratory", "TB lab: BSC spares, lab equipment + labware holding",
      itype="Equipment", match=["ELAE*", "ELAB*"], horizon=H1, prio=HI, tb="Yes",
      activity="TB", dept="Medical", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="110 lab lines in Grey stock incl. BSC MSC-Advantage HEPA filters + UVC lamps (the BSC unit itself is NOT in stock - asset TBC), spectrophotometer spares, pipettes, HemoCue.",
      comments="Medical/Biomed validation required. Locate/confirm the BSC cabinet asset.")
    R("L", "TB laboratory", "LJ culture medium + culture supplements",
      itype="Consumable", match=["SBCM*", "SAST*", "SLAS*"], horizon=H1, prio=HI, tb="Yes",
      activity="TB", storage="Cold chain 2-8C", consum="Consumable",
      dept="Medical", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      hazmat="Yes", transport="Cold chain + chemical segregation",
      basis="LJ medium 2x500 g + lab chemicals (ethanol, Giemsa, methanol) in Grey stock. Expiry check critical.",
      comments="Medical/Biomed validation required.")
    R("L", "TB diagnostics", "GeneXpert platform + cartridges (placeholder)",
      itype="Equipment", horizon=H1, prio=HI, tb="Yes", activity="TB",
      dept="Biomed", validator="Biomed referent", vstatus=MED, proc=INTL,
      basis="Standard TB molecular diagnostic - not in stock; medical team to specify model/throughput.",
      conf="Low", comments="Code required. Medical/Biomed validation required.")
    R("L", "DR-TB monitoring", "Audiometers (ototoxicity monitoring) + ECG + pulse oximeters",
      itype="Equipment", match=["~AUDIOMETER", "EEMDECGE4--", "EEMDPOXE4--"],
      horizon=H1, prio=HI, tb="Yes", activity="TB",
      dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="2 audiometers + 5 ECG + 11 pulse oximeters in Grey stock - DR-TB regimen monitoring set.",
      comments="Medical/Biomed validation required.")
    R("L", "Oxygen", "O2 concentrators 5 l + 10 l + analyser + cannulas/masks",
      itype="Equipment", match=["EEMDCONE4--", "EEMDCONE12-", "EEMDCONA003", "EIMT*",
      "SCTD*", "SSCO*", "~CONC. DEVILBISS", "~SUCTION PUMP"],
      horizon=H1, prio=HI, tb="Yes", phc="Yes", activity="Multiple",
      dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="7 concentrators + analyser + consumables + suction pumps in Grey stock. Power dependency: each 10 l unit ~600 W - links to A/B sizing.",
      comments="Medical/Biomed validation required.")
    R("L", "Oxygen infrastructure", "Oxygen scale-up: cylinders, manifold, piping (placeholder)",
      itype="Equipment", horizon=H2, prio=ME, tb="Yes", phc="Yes", activity="Multiple",
      dept="Biomed", validator="Biomed referent", vstatus=MED,
      hazmat="Yes", transport="Pressurised gas cl. 2 - special transport",
      basis="Only if inpatient care confirmed; concentrators (L-007) cover ambulatory phase.",
      conf="Low", comments="Code required. Medical/Biomed validation required.")
    R("L", "Cold chain", "Vaccine/pharma refrigerator + temperature alarm",
      itype="Equipment", match=["PCOLREFEVI5", "~TEMPERATURE ALARM GSM"], horizon=H1,
      prio=HI, phc="Yes", mob="Yes", activity="Multiple", winter="Yes",
      dept="Medical", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      storage="Heated (frost-free)",
      basis="Vestfrost 127 l + GSM temp alarm confirmed in LOG stock. Winter risk is FREEZING of the cold chain - alarm covers -20..+70.",
      comments="Medical/Biomed validation required for vaccine use.")
    R("L", "Cold chain", "Vaccine carriers + icepacks + LogTag monitoring",
      itype="Equipment", match=["PCOLBOXCG6-", "~LOGTAG", "PCOLTHER02L", "PPACLABEC5O"],
      horizon=H1, prio=ME, phc="Yes", mob="Yes", activity="Multiple",
      dept="Medical", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      basis="24 carriers (Grey) + LogTag reader + temp indicator strips + cold-chain labels confirmed.",
      comments="Medical/Biomed validation required.")
    R("L", "Sterilization", "Autoclave commissioning - see G-014",
      itype="Equipment", req11=0, req50=0, horizon=H1, prio=ME, tb="Yes", phc="Yes",
      activity="Multiple", vstatus=MED, dept="Biomed", validator="Biomed referent",
      basis="Cross-reference to G-014 (autoclave held under IPC).",
      comments="Medical/Biomed validation required.")
    R("L", "Clinical equipment", "General biomedical holding: monitors, resuscitators, instruments",
      itype="Equipment", match=["EEMD*", "EANE*", "ESUR*", "EMEQ*", "EDDC*", "ETME*",
      "EHOE*", "KSUR*"], horizon=H1, prio=ME, activity="Multiple", phc="Yes",
      dept="Biomed", validator="Biomed referent", vstatus=MED, sstatus=CONF_SRC,
      basis="Remaining Grey biomedical equipment incl. 10 resuscitators (adult/child/neonate), surgical instruments, delivery/episiotomy sets (maternity-relevant), suction pumps.",
      comments="Medical/Biomed validation required. Delivery sets support possible maternity activity.")
    R("L", "Anthropometry", "MUAC tapes + scales + measuring boards (pediatric/nutrition)",
      itype="Equipment", match=["EANT*"], horizon=H1, prio=ME, ped="Yes", phc="Yes",
      activity="Multiple", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      sstatus=CONF_SRC,
      basis="4903 MUAC tapes + 12 scales + measuring apparatus in Grey stock - pediatric/nutrition screening set.",
      comments="Medical/Biomed validation required.")
    R("L", "Pharmacy", "Drug stock holding (oral, injectable, infusion, vaccines)",
      itype="Consumable", match=["DORA*", "DINJ*", "DINF*", "DEXO*", "DVAC*", "DEXT*"],
      horizon=H1, prio=HI, activity="Multiple", tb="No", phc="Yes",
      consum="Consumable", storage="Secure/controlled",
      dept="Pharmacy", validator="Pharmacy referent", vstatus=MED, sstatus=CONF_SRC,
      basis="~100 drug lines in Grey stock. NOTE: 34 lines expire within 180 days (WMS prep 04_Batch_Expiry) - pharmacist review is urgent.",
      comments="Medical/Biomed validation required. Controlled storage + expiry management.")
    R("L", "Medical consumables", "Medical consumables holding (dressings, sutures, injection, tests)",
      itype="Consumable", match=["SDRE*", "SSUT*", "SINS*", "SSDT*", "SDDC*", "SMSU*",
      "SMST*", "STSS*", "SDIS*", "SPPE*", "SBCM*", "SCTD*", "ELIN*", "PSAF*", "~SCISSORS",
      "!SMSUBLAN1--"],
      horizon=H1, prio=ME, activity="Multiple", phc="Yes", consum="Consumable",
      dept="Medical", validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="Remaining Grey medical consumable groups (bandages 35k, sutures, IV/injection, rapid tests, PPE).",
      comments="Medical/Biomed validation required.")
    R("L", "Mobile clinic", "Mobile clinic vehicle fit-out (placeholder)",
      itype="Equipment", uom="SET", horizon=H2, prio=ME, mob="Yes", activity="Mobile clinic",
      dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      basis="Vehicle + boxes + cold box + awning package once mobile-clinic concept approved.",
      conf="Low", comments="Code required. Medical/Biomed validation required.")
    R("L", "Temporary structures", "Tents / temporary structures (triage, waiting, storage)",
      itype="Equipment", horizon=H2, prio=ME, tb="Yes", phc="Yes", activity="Multiple",
      winter="Yes", validator="Log Manager", proc=INTL,
      basis="Winterised tent spec needed for -20 C (heated, insulated) - standard tents insufficient.",
      conf="Low", comments="Code required.")
    R("L", "Patient areas", "Patient flow: benches, queue barriers, heated waiting area",
      itype="Equipment", uom="SET", req50=2, horizon=H2, prio=ME, tb="Yes", phc="Yes",
      activity="Multiple", winter="Yes", validator="Log Manager", proc=LOCAL,
      basis="1 set per facility (TB + PHC). Waiting outside at -20 C is not viable - heating link D-001.",
      comments="Code required.")
    R("L", "Medical furniture", "Medical furniture: exam couches, drug cabinets, trolleys (placeholder)",
      itype="Equipment", uom="SET", req50=2, horizon=H2, prio=ME, phc="Yes", tb="Yes",
      activity="Multiple", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      basis="Facility-level package per site; quantity after facility design.",
      conf="Low", comments="Code required. Medical/Biomed validation required.")

    # ================= M. SAFETY & EMERGENCY =================
    R("M", "Fire", "Fire extinguisher ABC powder 6 kg",
      itype="Equipment", req11=6, req50=20, horizon=H0, prio=CR, winter="Yes",
      cycle="Annual service", validator="Log Manager", proc=LOCAL,
      transport="Pressurised - no air freight",
      basis="2-3 per premises (office, accommodation, generator/fuel point). NONE anywhere in stock.",
      comments="Code required. Heating season multiplies fire risk - procure before winter.")
    R("M", "Fire", "Fire extinguisher CO2 5 kg (electrical/server/kitchen)",
      itype="Equipment", req11=2, req50=6, horizon=H0, prio=HI,
      validator="Log Manager", proc=LOCAL, transport="Pressurised - no air freight",
      basis="1 per electrical room/kitchen.", comments="Code required.")
    R("M", "Fire", "Fire blanket (kitchen)",
      itype="Equipment", req11=2, req50=5, horizon=H0, prio=ME,
      validator="Log Manager", proc=LOCAL, basis="1 per kitchen.", comments="Code required.")
    R("M", "Detection", "Smoke alarm, battery powered",
      itype="Equipment", req11=8, req50=30, horizon=H0, prio=CR, winter="Yes",
      cycle="Battery 1 y", validator="Log Manager", proc=LOCAL,
      basis="1 per sleeping/occupied room; none in stock.", comments="Code required.")
    R("M", "Detection", "Carbon monoxide alarm",
      itype="Equipment", req11=8, req50=30, horizon=H0, prio=CR, winter="Yes",
      cycle="Sensor 5-7 y", validator="Log Manager", proc=INTL,
      basis="1 per room with combustion heating (D-001) + kitchen + generator room. CO is the top winter killer with unvented heaters.",
      comments="Code required. Linked line to D-001 - do not commission heaters without alarms.")
    R("M", "First aid", "First aid kit, office/vehicle",
      itype="Equipment", uom="KIT", req11=5, req50=15, horizon=H0, prio=HI,
      consum="Mixed", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      proc=INTL,
      basis="1 per premises (2) + 1 per vehicle (3). Grey clinical supplies exist but are not kitted first-aid.",
      comments="Code required. Medical validation of contents.")
    R("M", "Evacuation", "Evacuation signage + assembly point + floor plans",
      itype="Consumable", uom="SET", req11=2, req50=5, horizon=H0, prio=ME,
      vstatus=NOTREQ, proc=LOCAL, basis="1 set per premises; produce locally.",
      comments="Code required (local print).")
    R("M", "Emergency power/light", "Emergency lighting - cross-reference C-008",
      itype="Equipment", req11=0, req50=0, horizon=H0, prio=HI, winter="Yes",
      vstatus=NOTREQ, basis="Held under C-008 (rechargeable torches/lights).")
    R("M", "Spill response", "Spill kits - cross-reference F-011",
      itype="Equipment", req11=0, req50=0, horizon=H0, prio=ME,
      vstatus=NOTREQ, basis="Held under F-011.")
    R("M", "Energy isolation", "Lockout/tagout kit (electrical + generator work)",
      itype="Equipment", uom="KIT", req11=1, req50=2, horizon=H1, prio=ME,
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 per site with generator/board maintenance.", comments="Code required.")
    R("M", "Emergency comms", "Contingency comms check: HF/VHF/sat redundancy",
      itype="Service/Contract", req11=1, horizon=H0, prio=HI,
      validator="ICT/Radio referent", sstatus=TBC,
      basis="Verification line: with K-004/005/006 installed, confirm 3 independent channels exist per movement.",
      comments="No purchase - checklist action.")
    R("M", "Hibernation stock", "Emergency/hibernation stock: food, water, fuel 2 weeks",
      itype="Consumable", uom="SET", req11=1, req50=1, horizon=H1, prio=HI, winter="Yes",
      consum="Consumable", cycle="Rotate 6-12 m", validator="Project Coordinator",
      proc=LOCAL,
      basis="Standard contingency: 2-week self-sufficiency for the team in place (11 now, scale at 50). Composition per mission security plan.",
      assum="Security plan not yet seen - placeholder set.",
      comments="Code required. Winter road closures in GBAO make this High priority.")
    R("M", "Survival", "Survival blankets (existing Grey holding)",
      itype="Consumable", match=["SMSUBLAN1--"], horizon=H1, prio=LO,
      consum="Consumable", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      sstatus=CONF_SRC,
      basis="137 foil survival blankets in Grey stock - usable for vehicle winter kits (D-016) IF released by medical.",
      comments="Medical/Biomed validation required (grey stock release).")
