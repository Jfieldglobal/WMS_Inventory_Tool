"""Requirement lines, workstreams A-F. All quantities carry a stated basis.
No MSF codes are invented: codes come only from matched inventory."""
from .core import (R, H0, H1, H2, H5, CR, HI, ME, LO, TECH, MED, REG, NOTREQ,
                   CONF_SRC, CALC, ASSUM, TBC)

INTL = "International (MSF supply)"
LOCAL = "Local purchase"


def build():
    # ================= A. ENERGY & GENERATORS =================
    R("A", "Main/backup generation", "Generator, diesel, 6 kVA, 230 V/50 Hz, silenced",
      itype="Asset", req11=2, req50=2, match=["PELEGENES6T25"], horizon=H0, prio=CR,
      winter="Yes", validator="TechLog/Energy referent", sstatus=CALC, conf="Medium", proc=INTL,
      basis="N+1: one duty + one standby covering office + accommodation essential loads. 1 unit confirmed in LOG stock.",
      assum="Installed generator base unknown (A3); requirement assumes none installed.",
      comments="Second boxed unit is 15 kVA 60 Hz (A-002) - not counted as standby until frequency compatibility is confirmed.")
    R("A", "Main/backup generation", "Generator (SDMO XP-T16K) 15 kVA 120/240 V 60 Hz - COMPATIBILITY CHECK",
      itype="Asset", req11=0, req50=0, match=["PELEGENESH536"], unus=1, horizon=H0, prio=HI,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High",
      basis="Decision line, no purchase: unit is 60 Hz / 120-240 V; Tajik grid is 230 V / 50 Hz.",
      comments="Counted as Unconfirmed until TechLog rules it usable. Book value EUR 1 (suspect cost flag in WMS prep).")
    R("A", "Main/backup generation", "Generator >=20 kVA, 400 V/50 Hz, for 50-person site + medical facility",
      itype="Asset", req50=2, horizon=H2, prio=HI, winter="Yes", proc=INTL,
      validator="TechLog/Energy referent", lead="12-16 wk",
      basis="Duty + standby (N+1) once facility load exists. Sizing impossible without load calculation - placeholder.",
      assum="Load calc to be done at facility design stage.", conf="Low", comments="Code required.")
    R("A", "Spare parts / PM kits", "SDMO T6/T9/T16 generator service parts (filters, thermostats, belts)",
      itype="Spare part", uom="SET", match=["YSDM*"], horizon=H1, prio=HI, consum="Consumable",
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="Medium", proc=INTL,
      basis="20 stock lines confirmed in LOG. Action: reconcile coverage against actual installed generator models before ordering more.",
      comments="Requirement qty left blank until installed models are confirmed (gap #1).")
    R("A", "Engine oil", "Engine oil for generators, winter grade per engine manual",
      itype="Chemical", uom="L", req11=60, req50=150, horizon=H0, prio=CR, winter="Yes",
      consum="Consumable", cycle="Annual", storage="Flammable store", hazmat="Yes",
      transport="Hazmat - no air freight untested", validator="TechLog/Energy referent", proc=LOCAL,
      basis="Assumption: 250 h service interval, ~2000 h/y duty, ~7 l/service, 2 gensets now / 4-5 at 50 staff.",
      assum="Viscosity grade must match engine manual - field left in Min Spec for validation.",
      comments="Code required. Spec TBC per engine - do not assume one oil fits all (rule).")
    R("A", "Coolant", "Generator coolant -30 C or lower",
      itype="Chemical", uom="L", req11=20, req50=40, horizon=H0, prio=HI, winter="Yes",
      consum="Consumable", storage="Chemical store", hazmat="Yes",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="~10 l per genset initial fill + annual top-up. Shared stock with fleet coolant D-005 (3x5 l in LOG counted there).",
      comments="Code required.")
    R("A", "Starting batteries", "Starting battery 12 V for generators",
      itype="Spare part", req11=2, req50=4, horizon=H1, prio=HI, winter="Yes", cycle="2-3 y",
      storage="Heated (frost-free)", hazmat="Yes", transport="Wet battery - road only",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="1 spare per genset; cold starts at -20 C halve battery life. AGM 150 Ah units in stock are deep-cycle, not starting batteries.",
      comments="Code required. CCA rating per engine manual.")
    R("A", "Fuel storage", "Steel drum 200 l for diesel + bund/drip tray",
      itype="Equipment", req11=6, req50=20, horizon=H0, prio=CR, winter="Yes",
      storage="Flammable store", hazmat="Yes", transport="ADR class 3 site rules",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="2-week autonomy at ~40 l/day (gensets + heating) = ~560 l => 6 drums incl. 2 empty rotation. 50-staff scale-up pro-rata.",
      assum="Consumption profile unmeasured - revise after first winter month.",
      comments="Code required. A fixed 3000-5000 l tank should replace drums within 1 y (separate decision).")
    R("A", "Fuel transfer", "Rotative hand pump for 200 l diesel drum",
      itype="Equipment", req11=2, req50=3, match=["~ROTATIVE PUMP"], cont=0, horizon=H0, prio=HI,
      validator="TechLog/Energy referent", sstatus=CALC, conf="High", proc=INTL,
      basis="1 duty + 1 backup (single point of failure for refuelling); 1 confirmed in LOG stock.")
    R("A", "Fuel management", "Diesel flow meter 50 l/h (DFM-50C type)",
      itype="Equipment", req11=1, req50=2, match=["~FLOW METER (DFM-50C)"], horizon=H1, prio=ME,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High",
      basis="1 confirmed in LOG stock - covers current need.")
    R("A", "Fuel containers", "Jerrycan 10 l plastic, non-foodgrade (fuel use)",
      itype="Equipment", req11=10, req50=20, match=["CWATJERR1P0"], horizon=H0, prio=ME,
      hazmat="Yes", validator="Log Manager", sstatus=CONF_SRC, conf="High",
      basis="14 confirmed in LOG stock - covers current need. Marked non-foodgrade: fuel/greywater use only.")
    R("A", "Electrical protection", "Changeover switch (ATS or manual) per building",
      itype="Equipment", req11=2, req50=6, horizon=H0, prio=CR, winter="Yes",
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 per building with generator backup (2 premises now - A1).",
      comments="Code required. Sized to generator output; install by qualified electrician.")
    R("A", "Records", "Generator logbook + fuel consumption sheets",
      itype="Consumable", uom="PCE", req11=4, req50=10, horizon=H0, prio=ME, consum="Consumable",
      vstatus=NOTREQ, proc=LOCAL, conf="High",
      basis="1 logbook per genset + fuel register per site; printable locally.",
      comments="Code required (or print from MSF log library).")

    # ================= B. SOLAR & BACKUP POWER =================
    R("B", "Battery bank", "Battery, stationary AGM 12 V/150 Ah",
      itype="Equipment", req11=8, req50=16, match=["PELEBATTSC31"], horizon=H1, prio=HI,
      winter="Yes", cycle="4-6 y", storage="Heated (frost-free)", hazmat="Yes",
      transport="Wet/AGM battery - surface freight", validator="TechLog/Energy referent",
      sstatus=CONF_SRC, conf="High", proc=INTL,
      basis="18 confirmed in LOG stock - covers a 24 V x 4-string bank (8) with spares. Replacement line due ~4-6 y (see B-009).",
      comments="Store frost-free and charged: AGM capacity drops sharply below 0 C.")
    R("B", "Inverter-charger", "Charger-inverter 24 V/230 V 5 kVA (Victron Multiplus)",
      itype="Equipment", req11=1, req50=2, match=["PELECHINV4250"], cont=1, horizon=H1, prio=HI,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High", proc=INTL,
      basis="1 confirmed in LOG stock. Contingency +1: single point of failure for office backup power (rule 15 - N+1 on critical).")
    R("B", "Inverter", "Inverter 1200 VA 12 V (Victron Phoenix)",
      itype="Equipment", req11=2, req50=4, match=["PELEINVE1212"], horizon=H1, prio=ME,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High",
      basis="4 confirmed in LOG stock - covers requirement.")
    R("B", "Battery charging", "Battery charger 12 V/60 A (Victron Centaur)",
      itype="Equipment", req11=2, req50=4, match=["PELECHAR60L1"], horizon=H1, prio=ME,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High",
      basis="4 confirmed in LOG stock - covers requirement.")
    R("B", "Solar array", "Solar PV array 3-5 kWp + mounting, for office",
      itype="Equipment", uom="SET", req50=1, horizon=H1, prio=ME, proc=INTL, lead="12-16 wk",
      validator="TechLog/Energy referent",
      basis="Fuel-saving + resilience; sized to reuse existing AGM bank (B-001). No PV modules in stock (the 2 Mobisun panels belong to the X-ray unit, L-001).",
      assum="Array size placeholder until load measurement.", conf="Low",
      comments="Code required. Roof condition/structural check first.")
    R("B", "Charge control", "MPPT charge controller matched to B-005 array",
      itype="Equipment", req50=2, horizon=H1, prio=ME, proc=INTL,
      validator="TechLog/Energy referent", conf="Low",
      basis="1 duty + 1 spare with the array; spec follows array sizing.", comments="Code required.")
    R("B", "Spare modules", "Spare PV modules ~10% of array",
      itype="Spare part", req50=2, horizon=H2, prio=LO, proc=INTL,
      validator="TechLog/Energy referent", conf="Low",
      basis="10% breakage/degradation reserve - standard planning ratio.", comments="Code required.")
    R("B", "DC protection", "DC fuses, breakers, isolators, surge protection set",
      itype="Equipment", uom="SET", req11=1, req50=2, horizon=H1, prio=HI,
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 protection set per battery/PV installation; current bank has no confirmed DC protection in stock.",
      comments="Code required.")
    R("B", "Cabling", "PV cable, MC4 connectors, battery interconnects set",
      itype="Consumable", uom="SET", req11=1, req50=2, horizon=H1, prio=ME, consum="Consumable",
      validator="TechLog/Energy referent", proc=INTL,
      basis="Installation set per system. Wago blocks/ferrules in stock counted under C-006.", comments="Code required.")
    R("B", "Battery replacement", "AGM bank replacement (planned end-of-life)",
      itype="Equipment", req50=16, horizon=H5, prio=ME, cycle="4-6 y", hazmat="Yes",
      validator="TechLog/Energy referent", storage="Heated (frost-free)", proc=INTL,
      basis="Existing 18 AGM units reach end-of-life within the 5-y window; plan replacement of a full 50-staff bank.",
      assum="Cycle assumes proper float charging; cold storage shortens life.")
    R("B", "Earthing/lightning", "Earthing + lightning protection for PV/power installation",
      itype="Equipment", uom="SET", req11=1, req50=2, horizon=H1, prio=HI,
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="1 set per powered building; none in stock (the arrestor module in stock is for the HF antenna, K-004).",
      comments="Code required.")
    R("B", "Monitoring", "Battery monitor / system monitoring (shunt type)",
      itype="Equipment", req11=1, req50=2, horizon=H1, prio=LO, proc=INTL,
      validator="TechLog/Energy referent",
      basis="1 per battery bank to protect the asset.", comments="Code required.")
    R("B", "Stabilisation", "Voltage stabiliser 3 kVA 230 V",
      itype="Equipment", req11=2, req50=6, match=["PELEZTJ0028"], horizon=H1, prio=ME,
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="High",
      basis="2 confirmed in LOG stock - covers current need; city-grid quality unknown, +4 at 50 staff.")

    # ================= C. ELECTRICAL INSTALLATION =================
    R("C", "Distribution", "Distribution board with RCBO/RCD protection, per building",
      itype="Equipment", req11=2, req50=6, horizon=H0, prio=CR, winter="Yes",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="1 board per premises (2 now - A1). Rented premises electrical safety is unverified - assume upgrade needed.",
      comments="Code required. Electrical audit of both premises is the trigger action.")
    R("C", "Protection devices", "MCB/RCBO assortment (6-32 A)",
      itype="Spare part", uom="SET", req11=1, req50=2, horizon=H0, prio=HI, consum="Consumable",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="1 assortment box per site for repairs.", comments="Code required.")
    R("C", "Cables", "Installation cable 1.5/2.5/4 mm2, rolls",
      itype="Consumable", uom="ROLL", req11=6, req50=15, horizon=H0, prio=HI, consum="Consumable",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="2 rolls per size per site for rewiring/repairs - planning ratio.", comments="Code required.")
    R("C", "Sockets/plugs", "Sockets, plugs, switches assortment (Schuko)",
      itype="Consumable", uom="SET", req11=1, req50=3, horizon=H0, prio=ME, consum="Consumable",
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="1 assortment per site.", comments="Code required.")
    R("C", "Extension leads", "Extension lead / power strip with surge protection",
      itype="Equipment", req11=10, req50=40, horizon=H0, prio=ME,
      validator="Log Manager", proc=LOCAL,
      basis="~1 per workstation/room; none in stock.", comments="Code required.")
    R("C", "Terminals", "Ferrules, Wago blocks, lugs, glands, heat-shrink",
      itype="Consumable", uom="SET", req11=1, req50=2,
      match=["PELECABEU16I", "~COMMONING BLOCK", "~FERRULE"], horizon=H1, prio=ME,
      consum="Consumable", validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="Medium",
      basis="Ferrules + Wago commoning blocks confirmed in LOG stock; top-up as consumed.")
    R("C", "Lighting", "LED lamps + holders, interior",
      itype="Consumable", req11=30, req50=120, match=["PLIG*"], horizon=H0, prio=ME,
      consum="Consumable", validator="Log Manager", proc=LOCAL,
      basis="~4 points per room, ~8 rooms now. Only 10 holders + 1 desk lamp in stock.",
      comments="Code required for bulk lamps.")
    R("C", "Emergency lighting", "Rechargeable LED torch / emergency light",
      itype="Equipment", req11=8, req50=30, horizon=H0, prio=HI, winter="Yes",
      validator="Log Manager", proc=INTL,
      basis="~4 per building + 1 per vehicle; none in stock. Power cuts + -20 C = safety issue.",
      comments="Code required.")
    R("C", "Test instruments", "Digital multimeter + clamp meter (electrician grade)",
      itype="Tool", req11=2, req50=3, horizon=H0, prio=HI,
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 per electrician/logistician team. ICT tool set in stock (K-016) has a basic multimeter - not suitable for mains work.",
      comments="Code required. CAT III rated minimum.")
    R("C", "Test instruments", "Insulation resistance tester (500 V megger)",
      itype="Tool", req11=1, req50=1, horizon=H1, prio=ME,
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 per mission for installation acceptance tests.", comments="Code required.")
    R("C", "Earthing", "Earth rod + clamp + conductor sets",
      itype="Equipment", uom="SET", req11=4, req50=10, horizon=H0, prio=HI,
      validator="TechLog/Energy referent", proc=LOCAL,
      basis="2 per building (main board + generator).", comments="Code required.")
    R("C", "Electrical PPE", "Insulated gloves cl.0, VDE tool set, voltage tester",
      itype="PPE", uom="SET", req11=2, req50=3, horizon=H0, prio=HI,
      validator="TechLog/Energy referent", proc=INTL,
      basis="1 set per person doing live-adjacent work; none in stock.", comments="Code required.")
    R("C", "Consumables", "Electrical tape, cable ties, junction boxes, trunking",
      itype="Consumable", uom="SET", req11=1, req50=3, match=["~CABLE MARKERS"],
      horizon=H0, prio=ME, consum="Consumable", validator="Log Manager", proc=LOCAL,
      basis="1 consumables box per site; only cable markers (100) in stock.")
    R("C", "ICT power", "UPS 650-1500 VA for ICT/critical desk equipment",
      itype="Equipment", req11=2, req50=8, horizon=H1, prio=HI,
      validator="ICT/Radio referent", proc=INTL,
      basis="1 per server/finance workstation; none in stock (inverter bank B-002 covers building, not point-of-use).",
      comments="Code required.")

    # ================= D. WINTERISATION =================
    R("D", "Heating", "Space heater, room-safe (oil-filled electric or approved diesel)",
      itype="Equipment", req11=8, req50=30, horizon=H0, prio=CR, winter="Yes",
      validator="TechLog/Energy referent", proc=LOCAL, lead="Local - before Nov",
      basis="~1 per occupied room (2 premises, ~8 rooms - A1). None in stock. Below -20 C this is life-safety.",
      assum="Heater type depends on electrical capacity audit (C-001) vs fuel supply.",
      comments="Code required. Every combustion heater requires a CO alarm (M-004) - linked line.")
    R("D", "Heater spares", "Burner nozzles Ecoflam MAX12 (existing diesel burner)",
      itype="Spare part", match=["YFOS*"], horizon=H1, prio=ME, winter="Yes",
      validator="TechLog/Energy referent", sstatus=CONF_SRC, conf="Medium",
      basis="9 nozzles (3 sizes) confirmed in LOG stock - implies an Ecoflam-equipped boiler/burner exists as an asset (TBC, gap #1).",
      comments="Requirement blank until the burner asset is located and serviced.")
    R("D", "Building insulation", "Insulation roll/board for roof + walls, per premises",
      itype="Construction material", uom="SET", req11=2, req50=5, horizon=H0, prio=CR, winter="Yes",
      validator="Log Manager", proc=LOCAL,
      basis="1 premises-set each for office + accommodation (A1). Quantity in m2 pending premises survey (gap #3).",
      assum="Set = planning unit until survey.", conf="Low", comments="Code required (local building market).")
    R("D", "Draught sealing", "Door/window sealing kit (strips, brushes, film)",
      itype="Construction material", uom="SET", req11=20, req50=60, horizon=H0, prio=HI, winter="Yes",
      consum="Consumable", validator="Log Manager", proc=LOCAL,
      basis="~10 openings per premises x 2.", comments="Code required.")
    R("D", "Pipe protection", "Pipe insulation lagging + outdoor tap covers",
      itype="Construction material", uom="SET", req11=2, req50=5, horizon=H0, prio=CR, winter="Yes",
      validator="WASH referent", proc=LOCAL,
      basis="1 building-set per premises; burst pipes at -20 C disable WASH entirely.", comments="Code required.")
    R("D", "Freeze protection", "Heat-trace cable for critical water lines",
      itype="Equipment", uom="M", req11=50, req50=150, horizon=H1, prio=HI, winter="Yes",
      validator="WASH referent", proc=INTL,
      basis="~25 m per building on exposed runs - assumption pending survey.", comments="Code required.")
    R("D", "Winter PPE", "Winter PPE set: insulated parka, boots, gloves, hat",
      itype="PPE", uom="SET", req11=12, req50=55, match=["~RAIN SUIT", "ALIFVEST3LL"],
      horizon=H0, prio=CR, winter="Yes", consum="Mixed", cycle="3 y",
      validator="Log Manager", proc=LOCAL, lead="Local - before Nov",
      basis="1 set per staff member + 10% sizing spare (11->12, 50->55). Stock holds only 1 rain suit + 6 light vests.",
      comments="Code required. Drivers/guards first.")
    R("D", "Winter bedding", "Winter duvet + thermal blanket set per bed",
      itype="Equipment", uom="SET", req11=15, req50=60, horizon=H0, prio=HI, winter="Yes",
      validator="Log Manager", proc=LOCAL,
      basis="1 per bed + 30% guest/contingency. The 137 survival blankets in Grey stock are emergency foil - not bedding.",
      comments="Code required.")
    R("D", "Snow removal", "Snow shovels, ice scrapers, grit spreader",
      itype="Tool", uom="SET", req11=6, req50=12, match=["~SHOVEL WITH HANDLE"],
      horizon=H0, prio=HI, winter="Yes", validator="Log Manager", proc=LOCAL,
      basis="2 per premises + 1 per vehicle; 1 shovel in LOG stock.", comments="Code required for the balance.")
    R("D", "De-icing", "Road salt / grit, bagged",
      itype="Consumable", uom="KG", req11=300, req50=800, horizon=H0, prio=ME, winter="Yes",
      consum="Consumable", cycle="Seasonal", validator="Log Manager", proc=LOCAL,
      basis="~50 kg/month/premises x 3 winter months.", comments="Code required (local).")
    R("D", "Vehicle cold-start", "Engine block heater / battery blanket per vehicle+genset",
      itype="Equipment", req11=5, req50=10, horizon=H1, prio=ME, winter="Yes",
      validator="Fleet referent", proc=INTL,
      basis="3 vehicles (A2) + 2 gensets. Depends on parking with mains supply.", comments="Code required.")
    R("D", "Winter fuel", "Diesel anti-gel additive (winter operation)",
      itype="Chemical", uom="L", req11=20, req50=50, horizon=H0, prio=HI, winter="Yes",
      consum="Consumable", storage="Flammable store", hazmat="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="Dose ~1:1000 for ~20 000 l winter diesel throughput - assumption on consumption.",
      comments="Code required. Verify local winter-diesel availability first - additive may be unnecessary.")
    R("D", "Coolant", "Coolant-antifreeze -30/-40 C, 5 l can",
      itype="Chemical", uom="PCE", req11=8, req50=15, match=["TVECZTJ0051"],
      horizon=H0, prio=HI, winter="Yes", consum="Consumable", storage="Chemical store", hazmat="Yes",
      validator="Fleet referent", sstatus=CALC, conf="Medium", proc=LOCAL,
      basis="(3 vehicles + 2 gensets) x ~1.5 cans/y incl. flush reserve; 3 cans confirmed in LOG stock.",
      comments="Shared line for fleet + generators (see A-006).")
    R("D", "Snow chains", "Snow chains 750x16 cross-grip, pair",
      itype="Equipment", uom="PAIR", req11=6, req50=10, match=["TVEACHAI16P"],
      horizon=H0, prio=HI, winter="Yes", validator="Fleet referent", sstatus=CALC, conf="Medium",
      proc=INTL,
      basis="2 pairs per Land Cruiser x 3 vehicles (A2); 4 pairs confirmed in LOG stock.")
    R("D", "Temperature monitoring", "Room thermometer / thermo-hygrometer",
      itype="Equipment", req11=8, req50=20, match=["PCOLTHER8H-"], horizon=H0, prio=ME,
      winter="Yes", validator="Log Manager", proc=LOCAL,
      basis="1 per heated zone; 1 digital unit in LOG stock. (120 clinical thermometers in Grey are medical, L-013.)",
      comments="Code required for the balance.")
    R("D", "Winter contingency", "Vehicle winter emergency kit (blanket, shovel, tow ref, light)",
      itype="Equipment", uom="KIT", req11=3, req50=8, horizon=H0, prio=HI, winter="Yes",
      validator="Fleet referent", proc=LOCAL,
      basis="1 per vehicle (A2). Assembled from D-009/D-008 + M lines; kit line tracks completeness.",
      comments="Code required (kit assembled locally).")

    # ================= E. WASH =================
    R("E", "Water storage", "Water tank 1-2 m3 + stand, freeze-protected",
      itype="Equipment", req11=2, req50=6, horizon=H0, prio=HI, winter="Yes",
      validator="WASH referent", proc=LOCAL,
      basis="1 per premises for supply-cut contingency (municipal supply reliability unknown, gap #3).",
      comments="Code required. Insulated jacket or indoor placement mandatory (D-004 link).")
    R("E", "Water storage", "Water bladder 5-10 m3 (future clinic)",
      itype="Equipment", req50=2, horizon=H2, prio=ME, phc="Yes", tb="Yes",
      activity="Multiple", validator="WASH referent", proc=INTL,
      basis="Facility-level storage placeholder pending PHC/TB site design.", conf="Low",
      comments="Code required.")
    R("E", "Water treatment", "Chlorine product HTH 65-70% granules",
      itype="Chemical", uom="KG", req11=40, req50=100, horizon=H0, prio=HI,
      consum="Consumable", storage="Chemical store", hazmat="Yes",
      transport="Oxidiser cl. 5.1 - segregated storage, no air freight",
      validator="WASH referent", proc=INTL,
      basis="Batch treatment + surface disinfection ~3 kg/month now; none in stock.",
      comments="Code required.")
    R("E", "Water testing", "Pool tester + DPD1/phenol-red reagents",
      itype="Equipment", uom="SET", req11=2, req50=4,
      match=["CWATTESTLP1D", "CWATTESTLPPR", "~POOL TESTER"], horizon=H0, prio=ME,
      consum="Mixed", validator="WASH referent", sstatus=CONF_SRC, conf="High",
      basis="2000 reagent tabs confirmed in LOG stock; verify the tester device itself is present at handover.")
    R("E", "Water testing", "pH/conductivity/thermo meter (Hanna Combo)",
      itype="Equipment", req11=1, req50=2, match=["CWATTESTI9-"], horizon=H1, prio=ME,
      validator="WASH referent", sstatus=CONF_SRC, conf="High",
      basis="1 confirmed in LOG stock.")
    R("E", "Water testing", "Bacteriological field test kit (membrane filtration + incubator)",
      itype="Equipment", uom="KIT", req11=1, req50=2, match=["CWATTESTW5MF"],
      horizon=H1, prio=HI, validator="WASH referent", proc=INTL,
      basis="300 membrane filters confirmed in stock but no incubator/filtration unit - kit completes the capability.",
      comments="Code required for incubator unit.")
    R("E", "Pumping", "Water pump, surface/submersible + spares",
      itype="Equipment", req11=1, req50=3, cont=1, horizon=H1, prio=ME, winter="Yes",
      validator="WASH referent", proc=INTL,
      basis="1 duty for tank filling + 1 contingency (critical if municipal pressure fails). Prefilter for pump line confirmed in stock (E-008).",
      comments="Code required.")
    R("E", "Pre-filtration", "Centrifugal water prefilter 2.4-18 m3/h",
      itype="Equipment", req11=1, req50=2, match=["CWATFILT0CF"], horizon=H1, prio=LO,
      validator="WASH referent", sstatus=CONF_SRC, conf="High",
      basis="2 confirmed in LOG stock - covers requirement.")
    R("E", "Plumbing", "Plumbing repair set (PPR pipe, fittings, valves, tape)",
      itype="Construction material", uom="SET", req11=2, req50=4, match=["~HOSE CLAMPS"],
      horizon=H0, prio=HI, winter="Yes", consum="Consumable",
      validator="WASH referent", proc=LOCAL,
      basis="1 set per premises - winter burst-pipe response; only hose clamps in stock.",
      comments="Code required.")
    R("E", "Hygiene facilities", "Handwashing station (bucket-tap or stand)",
      itype="Equipment", req11=4, req50=12, horizon=H0, prio=ME, phc="Yes", tb="Yes",
      validator="WASH referent", proc=LOCAL,
      basis="2 per premises now; clinic scale-up with TB/PHC. None in stock.", comments="Code required.")
    R("E", "Sanitation", "Toilet/shower upgrade materials per premises",
      itype="Construction material", uom="SET", req11=2, req50=5, horizon=H1, prio=ME,
      validator="WASH referent", proc=LOCAL,
      basis="Condition of rented facilities unknown (gap #3) - provisional set per premises.",
      conf="Low", comments="Code required after survey.")
    R("E", "Drainage", "Drainage/soak-pit materials (gravel, pipe, grease trap)",
      itype="Construction material", uom="SET", req50=2, horizon=H2, prio=ME, phc="Yes",
      validator="WASH referent", proc=LOCAL,
      basis="Facility-level placeholder with PHC site.", conf="Low", comments="Code required.")
    R("E", "Cleaning equipment", "High-pressure cleaner 120 bar",
      itype="Equipment", req11=1, req50=1, match=["~HIGH PRESSURE CLEANER"], horizon=H1, prio=LO,
      validator="Log Manager", sstatus=CONF_SRC, conf="High",
      basis="1 confirmed in LOG stock.")
    R("E", "WASH PPE", "WASH PPE set: rubber gloves, apron, boots, goggles",
      itype="PPE", uom="SET", req11=4, req50=10, match=["~GLOVES CLEANING"],
      horizon=H0, prio=ME, consum="Mixed", validator="WASH referent", proc=LOCAL,
      basis="1 set per cleaner (3) + spare; only cleaning gloves in stock.",
      comments="Code required for full sets.")

    # ================= F. WASTE MANAGEMENT =================
    R("F", "Segregation", "Pedal bin set 3-stream (general/infectious/organics)",
      itype="Equipment", uom="SET", req11=4, req50=15, match=["~RUBBISH BIN"],
      horizon=H0, prio=ME, tb="Yes", phc="Yes", validator="WASH referent", proc=LOCAL,
      basis="2 sets per premises now; clinical scale-up with TB/PHC. Only 12 l steel bins in stock (partial).",
      comments="Code required.")
    R("F", "Segregation", "Waste bags colour-coded (black/yellow/red)",
      itype="Consumable", uom="ROLL", req11=20, req50=80, horizon=H0, prio=ME,
      consum="Consumable", validator="WASH referent", proc=LOCAL,
      basis="~2 rolls/premises/month planning ratio.", comments="Code required.")
    R("F", "Sharps", "Sharps container 3-5 l cardboard",
      itype="Consumable", match=["SINSCONT5C-"], horizon=H1, prio=HI,
      tb="Yes", phc="Yes", mob="Yes", activity="Multiple", consum="Consumable",
      dept="Medical", validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="1119 in Grey stock - quantity driven by TB/PHC patient load; medical team to quantify.",
      comments="Medical/Biomed validation required.")
    R("F", "Sharps", "Sharps container 15 l cardboard",
      itype="Consumable", match=["SINSCONT15C"], horizon=H1, prio=ME,
      tb="Yes", phc="Yes", activity="Multiple", consum="Consumable",
      dept="Medical", validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="100 in Grey stock.", comments="Medical/Biomed validation required.")
    R("F", "Sharps", "Reusable sharps container 1.2 l",
      itype="Equipment", match=["SINSCONT1R-"], horizon=H1, prio=ME,
      tb="Yes", phc="Yes", mob="Yes", activity="Multiple",
      dept="Medical", validator="Medical referent (PMR)", vstatus=MED, sstatus=CONF_SRC,
      basis="25 in Grey stock.", comments="Medical/Biomed validation required.")
    R("F", "Treatment", "Medical waste incinerator (Addfield MP class or equivalent)",
      itype="Asset", req50=1, match=["CWASINCI00008", "CWASINCI00009", "~BRAIDED HOSE"],
      horizon=H1, prio=HI, tb="Yes", phc="Yes", activity="Multiple", winter="No",
      validator="WASH referent", proc=INTL, lead="16+ wk",
      basis="Required before TB clinical activity generates infectious waste. Incinerator spares (thermometer, thermocouple, hose) confirmed in LOG stock - suggests a unit exists or was planned (TBC, gap #1).",
      comments="Code required for the unit. Site permit + emissions rules to check (REG).", vstatus=REG)
    R("F", "Treatment", "Ash pit construction + ash handling tools",
      itype="Construction material", uom="SET", req50=1, horizon=H2, prio=ME, tb="Yes",
      validator="WASH referent", proc=LOCAL,
      basis="Follows incinerator commissioning.", comments="Code required.")
    R("F", "Collection", "Waste trolley / wheelie bin 120-240 l",
      itype="Equipment", req11=2, req50=8, horizon=H1, prio=LO,
      validator="WASH referent", proc=LOCAL,
      basis="1 per premises now.", comments="Code required.")
    R("F", "Storage", "Temporary waste storage: fenced + roofed enclosure",
      itype="Construction material", uom="SET", req11=1, req50=3, horizon=H1, prio=ME,
      validator="WASH referent", proc=LOCAL,
      basis="1 per site generating waste awaiting treatment.", comments="Code required.")
    R("F", "Pathological", "Placenta pit / pathological waste arrangement",
      itype="Construction material", uom="SET", req50=1, horizon=H5, prio=ME, mat="Yes",
      activity="Maternity", dept="Medical", validator="Medical referent (PMR)", vstatus=MED,
      basis="Only if maternity activity confirmed.", conf="Low",
      comments="Medical/Biomed validation required.")
    R("F", "Spill response", "Spill kit chemical/hydrocarbon (absorbent, PPE, disposal bags)",
      itype="Equipment", uom="KIT", req11=2, req50=4, horizon=H0, prio=HI, hazmat="Yes",
      validator="Log Manager", proc=INTL,
      basis="1 at fuel store + 1 at genset/workshop; none in stock.", comments="Code required.")
    R("F", "Signage/records", "Waste-zone signage + waste tracking register",
      itype="Consumable", uom="SET", req11=1, req50=3, horizon=H1, prio=LO,
      consum="Consumable", vstatus=NOTREQ, proc=LOCAL,
      basis="1 set per waste zone; print/produce locally.", comments="Code required.")
