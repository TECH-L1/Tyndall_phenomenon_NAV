"""H6b detector: identical to detect.py except the image is reduced with the per-pixel MAXIMUM channel
instead of luminance. This stands in for luminance-matched sources: the simulator's red/blue emitters have
low luminance (0.299/0.114 weights) and were not detected, which would not happen with matched white LEDs.
Every constant of detect.py is unchanged.
"""
import numpy as np
import detect as _d


def to_value(img_bgr):
    if img_bgr.ndim == 2:
        return img_bgr.astype(np.float32)
    return img_bgr.max(axis=2).astype(np.float32)


_d.to_luma = to_value
detect_frame = _d.detect_frame
