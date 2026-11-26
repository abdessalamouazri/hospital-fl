# Evaluation of the global model

Architecture `[]` (16 parameters), fixes {'scaler': 'global', 'prior_correction': True}, encoding {'one_hot': {'cp': [1, 2, 3, 4], 'restecg': [0, 1, 2]}, 'missing_indicators': ['thalach', 'trestbps'], 'impute': 'median'}.

Decision threshold 0.5 on the prior-corrected probability. `ece` = expected calibration error (10 bins); `brier` = mean squared error of the probability. Sensitivity = sick patients caught.

### test rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 61 | 0.459 | 0.541 | 0.885 | 0.952 | 0.821 | 0.939 | 0.920 | 0.097 | 0.124 | 0.326 | 23 | 5 | 2 | 31 |
| hungarian | 59 | 0.356 | 0.644 | 0.881 | 0.910 | 0.667 | 1.000 | 1.000 | 0.110 | 0.134 | 0.377 | 14 | 7 | 0 | 38 |
| switzerland | 25 | 0.920 | 0.920 | 0.880 | 0.196 | 0.957 | 0.000 | 0.917 | 0.102 | 0.110 | 0.442 | 22 | 1 | 2 | 0 |
| va | 40 | 0.750 | 0.750 | 0.825 | 0.847 | 1.000 | 0.300 | 0.811 | 0.145 | 0.185 | 0.472 | 30 | 0 | 7 | 3 |
| **all (pooled)** | 185 | 0.551 | 0.551 | 0.870 | 0.906 | 0.873 | 0.867 | 0.890 | 0.112 | 0.100 | 0.389 | 89 | 13 | 11 | 72 |

### val rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 37 | 0.459 | 0.541 | 0.865 | 0.888 | 0.765 | 0.950 | 0.929 | 0.128 | 0.110 | 0.425 | 13 | 4 | 1 | 19 |
| hungarian | 36 | 0.361 | 0.639 | 0.778 | 0.856 | 0.538 | 0.913 | 0.778 | 0.164 | 0.181 | 0.509 | 7 | 6 | 2 | 21 |
| switzerland | 15 | 0.933 | 0.933 | 0.867 | 0.857 | 0.929 | 0.000 | 0.929 | 0.068 | 0.102 | 0.206 | 13 | 1 | 1 | 0 |
| va | 24 | 0.750 | 0.750 | 0.792 | 0.694 | 1.000 | 0.167 | 0.783 | 0.168 | 0.134 | 0.576 | 18 | 0 | 5 | 1 |
| **all (pooled)** | 112 | 0.554 | 0.554 | 0.821 | 0.877 | 0.823 | 0.820 | 0.850 | 0.140 | 0.073 | 0.455 | 51 | 11 | 9 | 41 |

### Threshold trade-off at Long Beach VA (test rows)

| threshold | accuracy | sensitivity | specificity | fn | fp |
|---|---|---|---|---|---|
| 0.300 | 0.750 | 1.000 | 0.000 | 0 | 10 |
| 0.400 | 0.750 | 1.000 | 0.000 | 0 | 10 |
| 0.500 | 0.825 | 1.000 | 0.300 | 0 | 7 |
| 0.600 | 0.850 | 1.000 | 0.400 | 0 | 6 |
| 0.700 | 0.900 | 1.000 | 0.600 | 0 | 4 |

A clinic that fears missed cases lowers the threshold and accepts more false alarms.
