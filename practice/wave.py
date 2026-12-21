import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import welch,butter,sosfiltfilt

class Wave:

    def __init__(self, fs: float, duration: float, seed: int):
        self.fs = fs # how many snapshots do you wanna take a second/sampling rate per second
        self.duration = duration # how long the whole signal lasts
        self.n_samples: int = round(fs*duration) # total num of snapshots in the signal, eg. fs(160) * duration(4) = n_samples(640)
        self.t: np.ndarray = np.arange(self.n_samples)/fs # when each snapshot happened, eg. 1 at 0, 2 at 0.00625, ...
        self.signal: np.ndarray = np.zeros(self.n_samples)
        self.seed = seed
        self.rng = np.random.default_rng(self.seed)

    def add_wave(self, frequency: float, amplitude: float):
        #wave math
        self.y = amplitude * np.sin(np.pi*2*frequency*self.t) 
        self.signal += self.y

    def add_noise(self, strength: float):

        noise = self.rng.normal(loc=0.0, scale=strength, size=self.n_samples)

        self.signal+=noise

    def weaken(self, start_time: float | int=0, end_time: float | int | None=None, factor: float = 1.0):

        start_index = round(start_time*self.fs)

        #if no end time is given, default to very end of signal
        if end_time is None:
            end_index = self.n_samples
        else:
            end_index = round(end_time*self.fs)

        self.signal[start_index:end_index] *= factor

    def plot_wave(self,
                t: np.ndarray,
                signal: np.ndarray,  
                fig_x: float = 10.0, 
                fig_y: float = 4.0, 
                title: str | None = None, 
                x_label: str | None = None, 
                y_label: str | None = None,
                grid: bool = False):

        plt.figure(figsize=(fig_x, fig_y))
        plt.plot(t, signal, color='b', lw=1.5)

        if title is not None:
            plt.title(title)
        if x_label is not None:
            plt.xlabel(x_label)
        if y_label is not None:
            plt.ylabel(y_label)

        plt.grid(grid)
        plt.show()

    def bandpass_filter(self, N:int, Wn:tuple[float, float]):
        #N is how strictly the filter cuts frequencies
        #Wn is the bounds, either int or tuple
        filter_recipe = butter(N=N, Wn=Wn, btype='bandpass', output='sos', fs=self.fs)
        filtered_signal = sosfiltfilt(sos=filter_recipe, x=self.signal)

        return filtered_signal

    def get_psd(self, signal: np.ndarray | None = None, nperseg: int | None = None):

        target = self.signal if signal is None else signal #the signal to be analyzed
        freqs, psd = welch(target, fs=self.fs, nperseg=min(round(self.fs), len(target)))

        return freqs, psd

if __name__ == "__main__":

    wave1 = Wave(fs=250, duration=3.0, seed=42)

    wave1.add_wave(10.0, 2.0)
    wave1.add_wave(50.0, 5.0)

    wave1.add_noise(0.3)
    wave1.weaken(0.7, 1.3, 0.2)

    wave1.plot_wave(wave1.t, wave1.signal, 10, 4, "Graph 1", "Time(s)", "Amplitude", True)

    filtered = wave1.bandpass_filter(4, (8.0, 13.0))

    wave1.plot_wave(wave1.t, filtered, 10, 4, "Graph 2", "Time(s)", "Amplitude", True)
