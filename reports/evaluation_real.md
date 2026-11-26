# Evaluation of the global model

Architecture `[]` (18 parameters), fixes {'scaler': 'global', 'prior_correction': True}, encoding {'one_hot': {'cp': [1, 2, 3, 4], 'restecg': [0, 1, 2]}, 'missing_indicators': ['thalach', 'trestbps', 'oldpeak', 'exang'], 'impute': 'median'}.

Decision threshold 0.5 on the prior-corrected probability. `ece` = expected calibration error (10 bins); `brier` = mean squared error of the probability. Sensitivity = sick patients caught.

### test rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 61 | 0.459 | 0.541 | 0.836 | 0.937 | 0.714 | 0.939 | 0.909 | 0.119 | 0.148 | 0.378 | 20 | 8 | 2 | 31 |
| hungarian | 59 | 0.356 | 0.644 | 0.729 | 0.927 | 0.333 | 0.947 | 0.778 | 0.149 | 0.163 | 0.428 | 7 | 14 | 2 | 36 |
| switzerland | 25 | 0.920 | 0.920 | 0.920 | 0.391 | 1.000 | 0.000 | 0.920 | 0.084 | 0.093 | 0.345 | 23 | 0 | 2 | 0 |
| va | 40 | 0.750 | 0.750 | 0.825 | 0.767 | 1.000 | 0.300 | 0.811 | 0.148 | 0.107 | 0.487 | 30 | 0 | 7 | 3 |
| tehran | 61 | 0.705 | 0.705 | 0.787 | 0.795 | 0.977 | 0.333 | 0.778 | 0.155 | 0.132 | 0.486 | 42 | 1 | 12 | 6 |
| **all (pooled)** | 246 | 0.589 | 0.589 | 0.805 | 0.869 | 0.841 | 0.752 | 0.830 | 0.136 | 0.073 | 0.431 | 122 | 23 | 25 | 76 |

### val rows

| hospital | n | prevalence | majority_baseline | accuracy | auc | sensitivity | specificity | precision | brier | ece | log_loss | tp | fn | fp | tn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 37 | 0.459 | 0.541 | 0.838 | 0.891 | 0.765 | 0.900 | 0.867 | 0.134 | 0.123 | 0.439 | 13 | 4 | 2 | 18 |
| hungarian | 36 | 0.361 | 0.639 | 0.750 | 0.846 | 0.385 | 0.957 | 0.833 | 0.183 | 0.227 | 0.527 | 5 | 8 | 1 | 22 |
| switzerland | 15 | 0.933 | 0.933 | 0.933 | 0.857 | 1.000 | 0.000 | 0.933 | 0.049 | 0.044 | 0.165 | 14 | 0 | 1 | 0 |
| va | 24 | 0.750 | 0.750 | 0.750 | 0.528 | 1.000 | 0.000 | 0.750 | 0.198 | 0.177 | 0.683 | 18 | 0 | 6 | 0 |
| tehran | 37 | 0.703 | 0.703 | 0.838 | 0.867 | 0.962 | 0.545 | 0.833 | 0.134 | 0.097 | 0.420 | 25 | 1 | 5 | 6 |
| **all (pooled)** | 149 | 0.591 | 0.591 | 0.812 | 0.860 | 0.852 | 0.754 | 0.833 | 0.148 | 0.084 | 0.467 | 75 | 13 | 15 | 46 |

### Threshold trade-off at Long Beach VA (test rows)

| threshold | accuracy | sensitivity | specificity | fn | fp |
|---|---|---|---|---|---|
| 0.300 | 0.775 | 1.000 | 0.100 | 0 | 9 |
| 0.400 | 0.800 | 1.000 | 0.200 | 0 | 8 |
| 0.500 | 0.825 | 1.000 | 0.300 | 0 | 7 |
| 0.600 | 0.825 | 1.000 | 0.300 | 0 | 7 |
| 0.700 | 0.850 | 1.000 | 0.400 | 0 | 6 |

A clinic that fears missed cases lowers the threshold and accepts more false alarms.
