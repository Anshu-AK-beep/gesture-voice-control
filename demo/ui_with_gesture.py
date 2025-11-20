import tkinter as tk
from PIL import Image, ImageTk
import cv2
import mediapipe as mp
import pyautogui
import subprocess
import time
import math

class GestureControlApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)

        # OpenCV capture
        self.cap = cv2.VideoCapture(0)

        # MediaPipe hands setup
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

        # Tkinter UI elements
        self.video_label = tk.Label(window)
        self.video_label.pack()

        self.status_label = tk.Label(window, text="Initializing...", font=("Arial", 14))
        self.status_label.pack()

        # Gesture control state
        self.alpha = 0.2
        self.smoothed_x = None
        self.smoothed_y = None
        self.mouse_control_active = False
        self.scroll_active = False
        self.last_scroll_pos = None
        self.last_pinch_distance = None
        self.last_click_time = 0
        self.click_cooldown = 0.5
        self.last_action_time = 0
        self.app_cooldown = 2.0
        self.PINCH_THRESHOLD = 0.04

        # Start the frame update loop
        self.update_frame()

        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def distance_between_points(self, lm1, lm2):
        return math.sqrt((lm1.x - lm2.x) ** 2 + (lm1.y - lm2.y) ** 2)

    def count_extended_fingers(self, hand_landmarks):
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

    def is_exit_gesture(self, fingers):
        return fingers[0] == 1 and fingers[4] == 1 and sum(fingers[1:4]) == 0

    def is_rock_sign(self, fingers):
        # thumb (0), index (1), pinky (4) extended; middle (2), ring (3) folded
        return fingers[0] == 1 and fingers[1] == 1 and fingers[4] == 1 and fingers[2] == 0 and fingers[3] == 0

    def recognize_gesture(self, fingers):
        num_fingers = sum(fingers)
        if num_fingers == 3 and fingers[1:4] == [1, 1, 1]:
            return "LETTER_W"
        elif num_fingers == 4 and fingers[0] == 0:
            return "FOUR_FINGERS"
        elif self.is_rock_sign(fingers):
            return "ROCK_SIGN"
        elif num_fingers == 5:
            return "OPEN_PALM"
        elif num_fingers == 0:
            return "FIST"
        elif self.is_exit_gesture(fingers):
            return "EXIT"
        else:
            return "UNKNOWN"

    def launch_whatsapp(self):
        try:
            subprocess.Popen([
                'explorer.exe',
                'shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App'
            ])
            print("WhatsApp Desktop launched.")
        except Exception as e:
            print(f"Failed to launch WhatsApp Desktop: {e}")

    def launch_application(self, gesture_name):
        try:
            if gesture_name == "LETTER_W":
                self.launch_whatsapp()
            elif gesture_name == "FOUR_FINGERS":
                subprocess.Popen(['calc.exe'])
            elif gesture_name == "ROCK_SIGN":
                subprocess.Popen(['notepad.exe'])
            else:
                print(f"No application mapped to gesture: {gesture_name}")
        except Exception as e:
            print(f"Failed to launch application: {e}")

    def update_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            self.window.after(10, self.update_frame)
            return

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        current_time = time.time()
        gesture_text = "No hand detected"

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]

            # Draw landmarks and connections on the frame
            self.mp_drawing.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            fingers = self.count_extended_fingers(hand_landmarks)
            gesture = self.recognize_gesture(fingers)

            if gesture == "EXIT":
                self.status_label.config(text="Exit gesture detected! Exiting...")
                self.on_closing()
                return

            if gesture == "OPEN_PALM":
                self.mouse_control_active = True
                self.scroll_active = False
                gesture_text = "Mouse control mode ON"

            elif gesture == "FIST":
                self.mouse_control_active = False
                self.scroll_active = False
                gesture_text = "Mouse control mode OFF"

            elif sum(fingers) == 2 and fingers[1] == 1 and fingers[2] == 1:
                self.mouse_control_active = False
                self.scroll_active = True
                gesture_text = "Scrolling mode ON"

            if self.mouse_control_active:
                index_tip = hand_landmarks.landmark[8]
                thumb_tip = hand_landmarks.landmark[4]
                screen_w, screen_h = pyautogui.size()
                x = int(index_tip.x * screen_w)
                y = int(index_tip.y * screen_h)

                if self.smoothed_x is None or self.smoothed_y is None:
                    self.smoothed_x, self.smoothed_y = x, y
                else:
                    self.smoothed_x = int(self.alpha * x + (1 - self.alpha) * self.smoothed_x)
                    self.smoothed_y = int(self.alpha * y + (1 - self.alpha) * self.smoothed_y)

                pyautogui.moveTo(self.smoothed_x, self.smoothed_y, duration=0.01)

                pinch_distance = self.distance_between_points(index_tip, thumb_tip)
                try:
                    if pinch_distance < self.PINCH_THRESHOLD:
                        if current_time - self.last_click_time > self.click_cooldown:
                            pyautogui.click()
                            self.last_click_time = current_time
                        gesture_text = "Pinch detected - Click!"
                    else:
                        gesture_text = f"Mouse moving: ({self.smoothed_x}, {self.smoothed_y})"
                except Exception as e:
                    print(f"Click error: {e}")

                self.last_scroll_pos = None
                self.last_pinch_distance = None

            elif self.scroll_active:
                index_tip = hand_landmarks.landmark[8]
                screen_h = pyautogui.size()[1]
                y_pos = int(index_tip.y * screen_h)

                if self.last_scroll_pos is not None:
                    delta = self.last_scroll_pos - y_pos
                    scroll_amount = int(delta * 10)
                    if abs(scroll_amount) > 1:
                        pyautogui.scroll(scroll_amount)
                        gesture_text = f"Scrolling: {scroll_amount}"
                else:
                    gesture_text = "Scrolling mode - move index finger up/down"

                self.last_scroll_pos = y_pos

                self.smoothed_x, self.smoothed_y = None, None
                self.last_pinch_distance = None

            else:
                index_tip = hand_landmarks.landmark[8]
                thumb_tip = hand_landmarks.landmark[4]
                pinch_distance = self.distance_between_points(index_tip, thumb_tip)

                if self.last_pinch_distance is not None:
                    diff = pinch_distance - self.last_pinch_distance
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

                self.last_pinch_distance = pinch_distance

                self.smoothed_x, self.smoothed_y = None, None
                self.last_scroll_pos = None

            if gesture in ["LETTER_W", "FOUR_FINGERS", "ROCK_SIGN"]:
                if current_time - self.last_action_time > self.app_cooldown:
                    self.launch_application(gesture)
                    self.last_action_time = current_time
                    gesture_text = f"App: {gesture} launched"

        else:
            self.mouse_control_active = False
            self.scroll_active = False
            self.smoothed_x, self.smoothed_y = None, None
            self.last_scroll_pos = None
            self.last_pinch_distance = None
            gesture_text = "No hand detected"

        # Convert frame to ImageTk for Tkinter display
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.configure(image=imgtk)

        self.status_label.config(text=f"{gesture_text}")

        # Schedule next frame update
        self.window.after(10, self.update_frame)

    def on_closing(self):
        self.cap.release()
        self.hands.close()
        self.window.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = GestureControlApp(root, "Gesture Control with Tkinter")
    root.mainloop()
