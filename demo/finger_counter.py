import cv2
import mediapipe as mp
import math

def is_finger_extended(landmarks, tip_id, pip_id):
    # Check if finger tip is higher than middle joint (PIP) in image coordinates
    return landmarks[tip_id].y < landmarks[pip_id].y

def improved_count_extended_fingers(hand_landmarks):
    landmarks = hand_landmarks.landmark
    fingers_extended = []
    
    wrist_x = landmarks[0].x
    
    # Improved thumb detection: check if thumb tip is far enough from the wrist horizontally
    # Adjust threshold as needed (e.g. 0.1)
    thumb_tip_x = landmarks[4].x
    if abs(thumb_tip_x - wrist_x) > 0.12:
        fingers_extended.append(1)
    else:
        fingers_extended.append(0)

    # Other fingers (index, middle, ring, pinky)
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    
    for tip, pip in zip(finger_tips, finger_pips):
        if landmarks[tip].y < landmarks[pip].y:
            fingers_extended.append(1)
        else:
            fingers_extended.append(0)

    return sum(fingers_extended), fingers_extended

# Initialize MediaPipe Hands module
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# Initialize webcam
camera = cv2.VideoCapture(0)

print("Finger Counter is running.")
print("Show different numbers of fingers to test (0 to 5).")
print("Press 'ESC' to quit.")

while True:
    success, frame = camera.read()
    if not success:
        print("Ignoring empty camera frame.")
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        
        count, pattern = improved_count_extended_fingers(hand_landmarks)
        
        cv2.putText(frame, f'Extended fingers: {count}', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
        cv2.putText(frame, f'Pattern: {pattern}', (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        print(f'Extended Fingers: {count}, Pattern: {pattern}')
    else:
        cv2.putText(frame, 'No hand detected', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3)
    
    cv2.imshow('Finger Counter', frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC key to exit
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
