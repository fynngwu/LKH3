"""Route R4-AT — component space of LKH3, verified against vendor/builds/r4-src/SRC.

Each entry: binary toggles (off = repository default), the file:line where the
parameter takes effect, and the plausible range. `live` records whether the
toggle actually changes the executed code path in this build; a component that
is unreachable in the default configuration is marked `inert` and is NOT a
candidate for attribution until another component turns it on.
"""
from __future__ import annotations

COMPONENTS = {
    # ---- in the main 2^6 game -------------------------------------------------
    "CAND": dict(
        off={}, on={"CANDIDATE_SET_TYPE": "QUADRANT"},
        evidence=[
            "CreateCandidateSet.c:47-66 (QUADRANT/NN branch: Candidate sets from a "
            "k-d-tree quadrant search, Ascent() never called, all alpha = 1)",
            "CreateCandidateSet.c:78-80 (ALPHA branch: pi = 0 then Cost = Ascent())",
        ],
        range="ALPHA | QUADRANT | DELAUNAY | NN",
        live=True,
        note="structural: QUADRANT skips Ascent entirely -> any ascent component "
             "is physically inert in that half of the design (planned interaction)",
    ),
    "K": dict(
        off={}, on={"MAX_CANDIDATES": "8"},
        evidence=[
            "CreateCandidateSet.c:149 GenerateCandidates(MaxCandidates, ...) / :146 OrderCandidateSet",
            "GenerateCandidates.c:55-58 (array of MaxCandidates+1 per node), :113, :142",
            "AdjustCandidateSet.c (alpha reset after an improving trial)",
        ],
        range="1..20 (E4-RK-001: admission saturated at k>=5)",
        live=True,
        note="pairwise-candidate array; k>0 always",
    ),
    "MOVE": dict(
        off={}, on={"MOVE_TYPE": "3"},
        evidence=[
            "ReadProblem.c:766-769 (BestMove = BestOptMove[MoveType] when PatchingC == 0)",
            "BestKOptMove.c:35 (K = MoveType) for the recursive generator",
        ],
        range="2,3,4,5,(>5 -> recursive BestKOptMove)",
        live=True,
        note="5-opt (default) vs 3-opt breadth",
    ),
    "KICK": dict(
        off={}, on={"KICK_TYPE": "5", "KICKS": "1"},
        evidence=[
            "ChooseInitialTour.c:38-42 (KickType>0 && Kicks>0 && Trial>1 -> "
            "KSwapKick(KickType) on the best tour, trial construction skipped)",
            "LinKernighan.c:84, :122 (activation of nodes off the best tour is "
            "switched off once kicks are on)",
            "ReadParameters.c:513 (default KickType = 0 => no kick at all)",
        ],
        range="KickType 0..5, Kicks 1..~20",
        live=True,
        note="default LKH3 performs NO kick: every trial is a fresh construction",
    ),
    "ASC": dict(
        off={}, on={"R4_ASCENT_FRAC": "0.4"},
        evidence=[
            "Ascent.c:95-96 (R4Cap = R4AscentFrac*TimeLimit - elapsed; ascent stops early)",
            "ReadParameters.c:1141-1146 (parameter, default 1.0)",
        ],
        range="(0,1]",
        live=True,
        note="Round-4 patch 0002; inert when CAND = QUADRANT (no Ascent call)",
    ),
    "PATCH": dict(
        off={}, on={"PATCHING_C": "2"},
        evidence=[
            "ReadProblem.c:750-759 (PatchingC>0 -> BestMove = BestKOptMove; "
            "NonsequentialMoveType = K + PatchingC + PatchingA - 1)",
            "PatchCycles.c:48 (M > PatchingC -> no patch)",
            "BestKOptMove.c:139-144 (patching candidate test)",
        ],
        range="PatchingC 0,2,3; PatchingA clamped by ReadProblem.c:750-751",
        live=True,
        note="with the default PatchingC = 0 the patching code is unreachable: "
             "the toggle also switches the move generator to the recursive one",
    ),
    # ---- measured outside the game (response curves only) ---------------------
    "INIT": dict(
        off={}, on={"INITIAL_TOUR_ALGORITHM": "GREEDY"},
        evidence=["ChooseInitialTour.c:44-60 (algorithm dispatch, trial 1 only)"],
        range="WALK | GREEDY | NEAREST_NEIGHBOR | BORUVKA",
        live=True,
        note="first trial only; small by construction",
    ),
    "TRIALS": dict(
        off={}, on={"MAX_TRIALS": "40"},
        evidence=["FindTour.c:43,51 (loop bound), FindTour.c:52-55 (time check "
                  "only between trials)"],
        range="1..inf",
        live=True,
        note="binds only when preprocessing is cheap (CAND=QUADRANT)",
    ),
}

# ---- components recorded as inert in the default configuration ----------------
INERT = {
    "PATCH(alone)": "PatchCycles is unreachable while PatchingC = 0 (ReadProblem.c:746-759)",
    "NONSEQUENTIAL": "NonsequentialMoveType is derived from the other parameters "
                     "(ReadProblem.c:752-754); it is not independently settable in TSP",
    "SUBSEQUENT_MOVE_TYPE": "forced equal to MoveType when 0 (ReadProblem.c:742-744)",
}


def toggles_dict(names) -> dict:
    """Map a set of component names to an LKH parameter dict."""
    params: dict[str, str] = {}
    for nm in names:
        params.update(COMPONENTS[nm]["on"])
    return params


def config_from_bits(bits: str) -> tuple[str, dict]:
    """bits like '101010' over COMPONENT_ORDER -> (S-str, params)."""
    on = {nm for b, nm in zip(bits, COMPONENT_ORDER) if b == "1"}
    return ",".join(sorted(on)) or "-", toggles_dict(on)


COMPONENT_ORDER = ["CAND", "K", "MOVE", "KICK", "ASC", "PATCH"]
