from config import EPOCHS_DIR, SAMPLING_RATE
import numpy as np
from pathlib import Path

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


if __name__ == "__main__":
    trials_0, labels_0 = load_person(14, 'real')
    print("Offset 0's trials:", trials_0.shape, "labels:", labels_0.shape)

    trials_1, labels_1 = load_person(14, 'real', start_offset=0.5)
    print("Offset 0.5's trials:", trials_1.shape, "labels:", labels_1.shape)