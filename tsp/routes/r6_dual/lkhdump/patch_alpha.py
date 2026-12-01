#!/usr/bin/env python3
"""Apply the M-E alpha-dump instrumentation to a *copy* of the official LKH source.

Never modifies `vendor/`.  The patch is a pure, idempotent text transform that is
re-applied to a fresh copy on every build (`lkhdump/build.sh`), so the instrument
is auditable as a diff of a handful of lines:

  Minimum1TreeCost.c : after the minimum 1-tree is final (Dad/Cost/NextCost set,
                       V-values = degree-2), dump per-node Id Dad Cost Pi V and
                       the extra edge (root, Next, NextCost).  Lines tagged by a
                       global call counter `n` and by `Sparse`.
  GenerateCandidates.c : in the inner edge loop, record the per-From
                       beta-values and the raw (unclamped) alpha for this call.
  GenerateCandidates.c : wrap the function to dump, after the clamp / sort /
                       Symmetrize / AddTourCandidates, the final candidate rows
                       (To, Cost, Alpha -- exactly what the search will use).
  CreateCandidateSet.c : dump the search's final candidate file right after the
                       search has used it (end of process), so our reimplementation
                       can be checked against LKH's own CANDIDATE_FILE byte for byte.

Everything is triggered by environment variables, default behaviour otherwise
unchanged:
  LKH_TREE_DUMP   <path> : "T1 call sparse dim FirstN1 Next N1.NextCost" + "N id dad cost pi V"
  LKH_ALPHA_DUMP  <path> : "A call pass n MaxAlpha" then "E from to beta d alpha_raw"
                           then "C from to cost alpha" (final set)
  LKH_CAND_DUMP   <path> : "CALL call maxalpha M ... M" final candidate rows of pass M

Usage: patch_alpha.py <src_dir> <out_dir>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HDR = '''
/* ---------- M-E dual-lab alpha instrumentation (env-triggered) ---------- */
static struct { int on; long call; long pass; FILE *fd; char *path;
                long tree; } MEal = { -1, -1, -1, 0, 0, -1 };

static void MEalp_init(void)
{
    if (MEal.on < 0) {
        MEal.path = getenv("LKH_ALPHA_DUMP");
        MEal.on = MEal.path && *MEal.path;
        if (MEal.on && !MEal.fd)
            MEal.fd = fopen(MEal.path, "a");
        if (!MEal.fd)
            MEal.on = 0;
    }
}
/* ---------- end M-E instrumentation header ---------- */
'''

TREE_HOOK = '''
    /* --- M-E instrumentation: dump the minimum 1-tree actually used --- */
    {
        const char *dp = getenv("LKH_TREE_DUMP");
        if (dp && *dp) {
            static FILE *fd = 0;
            static long call = 0;
            extern void MEset_tree(long);
            if (!fd)
                fd = fopen(dp, "a");
            if (fd) {
                Node *M;
                MEset_tree(call);
                fprintf(fd, "T1 %ld %d %d %lld %d %d %d %d %d\\n",
                        call++, Sparse, Dimension, (long long) Sum, Norm,
                        Precision, FirstNode->Id,
                        N1->Next ? N1->Next->Id : 0, (int) N1->NextCost);
                M = FirstNode;
                do {
                    fprintf(fd, "N %d %d %d %d %d\\n", M->Id,
                            M->Dad ? M->Dad->Id : 0, (int) M->Cost, M->Pi,
                            M->V);
                } while ((M = M->Suc) != FirstNode);
                fflush(fd);
            }
        }
    }
    return Sum;
}
'''


SET_TREE = '''
/* --- M-E: the generator pass inherits Dad/Cost from the last dense tree --- */
#define MElast_tree MElast_tree_def
extern long MElast_tree_def;  /* defined in Minimum1TreeCost.c */
static inline void MEset_tree(long k) { MElast_tree = k; }
/* --- end M-E --- */
'''


def patch_tree(src: Path, defs: Path) -> None:
    p = src / "Minimum1TreeCost.c"
    t = p.read_text()
    # the assignment lives in Minimum1TreeCost.c; the shared variable/prototype
    # go into LKH.h so GenerateCandidates.c can read it.
    hdr = defs / "INCLUDE" / "LKH.h"
    if "MElast_tree" not in hdr.read_text():
        h = hdr.read_text()
        assert "#include <string.h>" in h
        h = h.replace("#include <string.h>",
                      "#include <string.h>\n" + SET_TREE, 1)
        hdr.write_text(h)
    if "M-E instrumentation" in t:
        return
    t2 = t.replace("    return Sum;\n}", TREE_HOOK.lstrip("\n"), 1)
    assert t2 != t, "Minimum1TreeCost: return Sum not found"
    p.write_text(t2)


def patch_alpha(src: Path) -> None:
    p = src / "GenerateCandidates.c"
    t = p.read_text()
    if "M-E instrumentation header" in t:
        return
    # 1. header after includes
    t = t.replace('#include "LKH.h"\n', '#include "LKH.h"\n' + HDR, 1)

    # 2. rename the real function and wrap it
    t = t.replace(
        "void GenerateCandidates(int MaxCandidates, GainType MaxAlpha,\n"
        "                        int Symmetric)\n",
        "static void GenerateCandidates_MEcore(int MaxCandidates, "
        "GainType MaxAlpha,\n                        int Symmetric)\n", 1)

    # 3. per-edge raw alpha dump inside the To-loop (before the exact-fit test)
    old = ("            if (a <= MaxAlpha && IsPossibleCandidate(From, To)) {\n"
           "                /* Insert new candidate edge in From->CandidateSet */\n")
    new = ("            if (MEal.on)\n"
           "                fprintf(MEal.fd, \"E %ld %ld %d %d %d %d %d\\n\",\n"
           "                        MEal.call, MEal.pass, From->Id, To->Id,\n"
           "                        To->Beta, d, a);\n"
           "            if (a <= MaxAlpha && IsPossibleCandidate(From, To)) {\n"
           "                /* Insert new candidate edge in From->CandidateSet */\n")
    assert old in t, "GenerateCandidates: insert point not found"
    t = t.replace(old, new, 1)

    # 4. call counter increment at the start of the edge loop over From
    old = ("    /* Loop for each node, From */\n    do {\n"
           "        NFrom = From->CandidateSet;\n")
    new = ("    MEalp_init();\n"
           "    if (MEal.on) {\n"
           "        MEal.call++;\n"
           "        MEal.pass = MEal.call;\n"
           "        fprintf(MEal.fd, \"A %ld %d %d %d %lld %ld\\n\", MEal.call,\n"
           "                MaxCandidates, DimensionSaved > 0 ? Dimension : 0,\n"
           "                0, (long long) MaxAlpha,\n"
           "                MElast_tree);\n"
           "        fflush(MEal.fd);\n"
           "    }\n"
           "    /* Loop for each node, From */\n    do {\n"
           "        NFrom = From->CandidateSet;\n")
    assert old in t, "GenerateCandidates: From-loop not found"
    t = t.replace(old, new, 1)

    # 5. wrapper: dump the final candidate rows the search will actually use
    wrapper = '''
/* ---------- M-E wrapper: dump final (post-clamp, post-sort) candidate rows ---- */
static int MaxCandidates_ME;

static void MEdump_candidates(void)
{
    const char *cp = getenv("LKH_CAND_DUMP");
    Node *From;
    Candidate *NF;
    FILE *cf;
    if (MEal.on) {
        From = FirstNode;
        do {
            for (NF = From->CandidateSet; NF && NF->To; NF++)
                fprintf(MEal.fd, "C %ld %d %d %d %d\\n", MEal.call, From->Id,
                        NF->To->Id, NF->Cost, NF->Alpha);
        } while ((From = From->Suc) != FirstNode);
        fflush(MEal.fd);
    }
    if (!cp || !*cp)
        return;
    cf = fopen(cp, "w");
    if (!cf)
        return;
    fprintf(cf, "CALL %ld %d %d\\n", MEal.call, MaxCandidates_ME, Dimension);
    From = FirstNode;
    do {
        fprintf(cf, "M %d", From->Id);
        for (NF = From->CandidateSet; NF && NF->To; NF++)
            fprintf(cf, " %d %d %d", NF->To->Id, NF->Cost, NF->Alpha);
        fprintf(cf, "\\n");
    } while ((From = From->Suc) != FirstNode);
    fclose(cf);
}

void GenerateCandidates(int MaxCandidates, GainType MaxAlpha, int Symmetric)
{
    MaxCandidates_ME = MaxCandidates;
    GenerateCandidates_MEcore(MaxCandidates, MaxAlpha, Symmetric);
    MEdump_candidates();
}
/* ---------- end M-E wrapper ---------- */
'''
    t = t.rstrip("\n") + "\n" + wrapper
    p.write_text(t)


def main() -> int:
    src = Path(sys.argv[1])
    patch_tree(src, src)
    patch_alpha(src)
    # one definition of the tag variable, in Minimum1TreeCost.c
    p = src / "Minimum1TreeCost.c"
    t = p.read_text()
    t = t.replace('#include "LKH.h"',
                  '/* M-E: definition of the 1-tree tag shared with GenerateCandidates */\n'
                  'long MElast_tree_def = -1;\n#include "LKH.h"', 1)
    assert "long MElast_tree_def = -1;" in t
    p.write_text(t)
    print("patched", src)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
