import cv2

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Try to force 720p
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    print("Frame shape:", frame.shape)  # <--- REAL resolution

    cv2.imshow("JSCATT Camera Test", frame)
    if cv2.waitKey(1) == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
