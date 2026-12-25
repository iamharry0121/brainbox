# brainbox

Scripts to download, verify, and check the PhysioNet EEG Motor Movement/Imagery dataset for weird recordings before analysis, plus a small signal-processing class and demo.

## About

I wrote these checks because quiet bugs kept slipping past me before I even got to the actual EEG analysis. Early on, a bad path caused my script to find zero files and exit without throwing an error. Once I fixed that and ran the checks for real, I noticed three subjects on the default runs were recorded at 128 Hz instead of 160 Hz. Catching stuff like that up front saves a lot of headaches later.

brainbox handles the sanity checks before you dig into the PhysioNet EEG Motor Movement/Imagery dataset (109 subjects, 64 channels, 160 Hz nominal rate). By default it uses runs 3, 4, 7, 8, 11, and 12, though you can tweak those in `scripts/config.py`. It downloads the files with MNE-Python, checks them against PhysioNet's SHA-256 hashes, and builds a summary table with sampling rate, channel count, length, event counts, and warnings. Then a flagging script runs six rules against that table: sampling rate, channel count, length, rest events, left/right events, and warnings. On the default runs, it flags five people total, including the three recorded at 128 Hz.

There's also Wave in `practice/wave.py`, a small class for making synthetic waves, adding noise, band-pass filtering, computing power spectra, and plotting. Loading a channel from a real EDF file (`from_edf`) is still experimental—I haven't tested it on a real recording yet. If you run `demo/demo.py`, it puts a 10 Hz wave through an 8–13 Hz band-pass filter so you can watch it pass through while a stronger 50 Hz wave gets knocked out. You don't need the dataset for the demo, just the Python dependencies.

## Files

- `scripts/config.py` – paths and default run settings (runs 3, 4, 7, 8, 11, and 12)
- `scripts/01_download_data.py` – downloads the dataset
- `scripts/02_verify_checksums.py` – checks SHA-256 hashes
- `scripts/03_check_subjects.py` – builds the recording summary table
- `scripts/04_flag_subjects.py` – flags mismatched recordings using the six rules
- `practice/wave.py` – the Wave signal-processing class
- `demo/demo.py` and `demo/wave_demo.png` – the filtering demo

`data/` and `results/` are in `.gitignore`, so they aren't tracked in the repo.

## Setup

You'll need Python 3.11 or newer (the checksum script uses a function added in 3.11). Install the dependencies with:

```bash
pip install -r requirements.txt
```

## Usage

The scripts import `config`, so run them from inside `scripts/`:

```bash
cd scripts
```

Then run them in order:

```bash
python 01_download_data.py
python 02_verify_checksums.py
python 03_check_subjects.py
python 04_flag_subjects.py
```

- `01_download_data.py` downloads the files into `data/`.
- `02_verify_checksums.py` checks every downloaded file against PhysioNet's SHA-256 list (needs an internet connection to grab the hash list).
- `03_check_subjects.py` inspects the recordings and writes `results/edf_summary.csv`.
- `04_flag_subjects.py` applies the six rules (sampling rate, channel count, length, rest events, left/right events, and warnings) and writes `results/flagged_subjects.csv`.

Example verification output:

```text
654 files checked, 0 mismatches, 0 missing
```

Example results from the flagging script on the default runs:

| Rule | Bad recordings | People |
| --- | --- | --- |
| sampling rate not 160 Hz | 18 | S088, S092, S100 |
| channel count not 64 | 0 | none |
| length outside 122 to 126 s | 2 | S089, S104 |
| left/right events not 15 | 20 | S088, S089, S092, S100, S104 |
| rest events not 15 | 20 | S088, S089, S092, S100, S104 |
| MNE warning while reading | 6 | S100 |

That's five flagged people out of 109, leaving 104 clean ones (for the default runs only).

## Quick Demo

Once you've run `pip install -r requirements.txt`, you can run the demo from the repo root without downloading the dataset:

```bash
python demo/demo.py
```

## What Went Wrong & What I Learned

- An early path bug made my script return empty without failing loudly.
- You can't assume every recording in a public dataset has the same sampling rate—catching three people at 128 Hz instead of 160 Hz on the default runs proved why checking the data first is worth it.

## Help from AI

I used Claude (by Anthropic) while putting this together to review my scripts and explain errors. The download, checksum, summary, and flagging scripts are my own work.

## Credits & License

Dataset: Schalk, G. (2009). EEG Motor Movement/Imagery Dataset (version 1.0.0). PhysioNet. https://doi.org/10.13026/C28G6P. See also Schalk, G., McFarland, D. J., Hinterberger, T., Birbaumer, N., & Wolpaw, J. R. (2004). BCI2000: A General-Purpose Brain-Computer Interface (BCI) System. *IEEE Transactions on Biomedical Engineering, 51*(6), 1034–1043, and Goldberger, A. L., et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals. *Circulation, 101*(23), e215–e220.

License: No license yet, so all rights are reserved. The dataset has its own license on PhysioNet, so check that before reusing the data.
