import cv2
import mediapipe as mp

# Use the improved finger counting function here
def is_finger_extended(landmarks, tip_id, pip_id):
    return landmarks[tip_id].y < landmarks[pip_id].y

def improved_count_extended_fingers(hand_landmarks):
    landmarks = hand_landmarks.landmark
    fingers_extended = []
    
    wrist_x = landmarks[0].x
    thumb_tip_x = landmarks[4].x
    if abs(thumb_tip_x - wrist_x) > 0.12:
        fingers_extended.append(1)
    else:
        fingers_extended.append(0)
    
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    
    for tip, pip in zip(finger_tips, finger_pips):
        if landmarks[tip].y < landmarks[pip].y:
            fingers_extended.append(1)
        else:
            fingers_extended.append(0)

    return sum(fingers_extended), fingers_extended

def recognize_gesture(hand_landmarks):
    num_fingers, pattern = improved_count_extended_fingers(hand_landmarks)
    
    # Fist
    if num_fingers == 0:
        return "FIST"
    # Open Palm
    elif num_fingers == 5:
        return "OPEN_PALM"
    # Peace Sign (Index + Middle fingers up)
    elif num_fingers == 2 and pattern[1] == 1 and pattern[2] == 1:
        return "PEACE_SIGN"
    # Letter W (3 middle fingers up)
    elif num_fingers == 3 and pattern[1:4] == [1, 1, 1]:
        return "LETTER_W"
    # Index Pointer (Index only)
    elif num_fingers == 1 and pattern[1] == 1:
        return "INDEX_POINTER"
    # Thumb Up (only thumb)
    elif num_fingers == 1 and pattern[0] == 1:
        return "THUMBS_UP"
    else:
        return "UNKNOWN"

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

camera = cv2.VideoCapture(0)

print("Gesture Recognizer")
print("Try: FIST, OPEN_PALM, PEACE_SIGN, LETTER_W, INDEX_POINTER, THUMBS_UP")
print("Press ESC to exit")

last_gesture = None

while True:
    ret, frame = camera.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        gesture = recognize_gesture(hand_landmarks)
        cv2.putText(frame, f"Gesture: {gesture}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)

        if gesture != last_gesture:
            print(f"Detected Gesture: {gesture}")
            last_gesture = gesture
    else:
        cv2.putText(frame, "No hand detected", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3)
        last_gesture = None

    cv2.imshow("Gesture Recognition", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
