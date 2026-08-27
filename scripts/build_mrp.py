"""Build output/MSF_Mission_Material_Requirements_Plan.xlsx (21 sheets).
Sources are read-only; nothing in input/ is touched."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mrp import core
from mrp import data_a_f, data_g_m
from mrp import render, render2


def main():
    data_a_f.build()
    data_g_m.build()
    wb, F = render.render()
    render2.exec_summary(wb, F)
    render2.assumptions(wb, F)
    render2.traceability(wb, F)

    # order sheets by their numeric prefix and open on the executive summary
    wb.worksheets_objs.sort(key=lambda w: w.name)
    for w in wb.worksheets_objs:
        if w.name == "01_Executive_Summary":
            w.activate()
    wb.close()

    n = len(core.LINES)
    print("WROTE:", render.OUT)
    print("  requirement lines :", n)
    by_ws = {}
    for x in core.LINES:
        by_ws[x["ws"]] = by_ws.get(x["ws"], 0) + 1
    print("  per workstream    :", " ".join("%s=%d" % kv for kv in sorted(by_ws.items())))
    print("  immediate lines   :", sum(1 for x in core.LINES if x["horizon"] == core.H0))
    print("  critical lines    :", sum(1 for x in core.LINES if x["prio"] == core.CR))
    print("  med/biomed valid. :", sum(1 for x in core.LINES if x["vstatus"] == core.MED))
    print("  matched stock     :", sum(1 for x in core.LINES if x["codes"]),
          "lines carry inventory matches")
    um = core.unmatched_inventory()
    print("  unmatched stock   : %d of 965 lines (EUR %.2f)"
          % (len(um), sum(x["val"] for x in um)))
    if core.MATCH_WARNINGS:
        print("  MATCH WARNINGS:")
        for w in core.MATCH_WARNINGS:
            print("   -", w)


if __name__ == "__main__":
    main()
