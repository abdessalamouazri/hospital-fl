# Real data vs AI-augmented data

Same model (logistic regression), same seed 42, same five hospitals, same real validation and test rows. The only difference is what the optimiser saw during training: `real` = real training rows only; `augmented` = real rows plus the frozen synthetic rows of `data/synthetic/` (see `reports/synthetic_fidelity.md`). Scaler, prior and FedAvg weights are real-only in both.

## Runs

| run | run_id | best_round | rounds_run | augment |
|---|---|---|---|---|
| real | 16786467691927858187 | 16 | 19 | {'enabled': False} |
| augmented | 8360855776542104560 | 6 | 9 | {'enabled': True, 'dir': 'data/synthetic', 'method': 'cvae', 'ratio': 1.0} |

## Rows each hospital trained on

| hospital | real_train | synthetic_train | val | test | real_prior |
|---|---|---|---|---|---|
| cleveland | 205 | 205 | 37 | 61 | 0.459 |
| hungarian | 199 | 199 | 36 | 59 | 0.362 |
| switzerland | 83 | 83 | 15 | 25 | 0.940 |
| va | 136 | 136 | 24 | 40 | 0.743 |
| tehran | 205 | 205 | 37 | 61 | 0.717 |

## test rows

| hospital | n | accuracy real | accuracy augmented | auc real | auc augmented | sensitivity real | sensitivity augmented | specificity real | specificity augmented | brier real | brier augmented | Δ accuracy (augmented − real) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 61 | 0.836 | 0.803 | 0.937 | 0.940 | 0.714 | 0.643 | 0.939 | 0.939 | 0.119 | 0.123 | -0.033 |
| hungarian | 59 | 0.729 | 0.763 | 0.927 | 0.936 | 0.333 | 0.333 | 0.947 | 1.000 | 0.149 | 0.137 | 0.034 |
| switzerland | 25 | 0.920 | 0.920 | 0.391 | 0.217 | 1.000 | 1.000 | 0.000 | 0.000 | 0.084 | 0.082 | 0.000 |
| va | 40 | 0.825 | 0.800 | 0.767 | 0.820 | 1.000 | 1.000 | 0.300 | 0.200 | 0.148 | 0.149 | -0.025 |
| tehran | 61 | 0.787 | 0.803 | 0.795 | 0.787 | 0.977 | 0.907 | 0.333 | 0.556 | 0.155 | 0.157 | 0.016 |
| **all (pooled)** | 246 | 0.805 | 0.805 | 0.869 | 0.873 | 0.841 | 0.807 | 0.752 | 0.802 | 0.136 | 0.135 | 0.000 |

## val rows

| hospital | n | accuracy real | accuracy augmented | auc real | auc augmented | sensitivity real | sensitivity augmented | specificity real | specificity augmented | brier real | brier augmented | Δ accuracy (augmented − real) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 37 | 0.838 | 0.811 | 0.891 | 0.879 | 0.765 | 0.706 | 0.900 | 0.900 | 0.134 | 0.143 | -0.027 |
| hungarian | 36 | 0.750 | 0.722 | 0.846 | 0.876 | 0.385 | 0.308 | 0.957 | 0.957 | 0.183 | 0.179 | -0.028 |
| switzerland | 15 | 0.933 | 0.933 | 0.857 | 0.929 | 1.000 | 1.000 | 0.000 | 0.000 | 0.049 | 0.051 | 0.000 |
| va | 24 | 0.750 | 0.750 | 0.528 | 0.537 | 1.000 | 1.000 | 0.000 | 0.000 | 0.198 | 0.196 | 0.000 |
| tehran | 37 | 0.838 | 0.757 | 0.867 | 0.808 | 0.962 | 0.846 | 0.545 | 0.545 | 0.134 | 0.157 | -0.081 |
| **all (pooled)** | 149 | 0.812 | 0.779 | 0.860 | 0.849 | 0.852 | 0.795 | 0.754 | 0.754 | 0.148 | 0.154 | -0.034 |

Sensitivity = sick patients caught; specificity = healthy patients cleared; brier = mean squared error of the probability (lower is better). A positive Δ means the augmented run scored higher.
