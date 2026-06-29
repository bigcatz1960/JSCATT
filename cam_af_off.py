import cv2

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Try disabling autofocus
cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)

# Try forcing focus to infinity
cap.set(cv2.CAP_PROP_FOCUS, 0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("cam", frame)
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
