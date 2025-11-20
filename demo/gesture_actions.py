import cv2
import mediapipe as mp
import subprocess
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

def recognize_gesture(hand_landmarks):
    num_fingers, pattern = count_extended_fingers(hand_landmarks)

    if num_fingers == 0:
        return "FIST"
    elif num_fingers == 5:
        return "OPEN_PALM"
    elif num_fingers == 2 and pattern[1:3] == [1, 1]:
        return "PEACE_SIGN"
    elif num_fingers == 3 and pattern[1:4] == [1, 1, 1]:
        return "LETTER_W"
    elif num_fingers == 4:
        return "FOUR_FINGERS"
    else:
        return "UNKNOWN"

def launch_whatsapp():
    try:
        # Launch WhatsApp via Windows shell command using App User Model ID
        subprocess.Popen([
            'explorer.exe',
            'shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App'
        ])
        print("WhatsApp Desktop launched.")
    except Exception as e:
        print(f"Failed to launch WhatsApp Desktop: {e}")

def launch_application(gesture_name):
    try:
        if gesture_name == "LETTER_W":
            launch_whatsapp()
        elif gesture_name == "FOUR_FINGERS":
            print("Launching Calculator...")
            subprocess.Popen(['calc.exe'])
        elif gesture_name == "PEACE_SIGN":
            print("Launching Notepad...")
            subprocess.Popen(['notepad.exe'])
        else:
            print(f"No application mapped to gesture: {gesture_name}")
    except Exception as e:
        print(f"Failed to launch application: {e}")

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

camera = cv2.VideoCapture(0)

print("Gesture-based Application Launcher")
print("Show LETTER_W (3 middle fingers) to open WhatsApp Desktop")
print("Show FOUR_FINGERS to open Calculator")
print("Show PEACE_SIGN (2 fingers) to open Notepad")
print("Press ESC to quit")

last_gesture = None
cooldown_time = 2.0  # seconds
last_action_time = 0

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

        gesture = recognize_gesture(hand)
        cv2.putText(frame, f"Gesture: {gesture}", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 2)

        if gesture != last_gesture and (current_time - last_action_time) > cooldown_time:
            launch_application(gesture)
            last_gesture = gesture
            last_action_time = current_time

    else:
        cv2.putText(frame, "No hand detected", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 2)
        last_gesture = None

    cv2.imshow("Gesture Application Launcher", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        print("ESC pressed. Exiting...")
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
