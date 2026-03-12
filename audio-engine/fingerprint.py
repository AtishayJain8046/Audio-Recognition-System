import librosa
import numpy as np
import hashlib
from scipy.ndimage import maximum_filter


SAMPLE_RATE = 16000
N_FFT = 4096
HOP_LENGTH = 512

PEAK_NEIGHBORHOOD_SIZE = 12
MIN_AMPLITUDE = 10

FAN_VALUE = 20
MIN_TIME_DELTA = 1
MAX_TIME_DELTA = 250


def load_audio(path):
    audio,sr = librosa.load(path, sr=SAMPLE_RATE, mono=True)
    print("Loaded audio length (seconds):", len(audio) / SAMPLE_RATE)

    return audio

def spectogram(audio):
    stft = librosa.stft(audio, n_fft=N_FFT, hop_length=HOP_LENGTH)
    spectrogram = np.abs(stft)
    return spectrogram
def find_peaks(spectogram):
    neighborhood = maximum_filter(
        spectogram,
        size=PEAK_NEIGHBORHOOD_SIZE
    )
    peaks = (spectogram == neighborhood) & (spectogram >= MIN_AMPLITUDE)
    freq_idxs, time_idxs = np.where(peaks)
    return list(zip(freq_idxs, time_idxs))

def generate_hashes(peaks):
    fingerprints = []

    peaks.sort(key=lambda x: x[1])

    for i in range(len(peaks)):
        for j in range(1, FAN_VALUE):
            if (i + j) < len(peaks):
                freq1 = peaks[i][0]
                time1 = peaks[i][1]
                freq2 = peaks[i + j][0]
                time2 = peaks[i + j][1]
                time_delta = time2 - time1

                if MIN_TIME_DELTA <= time_delta <= MAX_TIME_DELTA:
                    hash_input = f"{freq1}|{freq2}|{time_delta}"
                    h = hashlib.sha1(hash_input.encode('utf-8'))
                    fingerprint = (h.hexdigest()[:20], time1)
                    fingerprints.append(fingerprint)
    return fingerprints
def fingerprint(path):
    audio = load_audio(path)
    spec = spectogram(audio)
    peaks = find_peaks(spec)
    hashes = generate_hashes(peaks)
    return hashes