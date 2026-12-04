"""Probe driver (Round-6 B4): coarse-zero census on two dev instances.

STATUS 2026-12-04: NOT COMPLETED.  The driver runs under `-m` in this session but
every completed invocation returned no output file and no stdout (see
research/routes/B4/REPORT.md section "Probes").  The instrument below is kept as a
specification; it is NOT evidence and no number from it is cited.

    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.coarsezero --selftest
    OMP_NUM_THREADS=1 .venv/bin/python -m tsp.routes.r6_b4.coarsezero --json <path>
"""
