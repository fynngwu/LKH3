# M2 classification at 10 s

LKH arm: `lkh3-multi`; EAX arm: `eax-restart-85`; 200 instances with a Concorde certificate.

An arm is **hard** on an instance when its success rate is at most 0.8 or its median gap exceeds 0.05% within the budget (DNF counts as failure).

| category | count |
|---|---:|
| both-easy | 102 |
| lkh-hard/eax-easy | 19 |
| eax-hard/lkh-easy | 74 |
| both-hard | 5 |

Paired seed cells: LKH wins **290**, ties **633**, losses **77**; median signed gap (LKH−EAX) **0.000000%**.

## Both-hard instances

| instance | n | family | gen | LKH median gap % | LKH success | EAX median gap % | EAX success |
|---|---:|---|---:|---:|---:|---:|---:|
| eax_70_101 | 201 | eax | 101 | 0.289206 | 0/5 | 0.289206 | 0/5 |
| eax_22_90 | 190 | eax | 90 | 0.100541 | 1/5 | 0.100541 | 2/5 |
| eax_55_91 | 191 | eax | 91 | 0.058088 | 0/5 | 0.0 | 3/5 |
| eax_6_104 | 204 | eax | 104 | 0.0 | 3/5 | 0.31985 | 1/5 |
| eax_91_105 | 205 | eax | 105 | 0.0 | 3/5 | 0.155344 | 0/5 |
