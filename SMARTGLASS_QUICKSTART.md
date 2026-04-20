# Smart Glass Robot Control - Quick Start Guide

## Overview

The smart glass integration allows you to control your robot using hand gestures detected by a camera. This works in two modes:
1. **Local Camera Mode** - For testing with a webcam
2. **Smart Glass Mode** - Using Bluetooth-connected smart glass (future enhancement)

## Gesture Controls

| Gesture | Description | Robot Action |
|---------|-------------|--------------|
| Open Palm (5 fingers) | All fingers extended | **STOP** - Robot stops all movement |
| Closed Fist | All fingers closed | **MOVE FORWARD** - Robot walks forward |
| Point Left | Index finger pointing left | **TURN LEFT** - Robot turns left |
| Point Right | Index finger pointing right | **TURN RIGHT** - Robot turns right |
| Peace Sign | Index + middle fingers up | **WAVE** - Robot waves (stops motion) |

## Installation

Make sure you have the required dependencies:

```bash
pip install opencv-python mediapipe numpy
```

Optional (for Bluetooth mode):
```bash
pip install pybluez
```

## Usage

### Option 1: Simple Demo (No Hardware)

Test gesture recognition without robot hardware:

```bash
cd "c:\Users\HP\.vscode\Smart glass py\smart-humanoid-robot"
python scripts\demo_gesture_control.py
```

This will:
- Open your webcam
- Show detected gestures in real-time
- Display which robot commands would be executed
- No actual robot movement (safe for testing)

### Option 2: Full Integration (With Simulated Robot)

Run the full system with simulated motor driver:

```bash
cd "c:\Users\HP\.vscode\Smart glass py\smart-humanoid-robot"
python src\main_smartglass_control.py
```

This will:
- Open your webcam
- Detect gestures
- Print motor commands to console (simulated)
- Show AR overlay with robot status

### Option 3: Real Hardware Control

To use with actual robot hardware, modify `src\main_smartglass_control.py`:

```python
# Replace this:
motor_driver = create_simulated_motor_driver()

# With your actual hardware setup:
from robot.hardware.motor_driver import MotorDriver
motor_driver = MotorDriver(motor_pins=your_pin_config)
```

## Configuration

Edit `src\robot\config.py` to customize:

```python
self.smartglass_config = {
    "camera": {
        "device_id": 0,  # Change if using external webcam
        "width": 640,
        "height": 480
    },
    "gesture_recognition": {
        "sensitivity": 0.7,  # 0.0-1.0 (higher = more strict)
        "cooldown": 0.5      # Seconds between gestures
    },
    "robot_control": {
        "default_speed": 0.5,  # 0.0-1.0 robot speed
        "enable_display": True  # Show video window
    }
}
```

## Troubleshooting

**Camera not opening:**
- Check `device_id` in config (try 0, 1, or 2)
- Ensure no other app is using the camera
- Run: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"`

**Gestures not detected:**
- Ensure good lighting
- Keep hand centered in frame
- Adjust `sensitivity` in config (lower = easier detection)
- Hand should be 30-50cm from camera

**Import errors:**
- Install dependencies: `pip install opencv-python mediapipe numpy`
- Run from project root directory

## File Structure

```
src/
├── main_smartglass_control.py      # Main integration script
└── robot/
    ├── config.py                    # Configuration (updated)
    ├── controllers/
    │   └── motion_controller.py     # Motion control (updated)
    └── smartglass/
        ├── gesture_recognizer.py    # Gesture detection
        ├── display_manager.py       # AR overlay
        ├── smartglass_controller.py # Bluetooth communication
        └── smartglass_robot_bridge.py  # NEW: Integration bridge

scripts/
└── demo_gesture_control.py          # Simple demo script
```

## Next Steps

1. **Test Basic Gesture Recognition**: Run `demo_gesture_control.py` first
2. **Test Full Integration**: Run `main_smartglass_control.py` in simulation mode
3. **Connect Hardware**: Integrate with your actual motor driver
4. **Add More Gestures**: Extend `gesture_recognizer.py` with custom gestures
5. **Bluetooth Mode**: Configure smart glass Bluetooth for wireless control
