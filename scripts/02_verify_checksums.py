from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(BASE_DIR, 'data', 'MNE-eegbci-data', 'files', 'eegmmidb', '1.0.0')



checksum_df = pd.read_csv(filepath_or_buffer="https://physionet.org/files/eegmmidb/1.0.0/SHA256SUMS.txt", sep=r'\s+', header=None)
checksum_df = checksum_df[checksum_df[1].str.endswith('.edf',na=False)]

print(checksum_df.head())
print(checksum_df.shape)