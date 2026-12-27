from pathlib import Path

# settings
SUBJECTS = list(range(1, 110))
REAL_MOVEMENT_RUNS = [3, 7, 11]
IMAGINED_MOVEMENT_RUNS = [4, 8, 12]
RUNS = sorted(REAL_MOVEMENT_RUNS + IMAGINED_MOVEMENT_RUNS)
SAMPLING_RATE = 160
SEED = 2077
VALIDATION_SIZE = 10
N_TEST_GROUPS = 5
FREQUENCY_BAND = (8, 30)
START_TIME = 0.0  # lwk a placeholder
END_TIME = 4.0

# directories
BASE_DIR = Path(__file__).parent.parent

DATA_DIR = Path(BASE_DIR, "data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

EDF_DIR = Path(DATA_DIR, "MNE-eegbci-data", "files", "eegmmidb", "1.0.0")

RESULTS_DIR = Path(BASE_DIR, "results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

EPOCHS_DIR = Path(RESULTS_DIR, "epochs")
EPOCHS_DIR.mkdir(parents=True, exist_ok=True)

SPLITS_PATH = Path(BASE_DIR, "splits.json")

# excluded subjects
FLAGGED_CSV = Path(RESULTS_DIR, "flagged_subjects.csv")