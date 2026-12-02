# F4-RE-002 — fo_bad_count(T, k)

- **Feature id:** F4-RE-002
- **Route / owner:** RE / re
- **Meaning:** number of k-windows whose interior cannot be improved with both boundary vertices
  fixed (= the R2 predicate). A positive value is a *certified* improvement; 0 means "as far as
  16-window exact search reaches, nothing".
- **Evidence:** 0 in every one of 41 (instance, tour, k) cells measured, including reference
  optima and 7 756-ppm tours (E4-RE-001). Not a discriminating feature on LKH tours; usable only
  as a sanity control.
