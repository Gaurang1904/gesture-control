import cv2
import mediapipe as mp

print("OpenCV:", cv2.__version__)
print("MediaPipe:", mp.__version__)
print("Has tasks:", hasattr(mp, "tasks"))
print("Has solutions:", hasattr(mp, "solutions"))
print("Environment check complete")
