"""Extract evenly spaced, timestamp-matched rectified stereo samples from a rosbag2 bag.

This is intentionally a data-audit tool: it writes a contact sheet and a manifest before
any beam-detector tuning is attempted.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from rosbags.rosbag2 import Reader
from rosbags.typesys import Stores, get_typestore


LEFT_TOPIC = "/left/image_rect"
RIGHT_TOPIC = "/right/image_rect"
TYPESTORE = get_typestore(Stores.ROS2_HUMBLE)


def image_to_bgr(message) -> np.ndarray:
    """Convert a ROS sensor_msgs/Image payload to uint8 BGR for audit rendering."""
    height, width = int(message.height), int(message.width)
    encoding = message.encoding.lower()
    raw = np.frombuffer(message.data, dtype=np.uint8)

    if encoding in {"mono8", "8uc1"}:
        image = raw.reshape(height, int(message.step))[:, :width]
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    if encoding in {"rgb8", "8uc3"}:
        image = raw.reshape(height, int(message.step))[:, : width * 3].reshape(height, width, 3)
        return cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    if encoding == "bgr8":
        return raw.reshape(height, int(message.step))[:, : width * 3].reshape(height, width, 3)
    if encoding in {"rgba8", "bgra8"}:
        image = raw.reshape(height, int(message.step))[:, : width * 4].reshape(height, width, 4)
        conversion = cv2.COLOR_RGBA2BGR if encoding == "rgba8" else cv2.COLOR_BGRA2BGR
        return cv2.cvtColor(image, conversion)
    raise ValueError(f"Unsupported image encoding: {message.encoding}")


def load_stereo_messages(bag_path: Path) -> tuple[list[tuple[int, object]], list[tuple[int, object]]]:
    left, right = [], []
    with Reader(bag_path) as reader:
        connections = [c for c in reader.connections if c.topic in {LEFT_TOPIC, RIGHT_TOPIC}]
        for connection, timestamp, rawdata in reader.messages(connections=connections):
            message = TYPESTORE.deserialize_cdr(rawdata, connection.msgtype)
            if connection.topic == LEFT_TOPIC:
                left.append((timestamp, message))
            else:
                right.append((timestamp, message))
    return left, right


def nearest_by_timestamp(messages: list[tuple[int, object]], timestamp: int) -> tuple[int, object]:
    timestamps = np.asarray([entry[0] for entry in messages], dtype=np.int64)
    index = int(np.argmin(np.abs(timestamps - timestamp)))
    return messages[index]


def label_frame(image: np.ndarray, text: str) -> np.ndarray:
    rendered = image.copy()
    cv2.rectangle(rendered, (0, 0), (min(rendered.shape[1], 520), 32), (0, 0, 0), -1)
    cv2.putText(rendered, text, (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1, cv2.LINE_AA)
    return rendered


def make_contact_sheet(frames: list[np.ndarray], columns: int, cell_width: int) -> np.ndarray:
    if not frames:
        raise ValueError("No frames supplied")
    scale = cell_width / frames[0].shape[1]
    cell_height = int(round(frames[0].shape[0] * scale))
    rows = int(np.ceil(len(frames) / columns))
    canvas = np.zeros((rows * cell_height, columns * cell_width, 3), dtype=np.uint8)
    for index, frame in enumerate(frames):
        resized = cv2.resize(frame, (cell_width, cell_height), interpolation=cv2.INTER_AREA)
        row, column = divmod(index, columns)
        canvas[row * cell_height : (row + 1) * cell_height, column * cell_width : (column + 1) * cell_width] = resized
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("bag", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--cell-width", type=int, default=480)
    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)
    left, right = load_stereo_messages(args.bag)
    if not left or not right:
        raise RuntimeError(f"Missing stereo topics: left={len(left)}, right={len(right)}")

    sample_indices = np.linspace(0, len(left) - 1, min(args.samples, len(left)), dtype=int)
    left_frames, right_frames, manifest = [], [], []
    for output_index, left_index in enumerate(sample_indices):
        left_timestamp, left_message = left[left_index]
        right_timestamp, right_message = nearest_by_timestamp(right, left_timestamp)
        left_image = image_to_bgr(left_message)
        right_image = image_to_bgr(right_message)
        offset_ms = (right_timestamp - left_timestamp) / 1e6

        left_path = args.output / f"sample_{output_index:03d}_left.png"
        right_path = args.output / f"sample_{output_index:03d}_right.png"
        cv2.imwrite(str(left_path), left_image)
        cv2.imwrite(str(right_path), right_image)
        left_frames.append(label_frame(left_image, f"L {left_index:04d}  t={left_timestamp / 1e9:.3f}s"))
        right_frames.append(label_frame(right_image, f"R  dt={offset_ms:+.3f} ms"))
        manifest.append(
            {
                "sample": output_index,
                "left_index": int(left_index),
                "left_timestamp_ns": int(left_timestamp),
                "right_timestamp_ns": int(right_timestamp),
                "right_minus_left_ms": offset_ms,
                "shape": [int(left_image.shape[0]), int(left_image.shape[1]), int(left_image.shape[2])],
                "left_encoding": left_message.encoding,
                "right_encoding": right_message.encoding,
                "left_file": left_path.name,
                "right_file": right_path.name,
            }
        )

    cv2.imwrite(str(args.output / "contact_sheet_left.png"), make_contact_sheet(left_frames, args.columns, args.cell_width))
    cv2.imwrite(str(args.output / "contact_sheet_right.png"), make_contact_sheet(right_frames, args.columns, args.cell_width))
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({"left_count": len(left), "right_count": len(right), "samples": len(manifest)}, indent=2))


if __name__ == "__main__":
    main()
