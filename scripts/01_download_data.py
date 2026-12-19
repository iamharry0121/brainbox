from mne.datasets import eegbci
from pathlib import Path
from config import SUBJECTS, RUNS, DATA_DIR

data_file_paths = eegbci.load_data(subjects=SUBJECTS, runs=RUNS, path=DATA_DIR,update_path=False)
