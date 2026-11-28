"""Prepare the garage field recordings. Requires numpy, scipy and soundfile."""

from hashlib import sha256
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import sys

import numpy as np
from scipy import signal
import soundfile as sf


RATE = 48_000
OUTPUT = Path(__file__).resolve().parent / "garage_refit"
SOURCES = {
    "computer_fans": (
        "sample-pc.mp3", "https://cdn.freesound.org/previews/381/381258_1303681-hq.mp3",
        "824c933e4c148b7287c34badf6ea2124827142249d19482e20e0558092657f3e",
        "dav0r", "d0 gentle Computer hum with hard drive access",
        "https://freesound.org/s/381258/", "https://creativecommons.org/publicdomain/zero/1.0/",
    ),
    "ventilation": (
        "sample-vent.wav", "https://bigsoundbank.com/UPLOAD/bwf-en/0174.wav",
        "e1b510d302605dfd5db7885c8260cbd6aada4ef4a90c9b4efc88291de43f55ed",
        "Joseph SARDIN", "Ventilation #2",
        "https://bigsoundbank.com/ventilation-2-s0174.html", "https://creativecommons.org/publicdomain/zero/1.0/",
    ),
    "solder_flux": (
        "sample-iron.mp3", "https://cdn.freesound.org/previews/319/319939_5415774-hq.mp3",
        "2b94c99831dad6fda650f58a25f397325e7edf98ce44d3ca5e0988920728e256",
        "Weave of K. (kev_durr), Freesound", "Sizzling Wet Sponge",
        "https://freesound.org/s/319939/", "https://creativecommons.org/licenses/by/4.0/",
    ),
}


def load_recording(folder, source):
    filename, url, digest = source[:3]
    path = folder / filename
    if not path.exists():
        with urlopen(url, timeout=90) as response:
            path.write_bytes(response.read())
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Source recording does not match the reference: {filename}")
    samples, rate = sf.read(path, always_2d=True)
    mono = samples.mean(axis=1)
    divisor = gcd(rate, RATE)
    return signal.resample_poly(mono, RATE // divisor, rate // divisor)


def equalize(samples, low, high):
    band = signal.butter(2, [low, high], btype="bandpass", fs=RATE, output="sos")
    return signal.sosfiltfilt(band, samples)


def loop(samples, start, duration, overlap):
    # Put the splice inside the clip. The file boundary is adjacent source audio.
    start, count, cross = (round(value * RATE) for value in (start, duration, overlap))
    section = samples[start:start + count + cross]
    angle = np.linspace(0, np.pi / 2, cross)
    splice = section[count:] * np.cos(angle) + section[:cross] * np.sin(angle)
    return np.concatenate((section[cross:count], splice))


def prepare(name, samples):
    if name == "computer_fans":
        # Steady idle section, with the case rumble rolled off below the fan.
        return loop(equalize(samples, 115, 4000), 21.5, 38, 1.0), -27.0
    if name == "ventilation":
        return loop(equalize(samples, 68, 3200), 3.0, 25, .75), -23.0
    # Sustained middle of the iron contact. Roblox fades both edges on interaction.
    return loop(equalize(samples, 650, 4500), 5.05, 3.20, .42), -28.0


def build(folder):
    OUTPUT.mkdir(exist_ok=True)
    for name, source in SOURCES.items():
        samples, level = prepare(name, load_recording(folder, source))
        samples *= 10 ** (level / 20) / np.sqrt(np.mean(samples**2))
        assert np.max(np.abs(samples)) < .9
        with sf.SoundFile(OUTPUT / f"{name}.wav", "w", RATE, 1, subtype="PCM_16") as output:
            output.title = source[4]
            output.artist = source[3]
            output.comment = f"Excerpt edited and equalized for Hardware Factory. {source[5]} {source[6]}"
            output.write(samples)
        print(f"{name}: {len(samples) / RATE:.2f}s, {level:g} dBFS RMS")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        build(Path(sys.argv[1]))
    else:
        with TemporaryDirectory() as cache:
            build(Path(cache))
