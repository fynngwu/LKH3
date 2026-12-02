#!/usr/bin/env python3
"""Retired EXT1 LP driver; forwards bounded CLI checks to Round 3 exactlp.

The historical lpthresh.json remains an archive of pre-audit float output,
not proof. The old internal Python API is retired. --quick and --selftest are
accepted by exactlp; an unqualified invocation now uses its bounded --all grid.
"""
from exactlp import main

if __name__ == "__main__":
    main()
