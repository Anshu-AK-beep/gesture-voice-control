import cv2
import mediapipe as mp
import pyautogui
import subprocess
import time
import math

alpha = 0.2
smoothed_x, smoothed_y = None, None

def distance_between_points(lm1, lm2):
    return math.sqrt((lm1.x - lm2.x) ** 2 + (lm1.y - lm2.y) ** 2)

def count_extended_fingers(hand_landmarks):
    landmarks = hand_landmarks.landmark
    fingers_extended = []

    wrist_x = landmarks[0].x
    thumb_tip_x = landmarks[4].x
    fingers_extended.append(1 if abs(thumb_tip_x - wrist_x) > 0.12 else 0)

    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]

    for tip, pip in zip(finger_tips, finger_pips):
        fingers_extended.append(1 if landmarks[tip].y < landmarks[pip].y else 0)

    return fingers_extended

def is_exit_gesture(fingers):
    return fingers[0] == 1 and fingers[4] == 1 and sum(fingers[1:4]) == 0

def is_rock_sign(fingers):
    # thumb (0), index (1), pinky (4) extended; middle (2), ring (3) folded
    return fingers[0] == 1 and fingers[1] == 1 and fingers[4] == 1 and fingers[2] == 0 and fingers[3] == 0

def recognize_gesture(fingers):
    num_fingers = sum(fingers)
    if num_fingers == 3 and fingers[1:4] == [1, 1, 1]:
        return "LETTER_W"
    elif num_fingers == 4 and fingers[0] == 0:
        return "FOUR_FINGERS"
    elif is_rock_sign(fingers):
        return "ROCK_SIGN"
    elif num_fingers == 5:
        return "OPEN_PALM"
    elif num_fingers == 0:
        return "FIST"
    elif is_exit_gesture(fingers):
        return "EXIT"
    else:
        return "UNKNOWN"

def launch_whatsapp():
    try:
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
            subprocess.Popen(['calc.exe'])
        elif gesture_name == "ROCK_SIGN":
            subprocess.Popen(['notepad.exe'])
        else:
            print(f"No application mapped to gesture: {gesture_name}")
    except Exception as e:
        print(f"Failed to launch application: {e}")

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

camera = cv2.VideoCapture(0)

print("Gesture Control System with Scrolling and Zoom")
print("Mouse: Show OPEN_PALM to activate, move INDEX FINGER to move cursor")
print("Click: Pinch (thumb + index fingertip) to click")
print("Scroll: Two fingers extended (index + middle) + move hand vertically")
print("Zoom: Pinch distance change (increase/decrease)")
print("FIST to deactivate mouse")
print("LETTER_W to open WhatsApp")
print("FOUR_FINGERS to open Calculator")
print("ROCK_SIGN (thumb+index+pinky) to open Notepad")
print("EXIT gesture (thumb+pinky) to exit")
print("Press ESC to quit anytime")

pyautogui.FAILSAFE = True

last_click_time = 0
click_cooldown = 0.5

last_action_time = 0
app_cooldown = 2.0

smoothed_x, smoothed_y = None, None
mouse_control_active = False
scroll_active = False
last_scroll_pos = None
last_pinch_distance = None
PINCH_THRESHOLD = 0.04
alpha = 0.2  # smoothing factor

while True:
    ret, frame = camera.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    current_time = time.time()
    gesture_text = "No hand detected"

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]

        mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        fingers = count_extended_fingers(hand_landmarks)
        gesture = recognize_gesture(fingers)

        if gesture == "EXIT":
            print("Exit gesture detected! Exiting program...")
            break

        if gesture == "OPEN_PALM":
            mouse_control_active = True
            scroll_active = False
            gesture_text = "Mouse control mode ON"

        elif gesture == "FIST":
            mouse_control_active = False
            scroll_active = False
            gesture_text = "Mouse control mode OFF"

        elif sum(fingers) == 2 and fingers[1] == 1 and fingers[2] == 1:
            mouse_control_active = False
            scroll_active = True
            gesture_text = "Scrolling mode ON"

        if mouse_control_active:
            index_tip = hand_landmarks.landmark[8]
            thumb_tip = hand_landmarks.landmark[4]
            screen_w, screen_h = pyautogui.size()
            x = int(index_tip.x * screen_w)
            y = int(index_tip.y * screen_h)

            if smoothed_x is None or smoothed_y is None:
                smoothed_x, smoothed_y = x, y
            else:
                smoothed_x = int(alpha * x + (1 - alpha) * smoothed_x)
                smoothed_y = int(alpha * y + (1 - alpha) * smoothed_y)

            pyautogui.moveTo(smoothed_x, smoothed_y, duration=0.01)

            pinch_distance = distance_between_points(index_tip, thumb_tip)
            try:
                if pinch_distance < PINCH_THRESHOLD:
                    if current_time - last_click_time > click_cooldown:
                        pyautogui.click()
                        last_click_time = current_time
                    gesture_text = "Pinch detected - Click!"
                else:
                    gesture_text = f"Mouse moving: ({smoothed_x}, {smoothed_y})"
            except Exception as e:
                print(f"Click error: {e}")

            last_scroll_pos = None
            last_pinch_distance = None

        elif scroll_active:
            index_tip = hand_landmarks.landmark[8]
            screen_h = pyautogui.size()[1]
            y_pos = int(index_tip.y * screen_h)

            if last_scroll_pos is not None:
                delta = last_scroll_pos - y_pos
                scroll_amount = int(delta * 10)
                if abs(scroll_amount) > 1:
                    pyautogui.scroll(scroll_amount)
                    gesture_text = f"Scrolling: {scroll_amount}"
            else:
                gesture_text = "Scrolling mode - move index finger up/down"

            last_scroll_pos = y_pos

            smoothed_x, smoothed_y = None, None
            last_pinch_distance = None

        else:
            index_tip = hand_landmarks.landmark[8]
            thumb_tip = hand_landmarks.landmark[4]
            pinch_distance = distance_between_points(index_tip, thumb_tip)

            if last_pinch_distance is not None:
                diff = pinch_distance - last_pinch_distance
                zoom_threshold = 0.008

                if abs(diff) > zoom_threshold:
                    amount = int(diff * 1000)
                    if amount > 0:
                        pyautogui.keyDown('ctrl')
                        pyautogui.scroll(amount)
                        pyautogui.keyUp('ctrl')
                        gesture_text = f"Zooming in: {amount}"
                    else:
                        pyautogui.keyDown('ctrl')
                        pyautogui.scroll(amount)
                        pyautogui.keyUp('ctrl')
                        gesture_text = f"Zooming out: {amount}"
            else:
                gesture_text = "Pinch to zoom detected"

            last_pinch_distance = pinch_distance

            smoothed_x, smoothed_y = None, None
            last_scroll_pos = None

        if gesture in ["LETTER_W", "FOUR_FINGERS", "ROCK_SIGN"]:
            if current_time - last_action_time > app_cooldown:
                launch_application(gesture)
                last_action_time = current_time
                gesture_text = f"App: {gesture} launched"

    else:
        mouse_control_active = False
        scroll_active = False
        smoothed_x, smoothed_y = None, None
        last_scroll_pos = None
        last_pinch_distance = None
        gesture_text = "No hand detected"

    cv2.putText(frame, gesture_text, (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Gesture Control System", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        print("ESC pressed. Exiting...")
        break

camera.release()
cv2.destroyAllWindows()
hands.close()
