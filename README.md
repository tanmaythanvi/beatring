# beatring

Give it a song and a picture, and it makes a video: a ring of bars that follows the music, in the colors of the picture.

![A frame of the demo video](docs/frame.jpg)

- The two most vivid colors of the picture become the colors of the bars.
- There are 64 bars, one per frequency band, and the ring grows a little when the song gets louder.
- Loud bars glow, and the picture flashes on each beat.
- The output is a 1920x1080 MP4 (H.264 and AAC) with the original audio.

## Install

```bash
git clone https://github.com/tanmaythanvi/beatring.git
cd beatring
pip install .
```

It needs Python 3.9 or newer. FFmpeg comes with MoviePy.

## Use

```bash
beatring --audio song.mp3 --image cover.jpg
```

| Option | What it does | Default |
| --- | --- | --- |
| `--audio` | The song: MP3, WAV, FLAC and so on | |
| `--image` | The background picture. It is cropped to 16:9 and darkened | |
| `--output` | Where the video goes | `output.mp4` |
| `--fps` | Frames per second | `30` |
| `--duration` | Only the first seconds of the song | the whole song |

To try it without a song:

```bash
python make_demo.py
beatring --audio demo.wav --image demo.png --output demo.mp4
```

Every frame is drawn on the CPU, so a whole song takes a while. Use `--duration 15` to check the look first.

## How it works

1. `colors.py` picks the accent colors with ColorThief.
2. `audio.py` reads the song with librosa and calculates loudness, 64 mel bands, onsets and beats, once per video frame.
3. `renderer.py` draws the bars, their glow and the beat flash with Pillow.
4. `exporter.py` puts the frames and the song together with MoviePy.

## Tests

```bash
pip install ".[test]"
pytest
```
