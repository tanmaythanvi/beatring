import numpy as np
from PIL import Image
from scipy.io import wavfile

from beatring.audio import analyze_audio
from beatring.colors import extract_colors
from beatring.renderer import prepare_background, render_frame


def _song(path, seconds=3, rate=22050):
    """A tone with a click every half second."""
    t = np.arange(seconds * rate) / rate
    wave = 0.2 * np.sin(2 * np.pi * 220 * t)
    wave[(t % 0.5) < 0.01] += 0.8
    wavfile.write(path, rate, np.int16(wave / np.abs(wave).max() * 32767))


def test_there_is_one_set_of_values_per_video_frame(tmp_path):
    _song(tmp_path / "song.wav")

    song = analyze_audio(str(tmp_path / "song.wav"), fps=30, n_bins=64)

    assert song["fft_bands"].shape == (song["n_frames"], 64)
    assert abs(song["n_frames"] - 90) <= 1
    assert 0 <= song["fft_bands"].min() and song["fft_bands"].max() <= 1
    assert song["beats"].any()


def test_the_duration_can_be_limited(tmp_path):
    _song(tmp_path / "song.wav")

    song = analyze_audio(str(tmp_path / "song.wav"), fps=30, duration=1)

    assert abs(song["n_frames"] - 30) <= 1


def test_the_accent_color_comes_from_the_picture(tmp_path):
    picture = Image.new("RGB", (200, 100), (40, 40, 40))
    picture.paste((230, 30, 30), (0, 0, 100, 100))
    picture.save(tmp_path / "cover.png")

    red, green, blue = extract_colors(str(tmp_path / "cover.png"))[0]

    assert red > 180 and green < 80 and blue < 80


def test_louder_bands_have_longer_bars(tmp_path):
    Image.new("RGB", (640, 360), (90, 90, 90)).save(tmp_path / "cover.png")
    background = prepare_background(str(tmp_path / "cover.png"), size=(640, 360))

    def lit_pixels(level):
        data = {"fft": np.full(64, level), "rms": 0.5, "is_beat": False, "onset": 0.0}
        frame = render_frame(background, (255, 0, 0), (255, 0, 0), data, data, 1.0)
        assert frame.size == (640, 360)
        return int((np.asarray(frame)[:, :, 0] > 150).sum())

    assert lit_pixels(0.9) > lit_pixels(0.3) > 0
