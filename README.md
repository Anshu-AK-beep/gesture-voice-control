Gesture & Voice Controlled Mouse and Application Launcher

Project Overview

This project is a real-time hand gesture and voice-controlled human-computer interaction system. It uses a webcam, MediaPipe, and OpenCV to detect hand landmarks and recognize gestures to control the mouse, perform scrolling and zooming, and launch applications such as WhatsApp, Notepad, and Calculator. Voice commands supplement gestures, allowing multimodal control for an intuitive and efficient user experience. The whole system is embedded in a desktop Tkinter GUI.

Features
Hand Gesture Controls:

Open palm to activate/deactivate mouse control.

Move index finger to control the mouse cursor.

Pinch gesture (thumb + index finger tips) to generate mouse click.

Two fingers (index + middle) extended and vertical movement for scrolling.

Pinch distance changes to zoom in/out.

Thumb only extended to launch Notepad.

Voice Commands:

Activate/deactivate mouse control.

Perform click.

Launch WhatsApp, Calculator, Notepad.

Exit the application.

UI:

Live webcam feed with real-time hand landmark overlay.

Status updates displaying current mode, gestures detected, and voice commands received.

System Requirements
Python 3.x

Webcam or compatible camera

Installation
Install required Python libraries:

bash
pip install mediapipe opencv-python pillow pyautogui SpeechRecognition pyaudio
Note: For issues installing pyaudio especially on Windows, please refer to PyAudio unofficial binaries.

Usage
Run the main script:

bash
python gesture_voice_control.py
Use hand gestures in front of the webcam to control the cursor, click, scroll, zoom, and launch applications.

Issue simple voice commands like "start mouse", "click", "open WhatsApp", "exit" for additional control.

Exit by showing the exit gesture (thumb and pinky extended) or pressing ESC.

Architecture & Implementation
Hand landmarks detection via MediaPipe.

Gesture recognition implemented through finger state analysis.

Mouse and scroll control through PyAutoGUI.

Voice commands processed asynchronously in a background thread to ensure smooth UI responsiveness.

Embedded in a Tkinter GUI displaying live video feed and status.

Future Work
Gesture calibration and sensitivity adjustment settings.

Expanding gesture vocabulary.

Integration with additional applications and commands.

Adding user profiles and customization.

Contact & Credits
Developed by Anshu.
Uses open source libraries: MediaPipe, OpenCV, PyAutoGUI, SpeechRecognition, Tkinter.