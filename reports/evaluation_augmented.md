# Evaluation of the global model

Architecture `[]` (18 parameters), fixes {'scaler': 'global', 'prior_correction': True}, encoding {'one_hot': {'cp': [1, 2, 3, 4], 'restecg': [0, 1, 2]}, 'missing_indicators': ['thalach', 'trestbps', 'oldpeak', 'exang'], 'impute': 'median'}.

Decision threshold 0.5 on the prior-corrected probability. `ece` = expected calibration error (10 bins); `brier` = mean squared error of the probability. Sensitivity = sick patients caught.

### test rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 61 | 0.459 | 0.541 | 0.803 | 0.940 | 0.643 | 0.939 | 0.900 | 0.123 | 0.171 | 0.392 | 18 | 10 | 2 | 31 |
| hungarian | 59 | 0.356 | 0.644 | 0.763 | 0.936 | 0.333 | 1.000 | 1.000 | 0.137 | 0.182 | 0.404 | 7 | 14 | 0 | 38 |
| switzerland | 25 | 0.920 | 0.920 | 0.920 | 0.217 | 1.000 | 0.000 | 0.920 | 0.082 | 0.079 | 0.363 | 23 | 0 | 2 | 0 |
| va | 40 | 0.750 | 0.750 | 0.800 | 0.820 | 1.000 | 0.200 | 0.789 | 0.149 | 0.097 | 0.464 | 30 | 0 | 8 | 2 |
| tehran | 61 | 0.705 | 0.705 | 0.803 | 0.787 | 0.907 | 0.556 | 0.830 | 0.157 | 0.141 | 0.495 | 39 | 4 | 8 | 10 |
| **all (pooled)** | 246 | 0.589 | 0.589 | 0.805 | 0.873 | 0.807 | 0.802 | 0.854 | 0.135 | 0.088 | 0.429 | 117 | 28 | 20 | 81 |

### val rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 37 | 0.459 | 0.541 | 0.811 | 0.879 | 0.706 | 0.900 | 0.857 | 0.143 | 0.147 | 0.459 | 12 | 5 | 2 | 18 |
| hungarian | 36 | 0.361 | 0.639 | 0.722 | 0.876 | 0.308 | 0.957 | 0.800 | 0.179 | 0.238 | 0.518 | 4 | 9 | 1 | 22 |
| switzerland | 15 | 0.933 | 0.933 | 0.933 | 0.929 | 1.000 | 0.000 | 0.933 | 0.051 | 0.086 | 0.175 | 14 | 0 | 1 | 0 |
| va | 24 | 0.750 | 0.750 | 0.750 | 0.537 | 1.000 | 0.000 | 0.750 | 0.196 | 0.183 | 0.644 | 18 | 0 | 6 | 0 |
| tehran | 37 | 0.703 | 0.703 | 0.757 | 0.808 | 0.846 | 0.545 | 0.815 | 0.157 | 0.112 | 0.482 | 22 | 4 | 5 | 6 |
| **all (pooled)** | 149 | 0.591 | 0.591 | 0.779 | 0.849 | 0.795 | 0.754 | 0.824 | 0.154 | 0.073 | 0.480 | 70 | 18 | 15 | 46 |

### Threshold trade-off at Long Beach VA (test rows)

| threshold | accuracy | sensitivity | specificity | fn | fp |
|---|---|---|---|---|---|
| 0.300 | 0.750 | 1.000 | 0.000 | 0 | 10 |
| 0.400 | 0.775 | 1.000 | 0.100 | 0 | 9 |
| 0.500 | 0.800 | 1.000 | 0.200 | 0 | 8 |
| 0.600 | 0.825 | 1.000 | 0.300 | 0 | 7 |
| 0.700 | 0.800 | 0.933 | 0.400 | 2 | 6 |

A clinic that fears missed cases lowers the threshold and accepts more false alarms.
