import mne
from config import EDF_DIR, FREQUENCY_BAND, START_TIME, END_TIME, IMAGINED_MOVEMENT_RUNS, REAL_MOVEMENT_RUNS, EPOCHS_DIR, SPLITS_PATH
from pathlib import Path
import numpy as np
import json

def apply_filter(subject: int, run: int):

    raw = mne.io.read_raw_edf(input_fname=Path(EDF_DIR, f"S{subject:03d}", f"S{subject:03d}R{run:02d}.edf"), preload=True, verbose=False)

    low, high = FREQUENCY_BAND
    raw.filter(low, high, verbose=False)

    return raw


def trial_splitter(edf: mne.io.BaseRaw):

    events, event_id = mne.events_from_annotations(edf, verbose=False)

    t1_epochs = mne.Epochs(edf, events, event_id={'T1': event_id['T1']}, tmin=START_TIME, tmax=END_TIME, baseline=None, preload=True, verbose=False)
    t2_epochs = mne.Epochs(edf, events, event_id={'T2': event_id['T2']}, tmin=START_TIME, tmax=END_TIME, baseline=None, preload=True, verbose=False)

    #trials
    left_trials = t1_epochs.get_data()
    right_trials = t2_epochs.get_data()
    all_trials = np.concatenate((left_trials, right_trials), axis=0)

    #labels (0 is left, 1 is right)
    left_labels = np.zeros(left_trials.shape[0], dtype=int) 
    right_labels = np.ones (right_trials.shape[0], dtype=int) 
    all_labels = np.concatenate([left_labels, right_labels])

    
    return all_trials, all_labels


def get_person_data(subject: int, type_of_run: str):
    mode = type_of_run.lower()
    if mode == "real":
        runs = REAL_MOVEMENT_RUNS
    elif mode == "imagined":
        runs = IMAGINED_MOVEMENT_RUNS
    else:
        raise ValueError('Please enter either "real" or "imagined".')

    trials = []
    labels = []

    for run in runs:
        filtered = apply_filter(subject=subject, run=run)
        trial, label = trial_splitter(edf=filtered)
        trials.append(trial)
        labels.append(label)

    stacked_trials = np.concatenate(trials, axis=0)
    stacked_labels = np.concatenate(labels)

    return stacked_trials, stacked_labels

def save_person(subject: int, output_dir: Path = EPOCHS_DIR):
    output_dir.mkdir(parents=True, exist_ok=True)
    real_trials, real_labels = get_person_data(subject, "real")
    imagined_trials, imagined_labels = get_person_data(subject, "imagined")

    out_path = Path(output_dir, f"S{subject:03d}.npz")
    np.savez_compressed(
        out_path,
        real_trials=real_trials,
        real_labels=real_labels,
        imagined_trials=imagined_trials,
        imagined_labels=imagined_labels,
    )
    return len(real_labels), len(imagined_labels)


def save_validation_split(splits_path: Path = SPLITS_PATH, output_dir: Path = EPOCHS_DIR):
    with open(splits_path, "r", encoding="utf-8") as f:
        splits = json.load(f)

    val_subjects = splits["validation"]
    for idx, subject in enumerate(val_subjects, start=1):
        subj_id = int(subject)
        n_real, n_imagined = save_person(subj_id, output_dir=output_dir)
        print(f"[{idx}/{len(val_subjects)}] S{subj_id:03d}: real={n_real}, imagined={n_imagined}")


if __name__ == "__main__":
    save_validation_split()
