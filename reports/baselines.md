# Baselines trained centrally on the pooled training rows

Same splits and encoding as the federation; pooled scaler fitted on the pooled training rows. Compare with reports/evaluation.md.

| model | hospital | n | majority_baseline | accuracy | auc | sensitivity | specificity | brier | log_loss |
|---|---|---|---|---|---|---|---|---|---|
| central-same-arch | cleveland | 61 | 0.541 | 0.885 | 0.942 | 0.893 | 0.879 | 0.105 | 0.352 |
| central-same-arch | hungarian | 59 | 0.644 | 0.864 | 0.936 | 0.905 | 0.842 | 0.101 | 0.334 |
| central-same-arch | switzerland | 25 | 0.920 | 0.800 | 0.435 | 0.870 | 0.000 | 0.168 | 0.497 |
| central-same-arch | va | 40 | 0.750 | 0.900 | 0.787 | 1.000 | 0.600 | 0.115 | 0.398 |
| central-same-arch | tehran | 61 | 0.705 | 0.803 | 0.816 | 0.930 | 0.500 | 0.143 | 0.457 |
| central-same-arch | **all (pooled)** | 246 | 0.589 | 0.854 | 0.890 | 0.924 | 0.752 | 0.122 | 0.396 |
| logistic | cleveland | 61 | 0.541 | 0.852 | 0.940 | 0.893 | 0.818 | 0.107 | 0.359 |
| logistic | hungarian | 59 | 0.644 | 0.864 | 0.932 | 0.905 | 0.842 | 0.102 | 0.337 |
| logistic | switzerland | 25 | 0.920 | 0.800 | 0.435 | 0.870 | 0.000 | 0.171 | 0.503 |
| logistic | va | 40 | 0.750 | 0.900 | 0.793 | 1.000 | 0.600 | 0.114 | 0.394 |
| logistic | tehran | 61 | 0.705 | 0.803 | 0.815 | 0.930 | 0.500 | 0.144 | 0.458 |
| logistic | **all (pooled)** | 246 | 0.589 | 0.846 | 0.890 | 0.924 | 0.733 | 0.122 | 0.399 |
| gbdt | cleveland | 61 | 0.541 | 0.885 | 0.947 | 0.893 | 0.879 | 0.097 | 0.337 |
| gbdt | hungarian | 59 | 0.644 | 0.864 | 0.910 | 0.905 | 0.842 | 0.111 | 0.376 |
| gbdt | switzerland | 25 | 0.920 | 0.800 | 0.435 | 0.870 | 0.000 | 0.140 | 0.437 |
| gbdt | va | 40 | 0.750 | 0.875 | 0.760 | 1.000 | 0.500 | 0.133 | 0.455 |
| gbdt | tehran | 61 | 0.705 | 0.885 | 0.824 | 0.977 | 0.667 | 0.127 | 0.432 |
| gbdt | **all (pooled)** | 246 | 0.589 | 0.870 | 0.884 | 0.938 | 0.772 | 0.118 | 0.399 |
