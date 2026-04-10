# Gesture Control

Gesture Control is a real-time two-hand laptop control system built with Python, MediaPipe, OpenCV, and PyAutoGUI. It uses webcam-based hand tracking to drive cursor movement and common desktop interactions without touching the mouse.

## Features

- Real-time cursor control with the right hand
- Left-hand gestures for click, double click, drag, and scroll
- Floating preview window for live feedback
- Smoothed tracking and gesture-state handling for stable interaction

## Project Structure

- `gesture_control.py` - application entry point
- `config.py` - project constants and thresholds
- `tracking.py` - hand tracking, smoothing, mapping, and geometry helpers
- `gestures.py` - command-hand gesture recognition and action state
- `actions.py` - system mouse control wrapper
- `ui.py` - floating preview window and overlay UI
- `environment_check.py` - local environment verification

## Setup

```powershell
python -m pip install -r requirements.txt
```

Download the MediaPipe hand landmarker model and save it as:

`models/hand_landmarker.task`

Official model page:
https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker

## Run

```powershell
python gesture_control.py
```

## Controls

- Right hand: cursor movement
- Left thumb + index pinch: click
- Left thumb + middle pinch: double click
- Left thumb + index hold: drag
- Left index + middle up, ring + pinky down: scroll
- `q`: quit

## Status

This project is currently an MVP focused on touchless desktop interaction. Next improvements include safety gestures, configurable profiles, and additional system actions such as media and volume control.
