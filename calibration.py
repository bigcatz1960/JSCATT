import numpy as np

class Zeroing:
    def __init__(self, frame_width, frame_height):
        # Raw camera center
        self.cx_raw = frame_width // 2
        self.cy_raw = frame_height // 2

        # Offsets
        self.camera_offset = np.array([0.0, 0.0])
        self.gun_offset = np.array([0.0, 0.0])

        self.gun_samples = []

    def set_camera_zero(self, bull_centroid):
        bx, by = bull_centroid
        self.camera_offset = np.array([bx - self.cx_raw, by - self.cy_raw])
        print("Camera zero set:", self.camera_offset)

    def add_gun_sample(self, corrected_centroid):
        self.gun_samples.append(corrected_centroid)

    def finalize_gun_zero(self):
        if len(self.gun_samples) == 0:
            return
        self.gun_offset = np.mean(self.gun_samples, axis=0)
        print("Gun zero set:", self.gun_offset)

    def apply(self, centroid):
        """Apply camera zero + gun zero to a raw centroid."""
        x, y = centroid
        v = np.array([x, y])
        v -= self.camera_offset
        v -= self.gun_offset
        return v
