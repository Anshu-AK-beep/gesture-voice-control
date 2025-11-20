import cv2
import mediapipe as mp
import pyautogui
import time
import math

def is_finger_extended(landmarks, tip_id, pip_id):
    return landmarks[tip_id].y < landmarks[pip_id].y

def count_extended_fingers(hand_landmarks):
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

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

camera = cv2.VideoCapture(0)

print("Mouse Control")
print("Show OPEN_PALM (5 fingers) to move mouse")
print("Make FIST (0 fingers) to click")
print("Press ESC to quit")

pyautogui.FAILSAFE = True

last_click_time = 0
click_cooldown = 0.5  # seconds between clicks to prevent rapid firing

while True:
    ret, frame = camera.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    current_time = time.time()

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        mp_drawing.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

        num_fingers, _ = count_extended_fingers(hand)

        if num_fingers == 5:
            index_tip = hand.landmark[8]
            screen_width, screen_height = pyautogui.size()
            x = int(index_tip.x * screen_width)
            y = int(index_tip.y * screen_height)
            pyautogui.moveTo(x, y, duration=0.05)
            cv2.putText(frame, "MOUSE CONTROL ON", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2)
            cv2.putText(frame, f"Pos: ({x}, {y})", (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        elif num_fingers == 0:
            if current_time - last_click_time > click_cooldown:
                pyautogui.click()
                last_click_time = current_time
            cv2.putText(frame, "CLICK!", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3)
        else:
            cv2.putText(frame, "Show all 5 fingers to move mouse", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
    else:
        cv2.putText(frame, "No hand detected", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)

    # Always show the video frame
    cv2.imshow("Mouse Control", frame)

    # Handle ESC key properly without blocking
    if cv2.waitKey(1) & 0xFF == 27:
        print("ESC pressed. Exiting...")
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
