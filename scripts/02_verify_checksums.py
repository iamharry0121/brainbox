from pathlib import Path
import pandas as pd
import hashlib 
from config import RUNS

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(BASE_DIR, 'data', 'MNE-eegbci-data', 'files', 'eegmmidb', '1.0.0')

checksum_df = pd.read_csv(
    filepath_or_buffer="https://physionet.org/files/eegmmidb/1.0.0/SHA256SUMS.txt", 
    sep=r'\s+', 
    header=None, 
    names=["hash", "path"]
)

tls = [
    checksum_df[checksum_df["path"].str.endswith(f'R{run:02d}.edf', na=False)]
    for run in RUNS
]

final_checksum_df = (
    pd.concat(tls)
    .sort_values(by='path')
    .reset_index(drop=True)
)

def hash_file(filepath, algorithm="sha256"):
    with open(filepath, 'rb') as f:
        digest = hashlib.file_digest(f, algorithm)
    return digest.hexdigest()

expected_hashes = dict(zip(final_checksum_df["path"], final_checksum_df["hash"]))

checked = 0
mismatches = []
found_paths = set()

for item in sorted(DATA_DIR.glob("S[0-9][0-9][0-9]/*.edf")):
    if item.is_file():
        rel_path = f"{item.parent.name}/{item.name}"
        if rel_path not in expected_hashes:
            continue
            
        checked += 1
        found_paths.add(rel_path)
        
        if hash_file(item) != expected_hashes[rel_path]:
            mismatches.append(rel_path)

missing = sorted(set(expected_hashes.keys()) - found_paths)

print(f"{checked} files checked, {len(mismatches)} mismatches, {len(missing)} missing.")
