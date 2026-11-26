/** Every number here was read back from reports/*.jsonl, reports/data_profile.md
 *  or recomputed from reports/global_model.pt. Order: cleveland, hungarian, switzerland, va. */

export const ROUNDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

export const GLOBAL_ACC = [0.769, 0.763, 0.763, 0.763, 0.763, 0.775, 0.786, 0.775, 0.775, 0.769];
export const GLOBAL_TEST_LOSS = [0.569, 0.614, 0.639, 0.653, 0.663, 0.666, 0.671, 0.673, 0.678, 0.682];
export const GLOBAL_TRAIN_LOSS = [0.431, 0.401, 0.394, 0.386, 0.38, 0.375, 0.371, 0.367, 0.364, 0.361];

export const VA_TRAIN_LOSS = [0.498, 0.456, 0.457, 0.454, 0.45, 0.445, 0.442, 0.438, 0.436, 0.433];
export const VA_TEST_LOSS = [0.986, 1.345, 1.482, 1.564, 1.612, 1.63, 1.656, 1.667, 1.69, 1.708];

export const FINAL_ACC = [0.852, 0.797, 0.792, 0.517];
export const MAJORITY = [0.541, 0.644, 0.917, 0.793];
export const PREVALENCE = [0.46, 0.36, 0.93, 0.79];
export const GLOBAL_PRIOR = 0.543;

export const N_TRAIN = [242, 233, 92, 112];
export const N_TRAIN_TOTAL = 679;
export const N_TEST = [61, 59, 24, 29];
export const RAW_ROWS = [303, 294, 123, 200];
export const CLEAN_ROWS = [303, 292, 116, 141];

export const THALACH_MEAN = [149.6, 139.1, 122.0, 122.2];
export const THALACH_Z150 = [0.0, 0.45, 1.05, 1.34];

export const COVARIATES = [
  { name: "age (years)", values: [54.4, 47.8, 55.6, 59.3] },
  { name: "thalach (bpm)", values: [149.6, 139.1, 122.0, 122.2] },
  { name: "exang (share)", values: [0.33, 0.3, 0.44, 0.65] },
  { name: "oldpeak (mm)", values: [1.04, 0.58, 0.66, 1.3] },
];

export const COLUMNS = [
  "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
  "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num",
];
export const DROPPED = ["ca", "thal", "slope", "chol", "fbs"];

/** Missing-value ratio per column (rows = COLUMNS order, cols = hospital order). */
export const MISSING: number[][] = [
  [0, 0, 0, 0],
  [0, 0, 0, 0],
  [0, 0, 0, 0],
  [0, 0, 0.02, 0.28],
  [0, 0.08, 1, 0.28],
  [0, 0.03, 0.61, 0.04],
  [0, 0, 0.01, 0],
  [0, 0, 0.01, 0.26],
  [0, 0, 0.01, 0.26],
  [0, 0, 0.05, 0.28],
  [0, 0.65, 0.14, 0.51],
  [0.01, 0.99, 0.96, 0.99],
  [0.01, 0.9, 0.42, 0.83],
  [0, 0, 0, 0],
];
