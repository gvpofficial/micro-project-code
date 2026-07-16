# 🎮 Virtual Steering Wheel — MediaPipe + Python

Control any car game using your hands as a steering wheel — no hardware needed. Just your webcam.

---

## 🚀 How It Works

Hold both hands toward the camera like you are gripping a steering wheel. 
- **Steer**: Tilt your hands left or right.
- **Sensitivity Slider**: Use the slider at the top of the window to adjust sensitivity on the fly (from `0.1x` to `3.0x`, default `1.0x`). Your current sensitivity is displayed on the HUD.
- **Accelerate / Gas**: Keep your hands open.
- **Brake / Reverse**: Clench either hand (or both) into a fist.

```text
Both hands level       →  Straight
Tilt LEFT              →  ← LEFT arrow key
Tilt RIGHT             →  → RIGHT arrow key
Open hands (default)   →  ↑ UP arrow key (Gas / Accelerate)
Clench fist (either)   →  ↓ DOWN arrow key (Brake / Reverse)
Remove hands           →  All keys released instantly
```

---

## 📋 Requirements & Dependencies

The project requires Python 3.9+ and a webcam.

The contents of [requirements.txt](file:///D:/gvp%20codes/micro-project-code-repository/virtual-steering-wheel-master/requirements.txt) are:
```text
mediapipe==0.10.14
opencv-python>=4.8.0
pynput>=1.7.6
numpy>=1.24.0
```

### Installation

To install all dependencies, run:
```bash
pip install -r requirements.txt
```

---

## 🏃‍♂️ How to Run

Execute the main script:
```bash
python steering_wheel.py
```
Press **Q** or **ESC** in the camera window to quit.

---

## 💻 OS Setup

### Windows Setup
The script is fully compatible with Windows and requires no manual changes.
1. Install Python from [python.org](https://python.org).
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the script:
   ```bash
   python steering_wheel.py
   ```
4. If prompted, click **Allow** to give Python access to your camera.

### macOS Setup ⚠️
On macOS, you must grant camera permissions to your Terminal before running:
1. Go to **System Settings → Privacy & Security → Camera**.
2. Enable access for **Terminal** (or your IDE/Python launcher).
3. Run the script.

---

## ⚙️ Config Options (top of `steering_wheel.py`)

You can customize the control settings at the top of [steering_wheel.py](file:///D:/gvp%20codes/micro-project-code-repository/virtual-steering-wheel-master/steering_wheel.py):

| Setting | Default | Description |
|:---|:---|:---|
| `CAMERA_INDEX` | `1` | Configured camera index (the script automatically falls back to `0` and others if this fails) |
| `DEAD_ZONE_DEG` | `12` | Angle of tilt to ignore at the center (prevents jitter) |
| `FLIP_CAMERA` | `True` | Mirrors the feed (selfie view). Set to `False` for some external cameras |
| `GRACE_FRAMES` | `8` | Number of frames to wait before releasing keys when hands disappear |

---

## 🛠️ Troubleshooting

| Problem | Fix |
|:---|:---|
| `[ERROR] Cannot open camera` | Ensure your camera is connected and not in use by other apps. Check Windows/macOS privacy settings to make sure camera access is allowed for Python/Terminal. |
| Steering is reversed | Change `FLIP_CAMERA` to `False` in [steering_wheel.py](file:///D:/gvp%20codes/micro-project-code-repository/virtual-steering-wheel-master/steering_wheel.py). |
| Keys stuck after removing hands | Hands must be fully out of the camera frame for 8 consecutive frames. |
| Low FPS / laggy feedback | Close resource-heavy apps. Lower the camera resolution in [steering_wheel.py](file:///D:/gvp%20codes/micro-project-code-repository/virtual-steering-wheel-master/steering_wheel.py). |

---

## 🏎️ Works With Any Game That Uses Arrow Keys
- Trackmania
- Google Chrome Dinosaur game
- Hill Climb Racing
- GTA / NFS / browser-based arcade racers
