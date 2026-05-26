import numpy as np
import math
from scipy import signal
from scipy.signal import resample, sosfiltfilt
from sklearn.cross_decomposition import CCA


def resample_eeg_data(x, target_samples):
    resample_list = []
    for channel in range(x.shape[0]):
        resample_list.append(resample(x[channel], target_samples))
    return np.array(resample_list)


class SSVEPClassifier:
    def __init__(self, fs=250, num_harmonics=5, num_subbands=5,
                 target_freqs=None, target_phases=None, n_components=1):
        self.fs = fs
        self.num_harmonics = num_harmonics
        self.num_subbands = num_subbands
        self.n_components = n_components
        self.target_freqs = target_freqs if target_freqs is not None else [8, 9, 10, 11, 12, 13]
        self.target_phases = target_phases
        self.fb_coefs = [math.pow(i, -1.25) + 0.25 for i in range(1, num_subbands + 1)]
        self._sos_filters = self._design_filters()

    def _design_filters(self):
        nyq = self.fs / 2.0
        passband = [6, 14, 22, 30, 38, 46, 54]
        stopband = [4, 10, 16, 24, 32, 40, 48]
        high_pass = min(80.0, nyq - 5)
        high_stop = min(90.0, nyq - 1)
        filters = []
        for i in range(self.num_subbands):
            Wp = [passband[i] / nyq, high_pass / nyq]
            Ws = [stopband[i] / nyq, high_stop / nyq]
            N, Wn = signal.cheb1ord(Wp, Ws, 3, 40)
            sos = signal.cheby1(N, 0.5, Wn, 'bandpass', output='sos')
            filters.append(sos)
        return filters

    def filter_bank(self, eeg):
        n_channels, n_samples = eeg.shape
        result = np.zeros((self.num_subbands, n_channels, n_samples))
        for i in range(self.num_subbands):
            result[i, :, :] = sosfiltfilt(self._sos_filters[i], eeg, axis=1)
        return result

    def get_reference_signals(self, n_samples):
        t = np.arange(n_samples) / self.fs
        references = []
        for idx, freq in enumerate(self.target_freqs):
            phase = self.target_phases[idx] if self.target_phases is not None else 0.0
            ref = []
            for h in range(1, self.num_harmonics + 1):
                ref.append(np.sin(2 * np.pi * h * freq * t + h * phase))
                ref.append(np.cos(2 * np.pi * h * freq * t + h * phase))
            references.append(np.array(ref))
        return np.array(references)

    def _cca_corr(self, X, Y):
        cca = CCA(self.n_components)
        n_freq = Y.shape[0]
        result = np.zeros(n_freq)
        for i in range(n_freq):
            cca.fit(X.T, Y[i].T)
            x_a, y_b = cca.transform(X.T, Y[i].T)
            result[i] = np.max(np.abs(np.corrcoef(x_a[:, 0], y_b[:, 0])[0, 1]))
        return result

    def classify_scores(self, eeg, n_samples=None):
        if n_samples is None:
            n_samples = eeg.shape[1]
        eeg_segment = eeg[:, :n_samples]
        ref = self.get_reference_signals(n_samples)
        fb_data = self.filter_bank(eeg_segment)
        result = np.zeros(len(self.target_freqs))
        for fb_i in range(self.num_subbands):
            x = fb_data[fb_i, :, :]
            w = self.fb_coefs[fb_i]
            result += w * (self._cca_corr(x, ref) ** 2)
        return result

    def classify(self, eeg):
        scores = self.classify_scores(eeg)
        return np.argmax(scores) + 1

    def classify_adaptive(self, eeg, min_seconds=2.0, max_seconds=4.0,
                          step_seconds=0.5, confidence_threshold=1.3):
        min_samp = int(min_seconds * self.fs)
        max_samp = min(int(max_seconds * self.fs), eeg.shape[1])
        step_samp = int(step_seconds * self.fs)

        scores = None
        for n_samp in range(min_samp, max_samp + 1, step_samp):
            scores = self.classify_scores(eeg, n_samp)
            sorted_scores = np.sort(scores)[::-1]
            confidence = sorted_scores[0] / (sorted_scores[1] + 1e-10)
            if confidence > confidence_threshold:
                return np.argmax(scores) + 1, n_samp / self.fs, confidence

        return np.argmax(scores) + 1, max_samp / self.fs, confidence


# --- Backward-compatible wrapper ---

_default_classifier_6class = None
_default_classifier_8class = None


def fbcca_classify(data):
    global _default_classifier_6class
    if _default_classifier_6class is None:
        _default_classifier_6class = SSVEPClassifier(
            fs=250, num_harmonics=5, num_subbands=5,
            target_freqs=[8, 9, 10, 11, 12, 13],
            target_phases=None, n_components=1
        )
    return _default_classifier_6class.classify(data)


def fbcca_classify_8class(data, freqs=None, phases=None):
    global _default_classifier_8class
    if freqs is None:
        freqs = [8, 9, 10, 11, 12, 13, 14, 15]
    if phases is None:
        phases = [0, 0.15, 0.3, 0.45, 0.60, 0.75, 0.9, 0]
    if _default_classifier_8class is None:
        _default_classifier_8class = SSVEPClassifier(
            fs=250, num_harmonics=5, num_subbands=5,
            target_freqs=freqs, target_phases=phases, n_components=1
        )
    return _default_classifier_8class.classify(data)
