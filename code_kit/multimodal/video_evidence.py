from __future__ import annotations

from pathlib import Path

import cv2


def sample_video_frames(video_path: str | Path, every_n_frames: int = 30) -> list[dict]:
    path = str(video_path)
    capture = cv2.VideoCapture(path)
    if not capture.isOpened():
        raise ValueError(f"Cannot open video: {path}")

    samples: list[dict] = []
    frame_index = 0
    previous_gray = None

    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if frame_index % every_n_frames == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            motion = 0.0
            if previous_gray is not None:
                diff = cv2.absdiff(previous_gray, gray)
                motion = float(diff.mean())
            samples.append(
                {
                    "frame": frame_index,
                    "width": int(frame.shape[1]),
                    "height": int(frame.shape[0]),
                    "mean_brightness": float(gray.mean()),
                    "motion_from_previous_sample": motion,
                }
            )
            previous_gray = gray
        frame_index += 1

    capture.release()
    return samples


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser()
    parser.add_argument("video_file")
    parser.add_argument("--every", type=int, default=30)
    args = parser.parse_args()
    print(json.dumps(sample_video_frames(args.video_file, args.every), indent=2))

