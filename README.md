# gestOS — Real-Time Hand Gesture Control System

**gestOS** is a high-performance, low-latency Python application for controlling your operating system using real-time webcam hand gestures. Powered by **MediaPipe** vision tracking, **OpenCV**, and an adaptive **One Euro Filter**, gestOS turns hand movements into precise mouse cursors, clicks, drag-and-drop actions, scrolling, system volume adjustments, and media control.

---

## 🌟 Key Features

* **High-Speed Threaded Frame Pipeline**: Zero-copy, non-blocking camera capture loop utilizing Windows DirectShow (`CAP_DSHOW`) for smooth, real-time input up to 60+ FPS.
* **Jitter-Free Cursor Motion**: Adaptive **One Euro Filter** low-pass filtering dynamically eliminates hand tremors while maintaining immediate responsiveness during fast movements.
* **Temporal State Machine & Debouncing**: Robust gesture state engine with temporal confirmation and hysteresis to prevent accidental clicks or false triggers.
* **Full Mouse & OS Control**:
  * **Cursor Navigation**: Index tip mapping to screen space with configurable edge margins and deadzones.
  * **Left Click & Drag-and-Drop**: Pinch thumb and index finger to click or hold to drag.
  * **Right Click**: Quick thumb and middle finger pinch.
  * **Smooth Scroll**: Extend index and middle fingers together and move vertically.
  * **Continuous Volume Control**: Continuous pinch distance control with left hand via Pycaw (Windows), `pactl` (Linux), or `osascript` (macOS).
  * **Media Playback**: Hold open left palm to trigger Play/Pause key events.
* **Safety Emergency Stop**: Instant toggle (`ESC` key) to kill OS mouse/volume dispatching while keeping camera telemetry active.
* **Interactive Live Calibration**: On-the-fly step-by-step calibration ('c' key) to tune individual hand sizes and pinch distance thresholds.
* **Debug HUD & Performance Modes**: Real-time latency tracking (capture, detection, gesture engine, action execution times) and lightweight zero-HUD performance mode ('p' key).

---

## 🖐️ Gesture Control Reference

| Hand | Gesture | Visual Cue | Action Executed |
| :--- | :--- | :--- | :--- |
| **Right Hand** | Index Finger Movement | Pointer pointing at screen | **Cursor Movement** |
| **Right Hand** | Thumb + Index Pinch | Fingers touch together | **Left Click / Hold to Drag** |
| **Right Hand** | Thumb + Middle Pinch | Quick pinch touch | **Right Click** |
| **Right Hand** | Index + Middle Up | 2 fingers extended | **Vertical Scroll (Up/Down)** |
| **Left Hand** | Thumb + Index Distance | Variable finger gap | **Continuous System Volume** |
| **Left Hand** | Open Palm Hold | Flat open hand (~0.8s) | **Toggle Media Play / Pause** |

---

## ⌨️ Runtime Key Controls

While the gestOS preview window is active:

* <kbd>ESC</kbd> : **Emergency Stop Toggle** — Instantly enables or disables OS mouse & volume control.
* <kbd>d</kbd> : **Toggle Debug HUD** — Displays/hides real-time FPS, gesture state, and subsystem latency timers.
* <kbd>p</kbd> : **Toggle Performance Mode** — Switches off visual HUD rendering for maximum execution speed.
* <kbd>c</kbd> : **Interactive Calibration** — Advances to the next step of live pinch/volume threshold calibration.
* <kbd>q</kbd> : **Quit App** — Cleanly releases camera, MediaPipe tracker, and held mouse actions.

---

## 🛠️ Installation & Requirements

### System Requirements
* **Python**: 3.8 or higher
* **Webcam**: Standard USB or built-in webcam
* **OS**: Windows (Full Pycaw Audio Support), macOS, or Linux

### Dependencies
Dependencies are listed in [`requirements.txt`](file:///c:/Users/akshay%20r%20b/OneDrive/Documents/prjcts/gestOS/requirements.txt):
* `mediapipe` (0.10.21)
* `opencv-python` (4.11.0)
* `numpy` (1.26.4)
* `pyautogui` (>=0.9.54)
* `pycaw` (>=20240210 - Windows audio API)
* `comtypes` (>=1.4.1)

### Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/akshaybelagali06-cmyk/gestOS.git
   cd gestOS
   ```

2. **Set up a Virtual Environment**:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Requirements**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Usage

Run the main application entry point:

```bash
python main.py
```

### Configuration (`config.json`)
gestOS automatically creates and loads custom settings from `config.json` if present. You can customize:
* **Camera**: FPS, resolution, device index (`camera_index`), DirectShow toggle.
* **MediaPipe**: `min_detection_confidence`, `min_tracking_confidence`, `model_complexity`.
* **Cursor**: Edge margins (`margin_x`, `margin_y`), One Euro Filter parameters (`one_euro_min_cutoff`, `one_euro_beta`), deadzone radius.
* **Gestures**: Pinch threshold bounds, scroll sensitivity, click hold durations.
* **Volume**: Minimum and maximum distance bounds for volume mapping.

---

## 🧪 Testing

gestOS includes a test suite covering the gesture engine state machine, volume mapping, and cursor filters.

To run tests:

```bash
python -m unittest discover tests
```

---

## 📁 Repository Structure

```
gestOS/
├── main.py                    # Entry point & main execution loop
├── requirements.txt           # Python package dependencies
├── src/
│   ├── config.py              # Configuration dataclasses & JSON persistence
│   ├── camera.py              # Threaded low-latency webcam manager
│   ├── hand_tracker.py        # MediaPipe landmark detector & hand parser
│   ├── gesture_engine.py      # State machine gesture classifier & debouncer
│   ├── gesture_state.py       # Gesture types and state enums
│   ├── cursor_controller.py   # Screen space mapping & One Euro Filter
│   ├── mouse_controller.py    # PyAutoGUI mouse event handler
│   ├── volume_controller.py   # System audio controller (Pycaw/pactl/osascript)
│   ├── media_controller.py    # System media key dispatcher
│   ├── os_controller.py       # Unified OS action execution facade
│   ├── calibration.py         # Live interactive calibration routine
│   ├── performance.py         # Latency benchmarking & OpenCV HUD drawer
│   └── utils.py               # One Euro Filter & math utilities
└── tests/
    ├── test_cursor.py         # Cursor filter tests
    ├── test_gesture_engine.py # Gesture state machine tests
    └── test_volume.py         # Volume calculation tests
```

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
