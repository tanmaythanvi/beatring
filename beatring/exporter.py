import numpy as np
from moviepy import VideoClip, AudioFileClip
from tqdm import tqdm

def export_video(output_path, audio_path, render_func, n_frames, fps):
    """
    Assembles the rendered frames and original audio into a final MP4 video.

    render_func: A function that takes a frame index and returns the frame as a PIL image.
    """

    pbar = tqdm(total=n_frames, desc="Rendering Frames")

    def make_frame(t):
        # t * fps can end up just below the frame number
        frame_idx = min(round(t * fps), n_frames - 1)
        frame_array = np.array(render_func(frame_idx))
        pbar.update(1)
        return frame_array

    duration = n_frames / fps

    # Create the video clip
    video = VideoClip(make_frame, duration=duration)

    # Attach audio
    audio = AudioFileClip(audio_path)

    # The audio can be a little shorter than the last frame
    actual_duration = min(duration, audio.duration) if audio.duration else duration
    audio = audio.subclipped(0, actual_duration)
    video = video.with_audio(audio)

    video.write_videofile(
        output_path,
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        logger=None,  # tqdm shows the progress
    )

    pbar.close()
    audio.close()
    video.close()
