from pathlib import Path

#settings
SUBJECTS = list(range(1,110))
RUNS = [3,4,7,8,11,12]
SEED = 2077
VALIDATION_SIZE = 10
N_TEST_GROUPS = 5

#directories
BASE_DIR = Path(__file__).parent.parent

DATA_DIR = Path(BASE_DIR, 'data')
DATA_DIR.mkdir(parents=True, exist_ok=True)

EDF_DIR = Path(DATA_DIR, 'MNE-eegbci-data', 'files', 'eegmmidb', '1.0.0')

RESULTS_DIR = Path(BASE_DIR, "results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

#excluded subjects
FLAGGED_CSV = Path(RESULTS_DIR, "flagged_subjects.csv")
