# Model selection (federated sweep, one-standard-error rule)

42 real Flower runs, 3 seeds per configuration, 20-round ceiling with early stopping (patience 3).

## Stage A: architecture

| config | runs | params | val loss (mean ± s.e.) | test acc | test loss | best round | |
|--------|-----:|-------:|------------------------:|---------:|----------:|-----------:|--|
| h16x16 | 3 | 545 | 0.413 ± 0.022 | 0.807 | 0.441 | 8.7 |  |
| h32 | 3 | 545 | 0.417 ± 0.017 | 0.805 | 0.431 | 13.0 |  |
| linear | 3 | 16 | 0.425 ± 0.015 | 0.814 | 0.447 | 9.7 | **chosen** |
| h8 | 3 | 137 | 0.425 ± 0.014 | 0.800 | 0.443 | 17.7 |  |
| h16 | 3 | 273 | 0.431 ± 0.012 | 0.805 | 0.420 | 6.7 |  |

One-standard-error rule: best mean val loss 0.413; simplest config within one s.e. of it that stopped before the round ceiling: **linear**.
## Stage B: learning rate x FedProx mu on linear

| config | runs | params | val loss (mean ± s.e.) | test acc | test loss | best round | |
|--------|-----:|-------:|------------------------:|---------:|----------:|-----------:|--|
| lr0.01_mu0.5 | 3 | 16 | 0.424 ± 0.016 | 0.814 | 0.441 | 10.7 |  |
| lr0.01_mu0.1 | 3 | 16 | 0.425 ± 0.015 | 0.814 | 0.447 | 9.7 |  |
| lr0.03_mu0.1 | 3 | 16 | 0.425 ± 0.018 | 0.813 | 0.439 | 3.7 |  |
| lr0.03_mu0.0 | 3 | 16 | 0.425 ± 0.017 | 0.813 | 0.448 | 3.0 |  |
| lr0.01_mu0.0 | 3 | 16 | 0.425 ± 0.015 | 0.816 | 0.449 | 9.7 | **chosen** |
| lr0.03_mu0.5 | 3 | 16 | 0.426 ± 0.018 | 0.813 | 0.435 | 5.3 |  |
| lr0.003_mu0.5 | 3 | 16 | 0.428 ± 0.016 | 0.807 | 0.453 | 20.0 |  |
| lr0.003_mu0.1 | 3 | 16 | 0.428 ± 0.016 | 0.807 | 0.454 | 20.0 |  |
| lr0.003_mu0.0 | 3 | 16 | 0.428 ± 0.015 | 0.807 | 0.455 | 20.0 |  |

One-standard-error rule: best mean val loss 0.424; simplest config within one s.e. of it that stopped before the round ceiling: **lr0.01_mu0.0**.
