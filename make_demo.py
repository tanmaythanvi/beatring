"""Writes demo.wav and demo.png, so that beatring can be tried without a song at hand."""

import numpy as np
from PIL import Image
from scipy.io import wavfile

RATE = 44100
BEAT = 0.5  # seconds, so 120 beats per minute
CHORDS = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]


def make_song(path):
    """Four chords over a bass line, with a kick on the beat and a hi-hat between the beats."""
    noise = np.random.default_rng(1)
    bars = []
    for chord in CHORDS:
        t = np.arange(int(RATE * BEAT * 4)) / RATE
        in_beat = t % BEAT
        bar = np.zeros_like(t)
        for note in chord:
            for overtone in range(1, 13):
                bar += 0.10 / overtone * np.sin(2 * np.pi * note * overtone * t)
        bar *= 0.6 + 0.4 * in_beat / BEAT  # quieter while the kick sounds
        bar += 0.35 * np.sin(2 * np.pi * chord[0] / 2 * t)
        bar += 0.9 * np.sin(2 * np.pi * (45 * in_beat - 4 * np.exp(-30 * in_beat))) * np.exp(-9 * in_beat)
        bar += 0.25 * noise.standard_normal(t.size) * np.exp(-45 * ((t + BEAT / 2) % BEAT))
        bars.append(bar)
    song = np.concatenate(bars)
    wavfile.write(path, RATE, np.int16(song / np.abs(song).max() * 32767))
    print(f"Wrote {path}")


def make_picture(path, width=1920, height=1080):
    """An evening sky: orange at the horizon, blue at the top, and a low sun."""
    y, x = np.mgrid[0:height, 0:width].astype(float)
    down = (y / height)[..., None]
    sky = np.array([28, 32, 110]) * (1 - down) + np.array([255, 120, 60]) * down
    sun = np.exp(-((x - width * 0.7) ** 2 + (y - height * 0.75) ** 2) / (2 * 220**2))[..., None]
    Image.fromarray(np.uint8(sky + (np.array([255, 190, 90]) - sky) * sun)).save(path)
    print(f"Wrote {path}")


if __name__ == "__main__":
    make_song("demo.wav")
    make_picture("demo.png")
