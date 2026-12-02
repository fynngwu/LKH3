# F4-RE-001 — fb_bad_fraction(T, k)

- **Feature id:** F4-RE-001
- **Route / owner:** RE / re
- **Meaning:** fraction of the n windows (k+1 consecutive tour vertices) whose own path is not a
  shortest Hamiltonian path on the window's vertex set (D4-RE-001 (B)).
- **Computation:** exact Held–Karp over each window; O(n·2^k·k²); integer distances; exact ties.
- **Cost:** 1.4 s for n = 1 291 at k = 11 on one core (measured, `kwindow_dp.c`).
- **Evidence / predictive content:** orders tours WITHIN an instance (d1291: optimum 8.4 % < 60 s
  13.5 % < 1 s 16.9 %, pooled k = 8..16; E4-RE-001). Instance-scale depends on geometry
  (pr1002 optimum 39.8 %, fl1400 40.5 %) ⇒ must be standardised within instance.
- **Use:** rank / target selection for the ALG4-RE-001 polish. Never a cross-instance threshold.
