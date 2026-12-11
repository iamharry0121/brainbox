from mne.datasets import eegbci
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(BASE_DIR, 'data')
DATA_DIR.mkdir(parents=True, exist_ok=True)

subjects = list(range(1,110))
runs = [3,4,7,8,11,12]

data_file_paths = eegbci.load_data(subjects=subjects, runs=runs, path=DATA_DIR,update_path=False)

print(len(data_file_paths)) #js checking if i got everything