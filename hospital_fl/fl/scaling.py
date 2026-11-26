"""Client-side choice of (a) the statistics that standardise a hospital's
patients and (b) the logit shift applied at inference. Both come from
config.yaml -> fixes and are resolved by dispatch tables, never by branching.

`shared` is the ConfigRecord the server broadcasts every round; it carries the
pooled scaler and the pooled prior produced by fl/moments.py.
"""
import math
from collections.abc import Mapping

from hospital_fl.data.splitter import Arrays
from hospital_fl.fl.hospital import Hospital

Stats = tuple[list[float], list[float]]


def logit(p: float) -> float:
    return math.log(p / (1.0 - p))


def _local_stats(hospital: Hospital, shared: Mapping) -> Stats:
    """The hospital's own train mean/std: one patient -> four different z."""
    return hospital.split.scaler_mean, hospital.split.scaler_scale


def _global_stats(hospital: Hospital, shared: Mapping) -> Stats:
    """Pooled mean/std from the query round: one patient -> one z everywhere."""
    return list(shared["scaler_mean"]), list(shared["scaler_scale"])


def _no_shift(hospital: Hospital, shared: Mapping) -> float:
    return 0.0


def _prior_shift(hospital: Hospital, shared: Mapping) -> float:
    """Bayes in logits: z_k = z_hat - logit(pi_hat) + logit(pi_k)."""
    return logit(hospital.split.prior) - logit(float(shared["global_prior"]))


SCALERS = {"local": _local_stats, "global": _global_stats}
PRIOR_SHIFTS = {False: _no_shift, True: _prior_shift}


def arrays(hospital: Hospital, shared: Mapping, cfg: dict) -> Arrays:
    """Standardised (x_train, x_test) for this hospital under the configured scaler."""
    mean, scale = SCALERS[cfg["fixes"]["scaler"]](hospital, shared)
    return hospital.split.standardised(mean, scale)


def prior_shift(hospital: Hospital, shared: Mapping, cfg: dict) -> float:
    """Logit shift to add at evaluation (0.0 when prior correction is off)."""
    return PRIOR_SHIFTS[bool(cfg["fixes"]["prior_correction"])](hospital, shared)
