# Baselines trained centrally on the pooled training rows

Same splits and encoding as the federation; pooled scaler fitted on the pooled training rows. Compare with reports/evaluation.md.

| model | hospital | n | majority_baseline | accuracy | auc | sensitivity | specificity | brier | log_loss |
|---|---|---|---|---|---|---|---|---|---|
| central-same-arch | cleveland | 61 | 0.541 | 0.918 | 0.960 | 0.964 | 0.879 | 0.097 | 0.338 |
| central-same-arch | hungarian | 59 | 0.644 | 0.847 | 0.919 | 0.810 | 0.868 | 0.109 | 0.353 |
| central-same-arch | switzerland | 25 | 0.920 | 0.720 | 0.304 | 0.783 | 0.000 | 0.175 | 0.532 |
| central-same-arch | va | 40 | 0.750 | 0.875 | 0.813 | 1.000 | 0.500 | 0.117 | 0.394 |
| central-same-arch | **all (pooled)** | 185 | 0.551 | 0.859 | 0.907 | 0.902 | 0.807 | 0.116 | 0.381 |
| logistic | cleveland | 61 | 0.541 | 0.902 | 0.958 | 0.929 | 0.879 | 0.096 | 0.335 |
| logistic | hungarian | 59 | 0.644 | 0.847 | 0.919 | 0.810 | 0.868 | 0.108 | 0.349 |
| logistic | switzerland | 25 | 0.920 | 0.720 | 0.370 | 0.783 | 0.000 | 0.172 | 0.521 |
| logistic | va | 40 | 0.750 | 0.875 | 0.820 | 1.000 | 0.500 | 0.117 | 0.395 |
| logistic | **all (pooled)** | 185 | 0.551 | 0.854 | 0.908 | 0.892 | 0.807 | 0.115 | 0.378 |
| gbdt | cleveland | 61 | 0.541 | 0.918 | 0.956 | 0.964 | 0.879 | 0.091 | 0.312 |
| gbdt | hungarian | 59 | 0.644 | 0.864 | 0.892 | 0.857 | 0.868 | 0.116 | 0.403 |
| gbdt | switzerland | 25 | 0.920 | 0.800 | 0.457 | 0.870 | 0.000 | 0.163 | 0.503 |
| gbdt | va | 40 | 0.750 | 0.850 | 0.723 | 1.000 | 0.400 | 0.141 | 0.485 |
| gbdt | **all (pooled)** | 185 | 0.551 | 0.870 | 0.890 | 0.931 | 0.795 | 0.119 | 0.404 |
