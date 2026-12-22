import mne
import pandas as pd
from pathlib import Path
from config import EDF_DIR, RESULTS_DIR
import warnings


def summarize_file(path: Path):

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        raw = mne.io.read_raw_edf(input_fname=path, preload=False, verbose=False)

    counts = raw.annotations.count()
    return {
        "file": path.stem,
        "subject": path.stem[:4],
        "run":int(path.stem[5:]),
        "sampling_rate": raw.info["sfreq"],
        "channel_count": int(len(raw.ch_names)),
        "duration": float(raw.duration),
        "T0": counts.get("T0", 0),
        "T1": counts.get("T1", 0),
        "T2": counts.get("T2", 0),
        "warned": len(caught) > 0
    }


tls = []
for item in sorted(EDF_DIR.glob("S[0-9][0-9][0-9]/*.edf")):
    if item.is_file():
        try:
            tls.append(summarize_file(item))
        except Exception as e:
            tls.append({"file": item.stem, "error": str(e)})

df = pd.DataFrame(tls)
print(df.shape)
df.to_csv(path_or_buf=Path(RESULTS_DIR, "edf_summary.csv"), index=False)
