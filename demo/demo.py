import sys
from pathlib import Path

import numpy as np
import matplotlib

if "--show" not in sys.argv:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "practice"))
from wave import Wave

OUT = Path(__file__).resolve().parent / "wave_demo.png"

w = Wave(fs=250, duration=3.0, seed=42)
w.add_wave(10.0, 2.0)
w.add_wave(50.0, 5.0)
w.add_noise(0.3)
w.weaken(0.7, 1.3, 0.2)

filtered = w.bandpass_filter(4, (8.0, 13.0))

freqs, psd_raw = w.get_psd()
_, psd_filt = w.get_psd(filtered)

peak_raw = freqs[np.argmax(psd_raw)]
peak_filt = freqs[np.argmax(psd_filt)]
band = (freqs >= 49) & (freqs <= 51)
removed = psd_filt[band].max() / psd_raw[band].max()

print("Built a 3 s signal at 250 Hz: 10 Hz (amp 2) + 50 Hz (amp 5) + noise,")
print("with the 0.7 s to 1.3 s section weakened to 20%.")
print(f"Strongest frequency before filtering: {peak_raw:.1f} Hz")
print(f"Strongest frequency after 8-13 Hz band-pass: {peak_filt:.1f} Hz")
print(f"Power left at 50 Hz after filtering: {removed:.2e} of the original")

fig, axes = plt.subplots(3, 1, figsize=(10, 9))

axes[0].plot(w.t, w.signal, color="tab:blue", lw=1)
axes[0].axvspan(0.7, 1.3, color="tab:orange", alpha=0.2, label="weakened section")
axes[0].set(title="Raw signal: 10 Hz + 50 Hz + noise", xlabel="Time (s)", ylabel="Amplitude")
axes[0].legend(loc="upper right")

axes[1].plot(w.t, filtered, color="tab:green", lw=1.5)
axes[1].axvspan(0.7, 1.3, color="tab:orange", alpha=0.2)
axes[1].set(title="After 8 to 13 Hz band-pass: only the 10 Hz wave is left", xlabel="Time (s)", ylabel="Amplitude")

axes[2].semilogy(freqs, psd_raw, label="raw", color="tab:blue")
axes[2].semilogy(freqs, psd_filt, label="filtered", color="tab:green")
axes[2].set(title="Power spectrum", xlabel="Frequency (Hz)", ylabel="Power")
axes[2].legend()

for ax in axes:
    ax.grid(True, alpha=0.3)

fig.tight_layout()
fig.savefig(OUT, dpi=130)
print(f"Saved {OUT.name}")

if "--show" in sys.argv:
    plt.show()
