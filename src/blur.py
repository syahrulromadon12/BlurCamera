"""Blur effects application."""

import cv2
import numpy as np


def apply_blur(frame: np.ndarray, kernel_size: int) -> np.ndarray:
    """Apply Gaussian blur to frame with given kernel size.

    Args:
        frame: Input video frame (BGR).
        kernel_size: Size of Gaussian kernel. 0 or negative disables blur.

    Returns:
        Blurred frame or original if kernel_size <= 0.
    """
    if kernel_size <= 0:
        return frame

    # GaussianBlur needs an odd kernel size
    if kernel_size % 2 == 0:
        kernel_size += 1

    return cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)
