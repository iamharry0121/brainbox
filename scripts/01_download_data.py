from mne.datasets import eegbci
from pathlib import Path
from config import SUBJECTS, RUNS

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(BASE_DIR, 'data')
DATA_DIR.mkdir(parents=True, exist_ok=True)


data_file_paths = eegbci.load_data(subjects=SUBJECTS, runs=RUNS, path=DATA_DIR,update_path=False)
