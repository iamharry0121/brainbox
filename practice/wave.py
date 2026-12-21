import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import welch, butter, sosfiltfilt


class Wave:

    def __init__(self, fs: float, duration: float, seed: int | None = None):
        self.fs = fs
        self.duration = duration
        self.n_samples: int = round(fs * duration)
        self.t: np.ndarray = np.arange(self.n_samples) / fs
        self.signal: np.ndarray = np.zeros(self.n_samples)
        self.seed = seed
        self.rng = np.random.default_rng(seed)

    @classmethod
    def from_array(cls, data: np.ndarray, fs: float, seed: int | None = None):
        data = np.asarray(data, dtype=float)
        if data.ndim != 1:
            raise ValueError("data must be a 1D array")
        wave = cls(fs=fs, duration=len(data) / fs, seed=seed)
        wave.signal = data.copy()
        return wave

    @classmethod
    def from_edf(cls, path, channel: str | int = 0, seed: int | None = None):
        import mne
        raw = mne.io.read_raw_edf(input_fname=path, preload=True, verbose=False)
        if isinstance(channel, str):
            index = raw.ch_names.index(channel)
        else:
            index = channel
        data = raw.get_data(picks=[index])[0]
        return cls.from_array(data, fs=raw.info["sfreq"], seed=seed)

    def add_wave(self, frequency: float, amplitude: float):
        self.signal += amplitude * np.sin(2 * np.pi * frequency * self.t)

    def add_noise(self, strength: float):
        self.signal += self.rng.normal(loc=0.0, scale=strength, size=self.n_samples)

    def weaken(self, start_time: float = 0, end_time: float | None = None, factor: float = 1.0):
        start_index = round(start_time * self.fs)
        end_index = self.n_samples if end_time is None else round(end_time * self.fs)
        self.signal[start_index:end_index] *= factor

    def plot_wave(self,
                  signal: np.ndarray | None = None,
                  fig_x: float = 10.0,
                  fig_y: float = 4.0,
                  title: str | None = None,
                  x_label: str | None = None,
                  y_label: str | None = None,
                  grid: bool = False):
        target = self.signal if signal is None else signal
        plt.figure(figsize=(fig_x, fig_y))
        plt.plot(self.t, target, color="b", lw=1.5)
        if title is not None:
            plt.title(title)
        if x_label is not None:
            plt.xlabel(x_label)
        if y_label is not None:
            plt.ylabel(y_label)
        plt.grid(grid)
        plt.show()

    def bandpass_filter(self, N: int, Wn: tuple[float, float]) -> np.ndarray:
        sos = butter(N=N, Wn=Wn, btype="bandpass", output="sos", fs=self.fs)
        return sosfiltfilt(sos=sos, x=self.signal)

    def get_psd(self, signal: np.ndarray | None = None, nperseg: int | None = None):
        target = self.signal if signal is None else signal
        if nperseg is None:
            nperseg = round(self.fs)
        freqs, psd = welch(target, fs=self.fs, nperseg=min(nperseg, len(target)))
        return freqs, psd


if __name__ == "__main__":
    wave1 = Wave(fs=250, duration=3.0, seed=42)
    wave1.add_wave(10.0, 2.0)
    wave1.add_wave(50.0, 5.0)
    wave1.add_noise(0.3)
    wave1.weaken(0.7, 1.3, 0.2)
    wave1.plot_wave(title="Graph 1", x_label="Time(s)", y_label="Amplitude", grid=True)
    filtered = wave1.bandpass_filter(4, (8.0, 13.0))
    wave1.plot_wave(filtered, title="Graph 2", x_label="Time(s)", y_label="Amplitude", grid=True)
