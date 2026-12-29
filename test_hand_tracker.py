# Lightweight mock objects, synthetic image arrays, and the function under test
from types import SimpleNamespace
import numpy as np
from hand_tracker import track_hands


# Mock replacement for MediaPipe's HandLandmarker so tests run fast and offline
# without downloading or executing the real ML model
class DummyDetector:
    def __init__(self, with_hand: bool = False):
        self.with_hand = with_hand

    # Return either empty detections or one synthetic "Right" hand with all 21
    # landmarks placed at the center (0.5, 0.5) of the frame
    def detect(self, _mp_image):
        if not self.with_hand:
            return SimpleNamespace(hand_landmarks=[], handedness=[])
        landmarks = [SimpleNamespace(x=0.5, y=0.5) for _ in range(21)]
        handedness = [[SimpleNamespace(category_name="Right")]]
        return SimpleNamespace(hand_landmarks=[landmarks], handedness=handedness)


# Verify track_hands draws annotations on a copy instead of modifying the input
def test_track_hands_does_not_mutate_input():
    # Create a blank 120x160 BGR image with a known sentinel pixel at (0, 0)
    bgr = np.zeros((120, 160, 3), dtype=np.uint8)
    bgr[0, 0] = [10, 20, 30]
    out = track_hands(bgr, DummyDetector(with_hand=True), mirror=False)

    # Confirm output shape matches, original input pixel is untouched,
    # and the output image actually received drawn landmarks/labels
    assert out.shape == bgr.shape
    assert bgr[0, 0].tolist() == [10, 20, 30]
    assert np.any(out != bgr)


# Verify mirror=True flips the frame horizontally along the vertical axis
def test_track_hands_mirrors_cleanly():
    # Place a single white pixel at row 10, column 5 in a 60x80 image
    bgr = np.zeros((60, 80, 3), dtype=np.uint8)
    bgr[10, 5] = [255, 255, 255]
    out = track_hands(bgr, DummyDetector(with_hand=False), mirror=True)

    # After horizontal flip on width 80, column 5 should map to column 74 (80 - 1 - 5)
    assert out[10, 74].tolist() == [255, 255, 255]