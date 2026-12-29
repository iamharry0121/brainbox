from pathlib import Path
import numpy as np
from config import EPOCHS_DIR, SAMPLING_RATE, SPLITS_PATH
import json

def load_person(subject: int, type_of_run: str, start_offset: float = 0.0):
    mode = type_of_run.lower()

    if mode == "real" or mode == "imagined":
        file = f"S{subject:03d}.npz"
        file_path = Path(EPOCHS_DIR, file)

        with np.load(file_path) as data:
            trials = data[f"{mode}_trials"]
            labels = data[f"{mode}_labels"]

        n_skip = round(start_offset * SAMPLING_RATE)
        trials = trials[:, :, n_skip:]
        return trials, labels
    else:
        raise ValueError('Please enter either "real" or "imagined".')

def mean_covariance(trials: np.ndarray):
    n, channel_count, T = trials.shape
    total = np.zeros((channel_count, channel_count))

    for trial in trials:
        total += (trial @ trial.T) / T

    R = total / n
    return R

# this function takes in ppls trials and evens out any extreme variance, does not use labels
def align(trials: np.ndarray):
    R = mean_covariance(trials)
    n = len(trials)

    w, V = np.linalg.eigh(R)

    if w.min() <= 0:
        raise ValueError("R is not positive definite.")

    R_inv_sqrt = V @ np.diag(w**-0.5) @ V.T

    aligned = np.empty_like(trials)

    for i in range(n):
        aligned[i] = R_inv_sqrt @ trials[i]

    return aligned

def check_alignment(aligned: np.ndarray):
    R = mean_covariance(aligned)
    identity = np.eye(R.shape[0], dtype=R.dtype)
    return float(np.max(np.abs(R - identity)))


if __name__ == "__main__":

    with open(Path(SPLITS_PATH), "r", encoding='utf-8') as splits_file:
        data = json.load(splits_file)

    for subject in data['validation']:
        for mode in ("real", "imagined"):
            trials, _ = load_person(subject, mode)
            aligned = align(trials)
            before = check_alignment(trials)
            after = check_alignment(aligned)
            print(f"S{subject:03d} {mode}: before {before:.1f}, after {after:.1e}")