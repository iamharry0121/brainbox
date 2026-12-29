from pathlib import Path
from mne.decoding import CSP
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
import numpy as np
from config import EPOCHS_DIR, SAMPLING_RATE, SPLITS_PATH, SEED
import json

#quieting mne
import mne
mne.set_log_level("WARNING")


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


def build_model(n_components: int = 6, shrinkage: bool = False):
    csp = CSP(n_components=n_components)

    if shrinkage:
        lda = LinearDiscriminantAnalysis(solver='lsqr', shrinkage='auto')
    else:
        lda = LinearDiscriminantAnalysis()

    return make_pipeline(csp, lda)


def sanity_check(subject, task, use_alignment: bool = False):
    trials, labels = load_person(subject, task)

    if use_alignment:
        trials = align(trials)

    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    scores = cross_val_score(build_model(), trials, labels, cv=folds)

    return scores


if __name__ == "__main__":

    with open(Path(SPLITS_PATH), "r", encoding='utf-8') as splits_file:
        data = json.load(splits_file)

    for subject in data['validation']:
        for mode in ("real", "imagined"):
            trials, _ = load_person(subject, mode)
            aligned = align(trials)
            before = check_alignment(trials)
            after = check_alignment(aligned)
            print(f"S{subject:03d} {mode}: raw {before:.1f}, after alignment {after:.1e}")

    print(build_model())
    print(build_model(n_components=4, shrinkage=True))

    means = {
        ("real", False): [],
        ("real", True): [],
        ("imagined", False): [],
        ("imagined", True): [],
    }

    for subject in data["validation"]:
        for mode in ("real", "imagined"):
            for use_alignment in (False, True):
                scores = sanity_check(subject, mode, use_alignment)
                mean_score = scores.mean()
                means[(mode, use_alignment)].append(mean_score)
                align_label = "align" if use_alignment else "no align"
                print(
                    f"S{subject:03d} {mode:<8} {align_label:<8} "
                    f"{scores.round(2)} mean {mean_score:.2f}"
                )

    for (mode, use_alignment), values in means.items():
        align_label = "align" if use_alignment else "no align"
        print(f"{mode:<8} {align_label:<8} {np.mean(values):.2f}")
