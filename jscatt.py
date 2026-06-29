import cv2
import numpy as np

class ZeroSystem:
    def __init__(self, cx, cy):
        self.cx = cx
        self.cy = cy
        self.camera_offset = np.array([0.0, 0.0])
        self.gun_samples = []
        self.gun_offset = np.array([0.0, 0.0])

    def to_centered(self, centroid):
        """Convert raw centroid (pixel coords) → centered coords."""
        x, y = centroid
        return np.array([x - self.cx, y - self.cy], dtype=float)

    def set_camera_zero(self, centroid):
        centered = self.to_centered(centroid)
        self.camera_offset = centered
        print("Camera zero set:", self.camera_offset)

    def add_gun_sample(self, centroid):
        centered = self.to_centered(centroid)
        corrected = centered - self.camera_offset
        self.gun_samples.append(corrected)
        print("Gun sample:", corrected)

    def finalize_gun_zero(self):
        if len(self.gun_samples) == 0:
            return
        self.gun_offset = np.mean(self.gun_samples, axis=0)
        print("Gun zero set:", self.gun_offset)

    def apply(self, centroid):
        centered = self.to_centered(centroid)
        corrected = centered - self.camera_offset - self.gun_offset
        return corrected


def main():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cap.set(cv2.CAP_PROP_FPS, 60)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

    # Wait for a valid frame
    frame = None
    while frame is None:
        ret, frame = cap.read()

    h, w = frame.shape[:2]

    cx, cy = w // 2, h // 2

    zero = ZeroSystem(cx, cy)
    mode = "idle"

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        # FIX MIRRORING
        frame = cv2.flip(frame, 1)

        # Draw crosshair at image center
        cv2.line(frame, (cx - 20, cy), (cx + 20, cy), (255, 0, 0), 2)
        cv2.line(frame, (cx, cy - 20), (cx, cy + 20), (255, 0, 0), 2)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        centroid = None
        if contours:
            c = max(contours, key=cv2.contourArea)
            M = cv2.moments(c)
            if M["m00"] != 0:
                cx_raw = int(M["m10"] / M["m00"])
                cy_raw = int(M["m01"] / M["m00"])
                centroid = (cx_raw, cy_raw)
                cv2.circle(frame, centroid, 5, (0,255,0), -1)

        key = cv2.waitKey(1) & 0xFF

        # Mode indicator
        if mode == "idle":
            cv2.putText(frame, "Press C to zero camera", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        elif mode == "zero_gun":
            cv2.putText(frame, "ZERO GUN: SPACE x5-10, then F", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        elif mode == "tracking":
            cv2.putText(frame, "TRACKING", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 3)

        # ====== MODES ======
        if key == ord('c') and centroid is not None:
            zero.set_camera_zero(centroid)
            mode = "zero_gun"

        if mode == "zero_gun":
            cv2.putText(frame, "ZERO GUN: Press SPACE 5-10 times, then F",
                        (20,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

            if key == 32 and centroid is not None:  # SPACE
                zero.add_gun_sample(centroid)

            if key == ord('f'):
                zero.finalize_gun_zero()
                mode = "tracking"

        if mode == "tracking":
            cv2.putText(frame, "TRACKING", (20,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 3)

            if centroid is not None:
                corrected = zero.apply(centroid)

                # Clamp to screen
                x2 = int(np.clip(corrected[0] + cx, 0, w-1))
                y2 = int(np.clip(corrected[1] + cy, 0, h-1))

                cv2.circle(frame, (x2, y2), 6, (0,0,255), -1)

                cv2.putText(frame,
                            f"Corrected: {corrected[0]:.1f}, {corrected[1]:.1f}",
                            (20,80), cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                            (0,255,255), 2)

        cv2.imshow("JSCATT", frame)
        cv2.imshow("Thresh", thresh)

        if key == 27:  # ESC
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
