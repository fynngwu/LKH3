# F4-GE-005 — Angular fan of the k nearest neighbours around each endpoint

- **Name:** `ang1..ang5_{hi,lo,mean}`, `gap12_*`, `cone_{30,45,60,90,120}_*`, `ncone_*`
- **Expression:** for endpoint p with partner q, `ang_i(p) =` the i-th smallest absolute
  angle `∠(p→q, p→x)` over x ∈ 10NN(p), measured in [0,π]; `cone_θ` = fraction of the 10
  nearest neighbours inside the open cone of half-angle θ around the direction p→q.
- **Meaning:** data-adaptive "how crowded is the direction along the edge" — a density-
  anisotropy analogue of the relative neighbourhood: a tour edge leaves its endpoint in a
  **sparse** direction.
- **Computation:** kNN + atan2 on ≤30 neighbours per endpoint.
- **Conditions:** 10NN sample, not the full star; saturation when a cluster is smaller
  than 10 points.
- **Complexity:** O(k) per edge after kNN.
- **Data source:** as F4-GE-001.
- **Predictive contribution:** unconditional AUC 0.55–0.62 (ang4/ang5, 2/2 instances in
  the same direction — *wide* sparse direction ⇒ tour edge); conditional residual not
  isolated (overlaps the lune family: with 10NN lists a narrow, empty cone is
  approximately the lune test). Under the α-decile conditioning the cone features add
  little over F4-GE-001 (Report R3).
- **Real solver contribution:** untested.
- **Evidence grade:** EMPIRICAL (weak, 2 instances; not recorded as a KB finding).
