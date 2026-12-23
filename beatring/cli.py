import argparse
import sys
import os

from beatring.colors import extract_colors
from beatring.audio import analyze_audio
from beatring.renderer import prepare_background, render_frame
from beatring.exporter import export_video

def main():
    parser = argparse.ArgumentParser(prog="beatring", description="Turn a song and a picture into a music video")
    parser.add_argument("--audio", required=True, help="Path to an audio file (MP3/WAV)")
    parser.add_argument("--image", required=True, help="Path to a background image (JPG/PNG)")
    parser.add_argument("--output", default="output.mp4", help="Output video path (default: output.mp4)")
    parser.add_argument("--fps", type=int, default=30, help="Frames per second (default: 30)")
    parser.add_argument("--duration", type=float, default=None, help="Optional clip duration cap in seconds")

    args = parser.parse_args()

    if not os.path.exists(args.audio):
        print(f"Error: Audio file not found: {args.audio}")
        sys.exit(1)

    if not os.path.exists(args.image):
        print(f"Error: Image file not found: {args.image}")
        sys.exit(1)

    print(f"Extracting colors from {args.image}...")
    primary_color, secondary_color = extract_colors(args.image)
    print(f"Primary Color: {primary_color}, Secondary Color: {secondary_color}")

    print(f"Analyzing audio {args.audio}...")
    audio_data = analyze_audio(args.audio, fps=args.fps, duration=args.duration)

    n_frames = audio_data['n_frames']
    duration = audio_data['duration']
    print(f"Analysis complete: {n_frames} frames, {duration:.2f} seconds.")

    print("Preparing background image...")
    bg_image = prepare_background(args.image, size=(1920, 1080))

    print("Rendering...")

    def get_frame_data(idx):
        if idx < 0 or idx >= n_frames:
            return None
        return {
            'fft': audio_data['fft_bands'][idx],
            'rms': audio_data['rms'][idx],
            'is_beat': audio_data['beats'][idx],
            'onset': audio_data['onset_env'][idx]
        }

    def render_func(frame_idx):
        current_data = get_frame_data(frame_idx)
        prev_data = get_frame_data(frame_idx - 1) if frame_idx > 0 else current_data
        # Halfway between the last frame and this one, so the bars don't jitter
        return render_frame(bg_image, primary_color, secondary_color, current_data, prev_data, 0.5)

    print(f"Exporting video to {args.output}...")
    export_video(args.output, args.audio, render_func, n_frames, args.fps)

    print(f"Done! Saved to {args.output}")

if __name__ == "__main__":
    main()
