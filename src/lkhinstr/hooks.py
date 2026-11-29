"""Hook insertion for the instrumented LKH-3 build.

Kept in `src/lkhinstr/` (not applied to the reference tree) so that the
reference build stays byte-identical to the derivation script's output.  The
profiled build copies the reference tree first, then calls `apply(tree)`.
"""
from __future__ import annotations

import re
from pathlib import Path

# (file, signature regex, counter macro) — hooks only at module boundaries.
HOOKS = [
    ("CreateCandidateSet.c", r"void CreateCandidateSet\s*\(\s*\)", "INSTR_ASCENT"),
    ("GenerateCandidates.c", r"void GenerateCandidates\s*\(", "INSTR_CANDIDATES"),
    ("ChooseInitialTour.c", r"void ChooseInitialTour\s*\(\s*\)", "INSTR_INITIAL_TOUR"),
    ("LinKernighan.c", r"GainType LinKernighan\s*\(\s*\)", "INSTR_LOCAL_SEARCH"),
    ("MergeWithTourGPX2.c", r"GainType MergeWithTourGPX2\s*\(\s*\)", "INSTR_MERGE"),
    ("Penalty_CVRP.c", r"GainType Penalty_CVRP\s*\(\s*\)", "INSTR_PENALTY"),
    ("Penalty_CVRPTW.c", r"GainType Penalty_CVRPTW\s*\(\s*\)", "INSTR_PENALTY"),
]


def _function_body(text: str, sig: str) -> tuple[int, int]:
    """Return (open_brace, close_brace) indices of the function matching ``sig``."""
    m = re.search(sig, text)
    if not m:
        raise SystemExit(f"signature not found: {sig}")
    brace = text.index("{", m.end())
    depth = 0
    for j in range(brace, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return brace, j
    raise SystemExit(f"unbalanced braces in function matching {sig}")


def _wrap_function(text: str, sig: str, counter: str) -> str:
    """Time a function correctly even though it has early ``return``s.

    LKH's search functions return from the middle of their body, so a single
    closing ``INSTR_TOCK`` would only run on the fall-through path (this exact
    bug made local search report 0 s).  Each ``return`` inside the function is
    rewritten to record the elapsed time first.
    """
    brace, close = _function_body(text, sig)
    tok = "instr_tok_" + counter.lower().removeprefix("instr_")
    body = text[brace + 1: close]
    # rewrite `return X;` -> `{ INSTR_TOCK(...); return X; }` (and bare `return;`)
    body = re.sub(r"return\s*([^;]*);",
                  lambda m: ("{ INSTR_TOCK(%s, %s); return %s; }"
                             % (counter, tok, (" " + m.group(1).strip()) if m.group(1).strip() else "")),
                  body)
    head = f"\n    long long {tok} = INSTR_TICK({counter});\n"
    # a void function may simply fall off the end without any `return`
    tail = "" if "INSTR_TOCK" in body else f"\n    INSTR_TOCK({counter}, {tok});\n"
    return text[: brace + 1] + head + body + tail + text[close:]


# --------------------------------------------------------------------------- #
# contract counters (experiment B): classify every CVRP penalty call
# --------------------------------------------------------------------------- #
def _instrument_penalty_cvrp(text: str) -> str:
    """Count route walks and classify accept / reject / early-exit.

    The function body is renamed to ``Penalty_CVRP_Counted`` and wrapped by a
    new ``Penalty_CVRP`` that keeps its own route-walk count.  Measured work is
    the per-route loop head (one entry per route) and the per-node statements in
    the inner loop.  Classification uses LKH's own acceptance test on the value
    the original function returns, so it cannot drift from the search.
    """
    head = re.search(r"GainType Penalty_CVRP\(\)(\s*)\{", text)
    if not head:
        raise SystemExit("Penalty_CVRP definition not found")
    text = (text[:head.start()] + "GainType Penalty_CVRP_Counted()" + head.group(1) + "{"
            + text[head.end():])
    # per-route loop head: `do { CurrentRoute = N;` -> count one route entry
    assert "        CurrentRoute = N;\n" in text, "route loop head changed"
    text = text.replace("        CurrentRoute = N;\n",
                        "        CurrentRoute = N; ++Contract_ScanRoutes;\n", 1)
    # per-node walk: the Size increment runs once per customer
    assert "            ++Size;\n" in text, "Size increment changed"
    text = text.replace("            ++Size;\n",
                        "            ++Size; ++Contract_ScanUnits;\n", 1)
    # early exits: every `return CurrentPenalty + (CurrentGain > 0);` after the
    # bound test is an early exit; mark them before renaming the return sites
    text = text.replace(
        "            StartRoute = CurrentRoute;\n"
        "            return CurrentPenalty + (CurrentGain > 0);",
        "            StartRoute = CurrentRoute;\n"
        "            Contract_Total.early_exit++;\n"
        "            return CurrentPenalty + (CurrentGain > 0);")
    text += """
/* Contract wrapper: measurement only, see src/lkhinstr/Contract.h */
GainType Penalty_CVRP()
{
    GainType P;
    Contract_ScanRoutes = Contract_ScanUnits = 0;
    P = Penalty_CVRP_Counted();
    Contract_Total.calls++;
    Contract_Total.route_entries += Contract_ScanRoutes;
    Contract_Total.units_walked += Contract_ScanUnits;
    if (P < CurrentPenalty || (P == CurrentPenalty && CurrentGain > 0))
        Contract_Total.accepted++;
    else
        Contract_Total.rejected++;
    return P;
}
"""
    return text


def apply(tree: Path) -> list[str]:
    """Insert hooks into a copy of the reference tree; returns touched files."""
    src = tree / "SRC"
    touched = []
    for fname, sig, counter in HOOKS:
        p = src / fname
        t = p.read_text()
        if "INSTR_TICK" in t:
            continue
        if '#include "lkhinstr.h"' not in t:
            t = t.replace('#include "LKH.h"', '#include "LKH.h"\n#include "lkhinstr.h"', 1)
        p.write_text(_wrap_function(t, sig, counter))
        touched.append(fname)
    # Constraint-contract counters (experiment B); optional.
    p = src / "Penalty_CVRP.c"
    t = p.read_text()
    if '#include "Contract.h"' not in t:
        t = t.replace('#include "LKH.h"', '#include "LKH.h"\n#include "Contract.h"', 1)
    p.write_text(_instrument_penalty_cvrp(t))
    touched.append("Penalty_CVRP.c(contract)")

    main = src / "LKHmain.c"
    t = main.read_text()
    t = t.replace('#include "BIT.h"', '#include "BIT.h"\n#include "lkhinstr.h"\n#include "Contract.h"', 1)
    t = t.replace("    ReadParameters();",
                  "    instrumentation_init();\n    contract_init();\n    ReadParameters();", 1)
    # contract counts must land in the SINTEF solution file, which is written
    # at the end of main; append right after it
    t = t.replace('    printff("\\n");\n    return EXIT_SUCCESS;',
                  '    instrumentation_report();\n    contract_finish();\n'
                  '    printff("\\n");\n    return EXIT_SUCCESS;', 1)
    main.write_text(t)
    touched.append("LKHmain.c")
    mk = src / "Makefile"
    m = mk.read_text().replace("MergeWithTourGPX2.o gpx.o", "MergeWithTourGPX2.o gpx.o Instrumentation.o Contract.o")
    mk.write_text(m)
    return touched
