"""run_all — regenerates every table quoted in the A3 records, unbuffered.

    cd <repo> && PYTHONPATH=. .venv/bin/python -u -m tsp.routes.r5_a3.run_all [CELL...]

Cells: L (lemma verification), A (S1 vs S2), B (per-block loss n=6..8),
C (problem-level loss n=12..16), D (predictability), E (monotonicity),
F (split landscape), S (strategies + adaptive cycling).
"""
import sys
import time

from tsp.routes.r5_a3 import a3exp

CELLS = dict(A=a3exp.cellA, B=a3exp.cellB, C=a3exp.cellC, D=a3exp.cellD,
             E=a3exp.cellE, F=a3exp.cellF)


def main(argv):
    which = argv or ["L", "A", "B", "C", "D", "E", "F"]
    t0 = time.time()
    for w in which:
        t = time.time()
        if w == "L":
            from tsp.routes.r5_a3 import a3lemma
            s = a3lemma.sweep()
            print("=== L5-A3-001: L1/L2/L3 verification ===")
            print("instances %d ; L1+L2 ok %d ; L3 ok %d ; sub-cycle degenerate %d ; violations %d"
                  % (s["instances"], s["L1"], s["L3"], s["deg"], len(s["bad"])))
        elif w == "S":
            from tsp.routes.r5_a3 import a3strat
            a3strat.main([])
        else:
            CELLS[w]()
        print("--- cell %s done in %.1fs ---\n" % (w, time.time() - t), flush=True)
    print("total %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1:])
