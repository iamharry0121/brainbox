# brainbox

Tools to download, verify, and summarize the PhysioNet EEG Motor Movement/Imagery dataset and flag recordings that don't match the rest, plus a small signal-processing class and demo.

## About

I started writing these checks because I kept running into quiet bugs before I could even start analyzing EEG data. Early on, a bad path bug made my script find zero files and exit like nothing had happened. Once the checks ran properly, I found three people on the default runs recorded at 128 Hz instead of 160 Hz. Catching oddities like that up front saves a lot of confusion later.

**brainbox** covers the checking steps before real analysis on the PhysioNet EEG Motor Movement/Imagery dataset (109 subjects, 64 channels, 160 Hz nominal rate). Default runs are 3, 4, 7, 8, 11, and 12, and you can change them in `scripts/config.py`. The pipeline downloads the files with MNE-Python, verifies them against PhysioNet's SHA-256 checksums, and builds a summary table with sampling rate, channel count, length, event counts, and warnings. A flagging script then checks six rules against that table: sampling rate, channel count, length, rest events, left/right events, and warnings. On the default runs, it flags five people total, including those three at 128 Hz.

The repo also has `Wave` in `practice/wave.py`, a small class for making synthetic waves, adding noise, band-pass filtering, computing power spectra, and plotting. Loading a channel from a real EDF file (`from_edf`) is experimental and has not been tested on a real recording yet. Running `demo/demo.py` puts a 10 Hz wave through an 8 to 13 Hz band-pass filter so you can see it come through while a stronger 50 Hz wave gets knocked out. You don't need the dataset download for the demo, just the Python dependencies first.

## Files

* `scripts/config.py` with paths and default run settings (runs 3, 4, 7, 8, 11, and 12)
* `scripts/01_download_data.py` to download the dataset
* `scripts/02_verify_checksums.py` to check SHA-256 hashes
* `scripts/03_check_subjects.py` to build the recording summary table
* `scripts/04_flag_subjects.py` to flag mismatched recordings using the six rules
* `practice/wave.py` with the `Wave` signal-processing class
* `demo/demo.py` and `demo/wave_demo.png` for the filtering demo

Note that `data/` and `results/` are not tracked in the repository because they are listed in `.gitignore`.

## Setup

Requires Python 3.11 or newer (the checksum script uses a function introduced in Python 3.11). Install the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

The scripts import `config`, so run them from inside `scripts/`:

```bash
cd scripts
```

Run these four scripts in order:

```bash
python 01_download_data.py
python 02_verify_checksums.py
python 03_check_subjects.py
python 04_flag_subjects.py
```

* `01_download_data.py` downloads the dataset files into `data/`.
* `02_verify_checksums.py` checks every downloaded file against PhysioNet's SHA-256 list. It fetches the hash list from PhysioNet, so it needs an internet connection.
* `03_check_subjects.py` inspects the recordings and writes `results/edf_summary.csv`.
* `04_flag_subjects.py` applies the six rules (sampling rate, channel count, length, rest events, left/right events, and warnings) and writes `results/flagged_subjects.csv`.

Example verification output:

```text
654 files checked, 0 mismatches, 0 missing
```

Example results from the flagging script on the default runs:

| Rule | Bad recordings | People |
|---|---|---|
| sampling rate not 160 Hz | 18 | S088, S092, S100 |
| channel count not 64 | 0 | none |
| length outside 122 to 126 s | 2 | S089, S104 |
| left/right events not 15 | 20 | S088, S089, S092, S100, S104 |
| rest events not 15 | 20 | S088, S089, S092, S100, S104 |
| MNE warning while reading | 6 | S100 |

That is five flagged people out of 109, so 104 are left. The numbers are for the default runs only.

## Quick Demo

After `pip install -r requirements.txt`, run the demo from the repository root without downloading the dataset:

```bash
python demo/demo.py
```

![Wave demo](demo/wave_demo.png)

## What Went Wrong & What I Learned

* A path bug early on made my script return empty without blowing up.
* Assuming every recording in a public dataset uses the same sampling rate is risky. Finding three people at 128 Hz instead of 160 Hz on the default runs showed why checking the data before analysis matters.

## Help from AI

I used Claude (an AI assistant made by Anthropic) while building this. It reviewed my scripts and explained errors. The download, checksum, summary and flagging scripts are my own work.

## Credits & License

* **Dataset:** Schalk, G. (2009). EEG Motor Movement/Imagery Dataset (version 1.0.0). PhysioNet. https://doi.org/10.13026/C28G6P. See also Schalk, G., McFarland, D. J., Hinterberger, T., Birbaumer, N., & Wolpaw, J. R. (2004). BCI2000: A General-Purpose Brain-Computer Interface (BCI) System. *IEEE Transactions on Biomedical Engineering*, 51(6), 1034–1043, and Goldberger, A. L., et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals. *Circulation*, 101(23), e215–e220.
* **License:** No license yet, so all rights are reserved by the author. The dataset has its own license on PhysioNet, so check it before reusing the data.
