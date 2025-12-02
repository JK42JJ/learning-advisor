"""
Test Data Generation Script
Generates synthetic test data for development and testing
"""

import os
import json
import numpy as np
from datetime import datetime

# Try to import soundfile, use fallback if not available
try:
    import soundfile as sf
    HAS_SOUNDFILE = True
except ImportError:
    HAS_SOUNDFILE = False
    print("Warning: soundfile not available, using numpy for audio generation")

try:
    import cv2
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    print("Warning: cv2 not available, skipping video generation")


def generate_synthetic_audio(output_path: str, duration: float = 5.0,
                            sr: int = 16000, audio_type: str = "speech"):
    """
    Generate synthetic audio for testing

    Args:
        output_path: Output file path
        duration: Duration in seconds
        sr: Sample rate
        audio_type: Type of audio (speech, noise, silence)
    """
    samples = int(sr * duration)

    if audio_type == "speech":
        # Simulate speech-like frequencies (formants around 500Hz, 1500Hz, 2500Hz)
        t = np.linspace(0, duration, samples)
        audio = (
            0.3 * np.sin(2 * np.pi * 200 * t) +
            0.2 * np.sin(2 * np.pi * 500 * t) +
            0.15 * np.sin(2 * np.pi * 1500 * t) +
            0.1 * np.sin(2 * np.pi * 2500 * t)
        )
        # Add amplitude modulation to simulate speech rhythm
        modulation = 0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)
        audio = audio * modulation
        # Add some noise
        audio += 0.05 * np.random.randn(samples)

    elif audio_type == "noise":
        # White noise with some filtering
        audio = 0.3 * np.random.randn(samples)
        # Simple low-pass filter effect
        for i in range(1, len(audio)):
            audio[i] = 0.9 * audio[i-1] + 0.1 * audio[i]

    elif audio_type == "music":
        # Simple music-like pattern
        t = np.linspace(0, duration, samples)
        # Major chord frequencies (C4, E4, G4)
        audio = (
            0.25 * np.sin(2 * np.pi * 261.63 * t) +
            0.25 * np.sin(2 * np.pi * 329.63 * t) +
            0.25 * np.sin(2 * np.pi * 392.00 * t)
        )
        # Add rhythm
        beat = np.sin(2 * np.pi * 2 * t)
        audio = audio * (0.5 + 0.5 * np.abs(beat))

    else:  # silence
        audio = 0.01 * np.random.randn(samples)

    # Normalize
    audio = audio / np.max(np.abs(audio)) * 0.8
    audio = audio.astype(np.float32)

    # Save
    if HAS_SOUNDFILE:
        sf.write(output_path, audio, sr)
    else:
        # Fallback: save as raw numpy
        np.save(output_path.replace('.wav', '.npy'), audio)
        print(f"  Saved as numpy array: {output_path.replace('.wav', '.npy')}")

    return audio


def generate_synthetic_video(output_path: str, duration: float = 5.0,
                            fps: int = 30, resolution: tuple = (640, 480),
                            scenario: str = "focused"):
    """
    Generate synthetic video with face-like patterns

    Args:
        output_path: Output file path
        duration: Duration in seconds
        fps: Frames per second
        resolution: Video resolution (width, height)
        scenario: Scenario type (focused, distracted, sleepy)
    """
    if not HAS_CV2:
        print(f"  Skipping video generation (cv2 not available): {output_path}")
        return None

    width, height = resolution
    total_frames = int(fps * duration)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    for frame_idx in range(total_frames):
        # Create frame with gradient background
        frame = np.ones((height, width, 3), dtype=np.uint8) * 200

        # Draw face-like ellipse in center
        center_x = width // 2
        center_y = height // 2

        # Add movement based on scenario
        if scenario == "distracted":
            # More head movement
            center_x += int(50 * np.sin(frame_idx * 0.1))
            center_y += int(30 * np.cos(frame_idx * 0.15))
        elif scenario == "sleepy":
            # Gradual downward movement
            center_y += int(20 * (frame_idx / total_frames))

        # Draw face
        cv2.ellipse(frame, (center_x, center_y), (80, 100), 0, 0, 360, (220, 180, 150), -1)

        # Draw eyes
        eye_y = center_y - 20
        left_eye_x = center_x - 30
        right_eye_x = center_x + 30

        eye_height = 10
        if scenario == "sleepy":
            # Eyes gradually close
            eye_height = max(2, 10 - int(8 * frame_idx / total_frames))

        cv2.ellipse(frame, (left_eye_x, eye_y), (15, eye_height), 0, 0, 360, (50, 50, 50), -1)
        cv2.ellipse(frame, (right_eye_x, eye_y), (15, eye_height), 0, 0, 360, (50, 50, 50), -1)

        # Draw mouth
        mouth_y = center_y + 40
        cv2.ellipse(frame, (center_x, mouth_y), (25, 10), 0, 0, 180, (150, 100, 100), -1)

        out.write(frame)

    out.release()
    return output_path


def create_metadata(data_dir: str, files_info: list) -> dict:
    """Create metadata JSON for test data"""
    metadata = {
        "created": datetime.now().isoformat(),
        "description": "Synthetic test data for engagement detection MVP",
        "files": files_info
    }

    metadata_path = os.path.join(data_dir, "metadata.json")
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return metadata


def main():
    """Generate all test data"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data", "raw")

    # Create directories
    dirs = [
        os.path.join(data_dir, "videos", "focused"),
        os.path.join(data_dir, "videos", "distracted"),
        os.path.join(data_dir, "videos", "sleepy"),
        os.path.join(data_dir, "audio", "speech"),
        os.path.join(data_dir, "audio", "noise"),
        os.path.join(data_dir, "audio", "music"),
    ]

    for d in dirs:
        os.makedirs(d, exist_ok=True)

    files_info = []

    # Generate audio files
    print("Generating audio files...")
    audio_types = [
        ("speech", "speech", 0.9),
        ("noise", "noise", 0.3),
        ("music", "music", 0.5),
    ]

    for audio_type, subdir, expected_engagement in audio_types:
        for i in range(3):
            filename = f"{audio_type}_{i+1}.wav"
            filepath = os.path.join(data_dir, "audio", subdir, filename)
            print(f"  Generating {filepath}...")
            generate_synthetic_audio(filepath, duration=5.0, audio_type=audio_type)
            files_info.append({
                "path": f"audio/{subdir}/{filename}",
                "type": "audio",
                "category": audio_type,
                "duration": 5.0,
                "expected_engagement": expected_engagement
            })

    # Generate video files
    print("\nGenerating video files...")
    video_scenarios = [
        ("focused", 0.9),
        ("distracted", 0.4),
        ("sleepy", 0.2),
    ]

    for scenario, expected_engagement in video_scenarios:
        for i in range(2):
            filename = f"{scenario}_{i+1}.mp4"
            filepath = os.path.join(data_dir, "videos", scenario, filename)
            print(f"  Generating {filepath}...")
            generate_synthetic_video(filepath, duration=5.0, scenario=scenario)
            files_info.append({
                "path": f"videos/{scenario}/{filename}",
                "type": "video",
                "category": scenario,
                "duration": 5.0,
                "expected_engagement": expected_engagement
            })

    # Create metadata
    print("\nCreating metadata...")
    metadata = create_metadata(data_dir, files_info)
    print(f"  Created metadata with {len(files_info)} files")

    print("\n✅ Test data generation complete!")
    print(f"   Location: {data_dir}")
    print(f"   Audio files: {sum(1 for f in files_info if f['type'] == 'audio')}")
    print(f"   Video files: {sum(1 for f in files_info if f['type'] == 'video')}")


if __name__ == "__main__":
    main()
