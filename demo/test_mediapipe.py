import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(0)

print("MediaPipe Hand Detection Test")
print("Press ESC key to exit")

frame_count = 0

while True:
    ret, frame = camera.read()

    if not ret:
        print("Failed to capture frame")
        break

    frame_count += 1
    frame = cv2.flip(frame, 1)
    height, width, _ = frame.shape

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        print(f"Frame {frame_count}: Hand detected!")
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )
            wrist = hand_landmarks.landmark[0]
            print(f"  Wrist: X={wrist.x:.2f}, Y={wrist.y:.2f}")

    cv2.imshow("MediaPipe Hand Detection", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
