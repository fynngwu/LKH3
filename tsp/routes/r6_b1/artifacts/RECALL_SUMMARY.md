| instance | graph | |E| | recall_edges | recall_cost |
|---|---|---|---|---|
| u1k | KNN5 | 3016 | 0.9780 | 0.94677 |
| u1k | KNN10 | 5810 | 0.9990 | 0.99705 |
| u1k | DEL | 2978 | 0.9900 | 0.98077 |
| u1k | YAO5 | 3113 | 0.9730 | 0.96015 |
| u1k | UYAO5 | 3109 | 0.9760 | 0.95960 |
| u1k | THETA5 | 4135 | 0.9980 | 0.99508 |
| u1k | GATE_sA (s=39.97, 15931 pairs) | 15931 | 0.2150 | 0.23997 |
| u1k | GATE_sB (s=0.20, 815 pairs) | 815 | 0.1480 | 0.14626 |
| c1k | KNN5 | 3175 | 0.9750 | 0.81356 |
| c1k | KNN10 | 6308 | 0.9870 | 0.83702 |
| c1k | DEL | 2979 | 0.9920 | 0.96551 |
| c1k | YAO5 | 3026 | 0.9570 | 0.81924 |
| c1k | UYAO5 | 3012 | 0.9640 | 0.82215 |
| c1k | THETA5 | 4097 | 0.9930 | 0.86657 |
| c1k | GATE_sA (s=39.97, 17347 pairs) | 17347 | 0.2050 | 0.33363 |
| c1k | GATE_sB (s=0.20, 708 pairs) | 708 | 0.1400 | 0.11688 |
| g1k | KNN5 | 2736 | 0.9990 | 0.99854 |
| g1k | KNN10 | 5363 | 1.0000 | 1.00000 |
| g1k | DEL | 2960 | 0.9990 | 0.99858 |
| g1k | YAO5 | 2889 | 0.9920 | 0.98925 |
| g1k | UYAO5 | 2901 | 0.9960 | 0.99448 |
| g1k | THETA5 | 3391 | 0.9990 | 0.99858 |
| g1k | GATE_sA (s=0.20, 446 pairs) | 446 | 0.0970 | 0.08741 |
| g1k | GATE_sB (s=0.20, 446 pairs) | 446 | 0.0970 | 0.08741 |

| instance | graph | 2opt all-in-G | OPT in G | median adm_k (KNN) |
|---|---|---|---|---|
| u1k | DEL | 0/8 | 0/8 | 4 |
| u1k | THETA5 | 0/8 | 0/8 | 4 |
| c1k | DEL | 0/8 | 0/8 | 5 |
| c1k | THETA5 | 0/8 | 0/8 | 5 |
| g1k | DEL | 0/8 | 0/8 | 4 |
| g1k | THETA5 | 0/8 | 0/8 | 4 |

# B1 probe artifact — admission sweep (confounded; see K6-B1-004 §13)

| instance | graph | 2opt all-in-G | OPT in G | median adm_k (KNN) |
|---|---|---|---|---|
| u1k | DEL | 0/8 | 0/8 | 4 |
| u1k | THETA5 | 0/8 | 0/8 | 4 |
| c1k | DEL | 0/8 | 0/8 | 5 |
| c1k | THETA5 | 0/8 | 0/8 | 5 |
| g1k | DEL | 0/8 | 0/8 | 4 |
| g1k | THETA5 | 0/8 | 0/8 | 4 |

Wall seconds (single process): u1k=15.87s, c1k=19.62s, g1k=12.57s
