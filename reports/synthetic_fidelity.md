# Synthetic data fidelity

Generator `cvae` {'latent': 4, 'hidden': 32, 'epochs': 300, 'learning_rate': 0.003, 'batch_size': 32}, ratio 1.0 synthetic row per real training row, seed 42. Fitted per hospital on its own real training rows only; validation and test rows were never shown to the generator. `correlation_gap` = mean |corr_real - corr_synth| over input pairs (0 = identical structure). `detectability_auc` = a gradient-boosted classifier trying to tell real from synthetic rows (0.5 = indistinguishable, 1.0 = obviously fake; above 0.8 is flagged). `copies_of_real_rows` counts synthetic rows equal to a real patient; `real_twins` is the baseline: real patients identical to another real patient (few free columns make exact matches common). `median_nearest_distance` = median standardised distance from a synthetic row to its closest real row. No clinician validated the rows: realism here is statistical.

| hospital | real_rows | synthetic_rows | real_prior | synth_prior | correlation_gap | detectability_auc | copies_of_real_rows | real_twins | median_nearest_distance | fit_loss_first | fit_loss_last | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cleveland | 205 | 205 | 0.459 | 0.459 | 0.070 | 0.631 | 0 | 0 | 1.091 | 13.818 | 7.298 | ok |
| hungarian | 199 | 199 | 0.362 | 0.362 | 0.102 | 0.657 | 0 | 0 | 1.087 | 16.993 | 7.206 | ok |
| switzerland | 83 | 83 | 0.940 | 0.940 | 0.127 | 0.671 | 0 | 0 | 1.149 | 18.119 | 7.513 | ok |
| va | 136 | 136 | 0.743 | 0.743 | 0.118 | 0.638 | 3 | 9 | 1.779 | 18.120 | 8.510 | ok |
| tehran | 205 | 205 | 0.717 | 0.717 | 0.073 | 0.608 | 11 | 21 | 0.333 | 10.800 | 5.197 | ok |

## Sample patients (5 real, 5 synthetic per hospital) and per-input marginals

### cleveland

| origin | age | sex | cp | trestbps | restecg | thalach | exang | oldpeak | imputed | label |
|---|---|---|---|---|---|---|---|---|---|---|
| real | 67 | male | asymptomatic | 100 | left-ventricular hypertrophy | 125 | yes | 0.9 | – | disease |
| real | 54 | female | non-anginal pain | 135 | normal | 170 | no | 0 | – | no disease |
| real | 67 | male | asymptomatic | 120 | normal | 71 | no | 1 | – | disease |
| real | 51 | male | asymptomatic | 140 | normal | 122 | yes | 4.2 | – | disease |
| real | 49 | male | non-anginal pain | 118 | left-ventricular hypertrophy | 126 | no | 0.8 | – | disease |
| synthetic | 46 | male | non-anginal pain | 138 | normal | 168 | no | 0.4 | – | no disease |
| synthetic | 56 | male | asymptomatic | 117 | normal | 155 | yes | 1.5 | – | disease |
| synthetic | 55 | female | non-anginal pain | 118 | normal | 132 | no | 0.1 | – | no disease |
| synthetic | 48 | male | asymptomatic | 148 | normal | 202 | no | 0.9 | – | disease |
| synthetic | 61 | male | non-anginal pain | 150 | left-ventricular hypertrophy | 153 | no | 0.2 | – | disease |

| feature | real_mean | synth_mean | real_std | synth_std |
|---|---|---|---|---|
| age | 54.517 | 54.122 | 8.917 | 7.999 |
| sex | 0.663 | 0.605 | 0.473 | 0.489 |
| cp_1 | 0.068 | 0.063 | 0.252 | 0.244 |
| cp_2 | 0.166 | 0.171 | 0.372 | 0.376 |
| cp_3 | 0.288 | 0.268 | 0.453 | 0.443 |
| cp_4 | 0.478 | 0.498 | 0.500 | 0.500 |
| trestbps | 130.868 | 128.366 | 17.529 | 15.457 |
| restecg_0 | 0.522 | 0.546 | 0.500 | 0.498 |
| restecg_1 | 0.005 | 0.005 | 0.070 | 0.070 |
| restecg_2 | 0.473 | 0.449 | 0.499 | 0.497 |
| thalach | 149.083 | 148.059 | 22.485 | 21.625 |
| exang | 0.317 | 0.322 | 0.465 | 0.467 |
| oldpeak | 1.004 | 0.927 | 1.081 | 0.805 |
| thalach_missing | 0.000 | 0.000 | 0.000 | 0.000 |
| trestbps_missing | 0.000 | 0.000 | 0.000 | 0.000 |
| oldpeak_missing | 0.000 | 0.000 | 0.000 | 0.000 |
| exang_missing | 0.000 | 0.000 | 0.000 | 0.000 |

### hungarian

| origin | age | sex | cp | trestbps | restecg | thalach | exang | oldpeak | imputed | label |
|---|---|---|---|---|---|---|---|---|---|---|
| real | 50 | male | asymptomatic | 140 | ST-T abnormality | 140 | yes | 5 | – | disease |
| real | 48 | male | atypical angina | 130 | normal | 160 | no | 0 | – | no disease |
| real | 59 | male | non-anginal pain | 130 | normal | 120 | yes | 1 | – | no disease |
| real | 46 | male | asymptomatic | 110 | normal | 150 | yes | 0 | – | disease |
| real | 47 | female | non-anginal pain | 135 | normal | 170 | no | 0 | – | disease |
| synthetic | 52 | female | asymptomatic | 180 | normal | 110 | no | 1 | – | no disease |
| synthetic | 49 | male | asymptomatic | 145 | normal | 166 | no | 0 | – | no disease |
| synthetic | 51 | male | atypical angina | 120 | normal | 134 | no | 0 | – | no disease |
| synthetic | 40 | male | typical angina | 115 | normal | 145 | yes | 1.5 | – | disease |
| synthetic | 53 | male | non-anginal pain | 135 | normal | 154 | no | 0.5 | – | no disease |

| feature | real_mean | synth_mean | real_std | synth_std |
|---|---|---|---|---|
| age | 47.769 | 48.638 | 7.942 | 7.308 |
| sex | 0.734 | 0.714 | 0.442 | 0.452 |
| cp_1 | 0.030 | 0.020 | 0.171 | 0.140 |
| cp_2 | 0.327 | 0.347 | 0.469 | 0.476 |
| cp_3 | 0.206 | 0.161 | 0.404 | 0.367 |
| cp_4 | 0.437 | 0.472 | 0.496 | 0.499 |
| trestbps | 132.040 | 132.080 | 16.877 | 17.347 |
| restecg_0 | 0.804 | 0.869 | 0.397 | 0.337 |
| restecg_1 | 0.176 | 0.106 | 0.381 | 0.307 |
| restecg_2 | 0.020 | 0.025 | 0.140 | 0.157 |
| thalach | 139.015 | 136.955 | 23.552 | 24.318 |
| exang | 0.291 | 0.317 | 0.454 | 0.465 |
| oldpeak | 0.618 | 0.696 | 0.958 | 0.771 |
| thalach_missing | 0.005 | 0.010 | 0.071 | 0.100 |
| trestbps_missing | 0.005 | 0.010 | 0.071 | 0.100 |
| oldpeak_missing | 0.000 | 0.000 | 0.000 | 0.000 |
| exang_missing | 0.005 | 0.015 | 0.071 | 0.122 |

### switzerland

| origin | age | sex | cp | trestbps | restecg | thalach | exang | oldpeak | imputed | label |
|---|---|---|---|---|---|---|---|---|---|---|
| real | 56 | male | non-anginal pain | 155 | ST-T abnormality | 99 | no | 0 | – | disease |
| real | 64 | female | asymptomatic | 200 | normal | 140 | yes | 1 | – | disease |
| real | 47 | male | non-anginal pain | 155 | normal | 118 | yes | 1 | – | disease |
| real | 56 | male | asymptomatic | 140 | normal | 121 | yes | 1.8 | – | disease |
| real | 54 | male | asymptomatic | 120 | normal | 155 | no | 0 | – | disease |
| synthetic | 53 | male | asymptomatic | 140 | normal | 78 | yes | -0.5 | – | disease |
| synthetic | 58 | male | asymptomatic | 125 | normal | 72 | yes | -0.1 | – | disease |
| synthetic | 67 | male | asymptomatic | 155 | ST-T abnormality | 118 | no | 2.4 | – | disease |
| synthetic | 55 | male | asymptomatic | 130 | normal | 114 | no | -0.8 | – | disease |
| synthetic | 62 | male | non-anginal pain | 145 | normal | 94 | yes | 0.1 | – | no disease |

| feature | real_mean | synth_mean | real_std | synth_std |
|---|---|---|---|---|
| age | 54.867 | 56.554 | 8.648 | 6.915 |
| sex | 0.928 | 0.964 | 0.259 | 0.187 |
| cp_1 | 0.024 | 0.048 | 0.153 | 0.214 |
| cp_2 | 0.024 | 0.012 | 0.153 | 0.109 |
| cp_3 | 0.157 | 0.157 | 0.363 | 0.363 |
| cp_4 | 0.795 | 0.783 | 0.404 | 0.412 |
| trestbps | 130.813 | 135.392 | 21.912 | 17.209 |
| restecg_0 | 0.723 | 0.759 | 0.448 | 0.428 |
| restecg_1 | 0.205 | 0.157 | 0.404 | 0.363 |
| restecg_2 | 0.072 | 0.084 | 0.259 | 0.278 |
| thalach | 124.675 | 116.301 | 25.221 | 20.854 |
| exang | 0.446 | 0.458 | 0.497 | 0.498 |
| oldpeak | 0.631 | 0.518 | 1.077 | 1.017 |
| thalach_missing | 0.012 | 0.048 | 0.109 | 0.214 |
| trestbps_missing | 0.012 | 0.024 | 0.109 | 0.153 |
| oldpeak_missing | 0.024 | 0.048 | 0.153 | 0.214 |
| exang_missing | 0.012 | 0.012 | 0.109 | 0.109 |

### va

| origin | age | sex | cp | trestbps | restecg | thalach | exang | oldpeak | imputed | label |
|---|---|---|---|---|---|---|---|---|---|---|
| real | 63 | male | non-anginal pain | 130 | ST-T abnormality | 160 | no | 3 | – | no disease |
| real | 49 | male | typical angina | 130 | ST-T abnormality | 145 | no | 3 | – | disease |
| real | 71 | male | non-anginal pain | 130 | normal | 125 | yes | 1.5 | thalach, trestbps, oldpeak, exang | disease |
| real | 61 | female | atypical angina | 140 | normal | 120 | yes | 0 | – | no disease |
| real | 58 | male | asymptomatic | 100 | ST-T abnormality | 110 | no | 0 | – | no disease |
| synthetic | 67 | male | atypical angina | 130 | ST-T abnormality | 125 | yes | 2.5 | thalach, trestbps | no disease |
| synthetic | 56 | male | asymptomatic | 132 | normal | 123 | yes | 2 | – | disease |
| synthetic | 62 | male | asymptomatic | 130 | ST-T abnormality | 141 | yes | 1.5 | – | disease |
| synthetic | 62 | male | non-anginal pain | 125 | normal | 141 | yes | 0.5 | – | disease |
| synthetic | 44 | male | asymptomatic | 114 | ST-T abnormality | 154 | no | 0 | – | disease |

| feature | real_mean | synth_mean | real_std | synth_std |
|---|---|---|---|---|
| age | 58.860 | 59.213 | 7.655 | 7.183 |
| sex | 0.963 | 0.993 | 0.188 | 0.085 |
| cp_1 | 0.051 | 0.059 | 0.221 | 0.235 |
| cp_2 | 0.081 | 0.140 | 0.273 | 0.347 |
| cp_3 | 0.243 | 0.243 | 0.429 | 0.429 |
| cp_4 | 0.625 | 0.559 | 0.484 | 0.497 |
| trestbps | 132.743 | 132.162 | 14.469 | 11.557 |
| restecg_0 | 0.434 | 0.463 | 0.496 | 0.499 |
| restecg_1 | 0.456 | 0.426 | 0.498 | 0.495 |
| restecg_2 | 0.110 | 0.110 | 0.313 | 0.313 |
| thalach | 125.088 | 125.390 | 19.096 | 14.445 |
| exang | 0.735 | 0.757 | 0.441 | 0.429 |
| oldpeak | 1.429 | 1.484 | 0.941 | 0.717 |
| thalach_missing | 0.279 | 0.272 | 0.449 | 0.445 |
| trestbps_missing | 0.301 | 0.331 | 0.459 | 0.471 |
| oldpeak_missing | 0.294 | 0.324 | 0.456 | 0.468 |
| exang_missing | 0.279 | 0.265 | 0.449 | 0.441 |

### tehran

| origin | age | sex | cp | trestbps | restecg | thalach | exang | oldpeak | imputed | label |
|---|---|---|---|---|---|---|---|---|---|---|
| real | 61 | female | atypical angina | 140 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| real | 47 | male | atypical angina | 160 | normal | 140 | no | 0 | thalach, oldpeak, exang | no disease |
| real | 70 | female | non-anginal pain | 140 | ST-T abnormality | 140 | no | 0 | thalach, oldpeak, exang | no disease |
| real | 85 | male | asymptomatic | 150 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| real | 59 | male | typical angina | 120 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| synthetic | 53 | male | typical angina | 135 | normal | 140 | no | 0 | thalach, oldpeak, exang | no disease |
| synthetic | 64 | male | atypical angina | 125 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| synthetic | 47 | female | typical angina | 110 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| synthetic | 55 | male | typical angina | 140 | normal | 140 | no | 0 | thalach, oldpeak, exang | disease |
| synthetic | 70 | male | typical angina | 150 | ST-T abnormality | 140 | no | 0 | thalach, oldpeak, exang | disease |

| feature | real_mean | synth_mean | real_std | synth_std |
|---|---|---|---|---|
| age | 58.332 | 58.512 | 10.482 | 9.645 |
| sex | 0.566 | 0.551 | 0.496 | 0.497 |
| cp_1 | 0.546 | 0.541 | 0.498 | 0.498 |
| cp_2 | 0.302 | 0.322 | 0.459 | 0.467 |
| cp_3 | 0.039 | 0.044 | 0.194 | 0.205 |
| cp_4 | 0.112 | 0.093 | 0.316 | 0.290 |
| trestbps | 130.283 | 130.761 | 18.310 | 16.282 |
| restecg_0 | 0.522 | 0.585 | 0.500 | 0.493 |
| restecg_1 | 0.410 | 0.346 | 0.492 | 0.476 |
| restecg_2 | 0.068 | 0.068 | 0.252 | 0.252 |
| thalach | 140.000 | 140.000 | 0.000 | 0.000 |
| exang | 0.000 | 0.000 | 0.000 | 0.000 |
| oldpeak | 0.000 | 0.000 | 0.000 | 0.000 |
| thalach_missing | 1.000 | 1.000 | 0.000 | 0.000 |
| trestbps_missing | 0.000 | 0.000 | 0.000 | 0.000 |
| oldpeak_missing | 1.000 | 1.000 | 0.000 | 0.000 |
| exang_missing | 1.000 | 1.000 | 0.000 | 0.000 |
