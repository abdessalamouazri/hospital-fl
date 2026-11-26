"""AI data augmentation (config.yaml -> augment).

Each hospital fits a small conditional variational autoencoder (cvae.py) on its
OWN real training rows and samples new patients from it (synth.py). The rows
are frozen to data/synthetic/<hospital>.csv by scripts/augment_data.py and
loaded back by store.extend at training time. The raw files are never touched;
validation, test, scaler and prior always use real patients only.
"""
