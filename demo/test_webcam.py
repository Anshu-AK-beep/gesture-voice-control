import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Could not open webcam!")
    exit()

print("Webcam opened successfully.")
print("Press ESC key to exit.")

while True:
    ret, frame = camera.read()

    if not ret:
        print("Failed to capture frame")
        break

    cv2.imshow("Webcam Test", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC key
        break

camera.release()
cv2.destroyAllWindows()
print("Webcam test completed.")
