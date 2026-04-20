CHR# Hardware Setup Guide - Smart Glass Robot

This guide covers the physical hardware setup for both the robot and smart glass components.

---

## Table of Contents
1. [Robot Hardware](#robot-hardware)
2. [Smart Glass Hardware](#smart-glass-hardware)
3. [Wiring Diagrams](#wiring-diagrams)
4. [Code Integration](#code-integration)

---

## Robot Hardware

### Option 1: Raspberry Pi Based Robot (Recommended for Beginners)

#### Components Needed

**Main Controller:**
- Raspberry Pi 4 (4GB RAM recommended) - $55
- MicroSD card (32GB minimum) - $10
- Power bank or battery pack (5V 3A) - $20

**Motors & Movement:**
- 4x DC geared motors (6V, 200 RPM) - $30
- L298N Motor Driver Module (dual H-bridge) - $8
- 4x Robot wheels (suitable for your motors) - $15
- Robot chassis kit - $25

**Sensors:**
- MPU6050 IMU sensor (optional, for balance) - $5
- HC-SR04 Ultrasonic sensors (2x, for obstacle avoidance) - $6

**Power:**
- 7.4V LiPo battery (2S, 2200mAh) for motors - $25
- DC-DC buck converter (7.4V to 5V, 3A) - $6

**Miscellaneous:**
- Jumper wires (male-to-female, male-to-male) - $5
- Breadboard or prototyping board - $5
- Zip ties, screws, mounting hardware - $10

**Total Cost: ~$220-250**

---

### Wiring Diagram - Raspberry Pi Robot

```
Raspberry Pi GPIO Connections:
├── Motor Driver (L298N)
│   ├── ENA (Enable A) → GPIO 17 (PWM)
│   ├── IN1 (Input 1) → GPIO 22
│   ├── IN2 (Input 2) → GPIO 23
│   ├── ENB (Enable B) → GPIO 18 (PWM)
│   ├── IN3 (Input 3) → GPIO 24
│   └── IN4 (Input 4) → GPIO 25
│
├── Power
│   ├── 5V from Buck Converter → Pi 5V pin
│   ├── GND → Pi GND pin
│   └── Motor power: 7.4V LiPo → L298N +12V input
│
└── IMU (MPU6050) - Optional
    ├── VCC → 3.3V
    ├── GND → GND
    ├── SCL → GPIO 3 (I2C Clock)
    └── SDA → GPIO 2 (I2C Data)
```

---

### Motor Driver Code Integration

Update `src/robot/hardware/motor_driver.py`:

```python
import RPi.GPIO as GPIO
import time

class MotorDriver:
    def __init__(self, motor_pins=None):
        """
        Initialize motor driver for Raspberry Pi.
        
        Args:
            motor_pins: Dictionary with pin assignments
        """
        # Default pin configuration
        if motor_pins is None:
            motor_pins = {
                'LEFT_ENABLE': 17,   # Left motor enable (PWM)
                'LEFT_IN1': 22,      # Left motor direction 1
                'LEFT_IN2': 23,      # Left motor direction 2
                'RIGHT_ENABLE': 18,  # Right motor enable (PWM)
                'RIGHT_IN3': 24,     # Right motor direction 1
                'RIGHT_IN4': 25      # Right motor direction 2
            }
        
        self.pins = motor_pins
        self.current_speed = 0
        
        # Setup GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        # Setup pins
        for pin in self.pins.values():
            GPIO.setup(pin, GPIO.OUT)
        
        # Setup PWM for speed control (1000 Hz)
        self.left_pwm = GPIO.PWM(self.pins['LEFT_ENABLE'], 1000)
        self.right_pwm = GPIO.PWM(self.pins['RIGHT_ENABLE'], 1000)
        
        self.left_pwm.start(0)
        self.right_pwm.start(0)
        
        print("[MOTOR] Hardware motor driver initialized")
    
    def set_speed(self, speed):
        """Set motor speed (0.0 to 1.0)"""
        self.current_speed = max(0.0, min(1.0, speed))  # Clamp to 0-1
        duty_cycle = self.current_speed * 100
        
        self.left_pwm.ChangeDutyCycle(duty_cycle)
        self.right_pwm.ChangeDutyCycle(duty_cycle)
    
    def move(self, direction):
        """Move in specified direction"""
        if direction == "forward":
            self.move_forward(self.current_speed)
        elif direction == "backward":
            self.move_backward(self.current_speed)
    
    def turn(self, direction):
        """Turn in specified direction"""
        if direction == "left":
            self.turn_left(self.current_speed)
        elif direction == "right":
            self.turn_right(self.current_speed)
    
    def move_forward(self, speed):
        """Move forward"""
        self.set_speed(speed)
        # Left motor forward
        GPIO.output(self.pins['LEFT_IN1'], GPIO.HIGH)
        GPIO.output(self.pins['LEFT_IN2'], GPIO.LOW)
        # Right motor forward
        GPIO.output(self.pins['RIGHT_IN3'], GPIO.HIGH)
        GPIO.output(self.pins['RIGHT_IN4'], GPIO.LOW)
    
    def move_backward(self, speed):
        """Move backward"""
        self.set_speed(speed)
        # Left motor backward
        GPIO.output(self.pins['LEFT_IN1'], GPIO.LOW)
        GPIO.output(self.pins['LEFT_IN2'], GPIO.HIGH)
        # Right motor backward
        GPIO.output(self.pins['RIGHT_IN3'], GPIO.LOW)
        GPIO.output(self.pins['RIGHT_IN4'], GPIO.HIGH)
    
    def turn_left(self, speed):
        """Turn left (left motor backward, right motor forward)"""
        self.set_speed(speed)
        GPIO.output(self.pins['LEFT_IN1'], GPIO.LOW)
        GPIO.output(self.pins['LEFT_IN2'], GPIO.HIGH)
        GPIO.output(self.pins['RIGHT_IN3'], GPIO.HIGH)
        GPIO.output(self.pins['RIGHT_IN4'], GPIO.LOW)
    
    def turn_right(self, speed):
        """Turn right (left motor forward, right motor backward)"""
        self.set_speed(speed)
        GPIO.output(self.pins['LEFT_IN1'], GPIO.HIGH)
        GPIO.output(self.pins['LEFT_IN2'], GPIO.LOW)
        GPIO.output(self.pins['RIGHT_IN3'], GPIO.LOW)
        GPIO.output(self.pins['RIGHT_IN4'], GPIO.HIGH)
    
    def stop(self):
        """Stop all motors"""
        GPIO.output(self.pins['LEFT_IN1'], GPIO.LOW)
        GPIO.output(self.pins['LEFT_IN2'], GPIO.LOW)
        GPIO.output(self.pins['RIGHT_IN3'], GPIO.LOW)
        GPIO.output(self.pins['RIGHT_IN4'], GPIO.LOW)
        self.current_speed = 0
    
    def stop_all(self):
        """Alias for stop()"""
        self.stop()
    
    def cleanup(self):
        """Cleanup GPIO resources"""
        self.stop()
        self.left_pwm.stop()
        self.right_pwm.stop()
        GPIO.cleanup()
```

---

## Smart Glass Hardware

### Option 1: Budget DIY Smart Glass (~$100-150)

**Components:**
- Raspberry Pi Zero 2 W - $15
- Pi Camera Module v2 or v3 - $25
- Small OLED/LCD display (1.3" or 0.96" OLED) - $15
- 3D printed or cardboard frame - $5-20
- Small USB power bank (5000mAh) - $15
- Elastic head strap - $5
- Optional: Bluetooth module (if not using WiFi) - $10

**How It Works:**
1. Pi Zero captures video from camera
2. Runs gesture recognition locally or sends to main robot via WiFi
3. Displays AR overlay on small screen
4. Mounts on eyeglasses frame or head strap

---

### Option 2: Android Phone as Smart Glass (Easiest, $0 if you have old phone)

**Setup:**
- Use old Android phone
- Install IP Webcam or DroidCam app
- Mount phone on head strap or VR headset frame
- Stream camera to main computer/robot via WiFi
- Display AR overlay on phone screen

**Advantages:**
- No hardware construction needed
- Built-in camera, display, battery
- Can use phone for Bluetooth communication
- Easy to test and prototype

---

### Option 3: Commercial Smart Glasses (~$300-500)

**Options:**
- Vuzix Blade (AR capable, has camera)
- Moverio BT-300 (has display and camera)
- North Focals (display only)

These have built-in displays and cameras, but need custom app development.

---

## Smart Glass Software Setup

### Raspberry Pi Zero Smart Glass

#### 1. Install Dependencies on Pi Zero

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3-pip python3-opencv -y
pip3 install mediapipe opencv-python numpy

# Enable camera
sudo raspi-config
# Interface Options -> Camera -> Enable
```

#### 2. Create Smart Glass Client Script

Save as `smartglass_client.py` on Pi Zero:

```python
"""Smart glass client - runs on Pi Zero with camera"""

import cv2
import socket
import pickle
import struct
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from robot.smartglass import GestureRecognizer

def main():
    # Configuration
    ROBOT_IP = "192.168.1.100"  # Change to your robot's IP
    ROBOT_PORT = 8089
    
    # Initialize gesture recognizer
    recognizer = GestureRecognizer(sensitivity=0.7)
    
    # Open camera
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Connect to robot
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((ROBOT_IP, ROBOT_PORT))
    
    print("Connected to robot")
    
    try:
        while True:
            ret, frame = camera.read()
            if not ret:
                break
            
            # Recognize gesture
            gesture, annotated_frame = recognizer.recognize(frame)
            
            # Send gesture to robot
            if gesture != GestureRecognizer.GESTURE_UNKNOWN:
                data = pickle.dumps(gesture)
                message = struct.pack("L", len(data)) + data
                client_socket.sendall(message)
                print(f"Sent gesture: {gesture}")
            
            # Display on smart glass screen (if connected)
            # cv2.imshow('Smart Glass', annotated_frame)
            t
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        camera.release()
        client_socket.close()
        recognizer.release()

if __name__ == "__main__":
    main()
```

---

### Android Phone as Smart Glass

#### Using IP Webcam App

1. **Install IP Webcam** from Play Store
2. **Start Server** in app (note the IP address shown)
3. **Modify demo script** to us`e phone camera:

```python
# Replace camera initialization in demo_gesture_control.py
# camera = cv2.VideoCapture(0)

# Use phone camera instead
phone_ip = "192.168.1.101"  # IP shown in IP Webcam app
camera = cv2.VideoCapture(f"http://{phone_ip}:8080/video")
```

4. **Mount phone** on head strap or VR headset

---

## Complete System Integration

### Architecture Options

#### Option A: All Processing on Robot (Recommended)

```
Smart Glass (Camera Only)
    |
    | (WiFi/Bluetooth - video stream)
    |
    v
Robot (Raspberry Pi)
    ├── Receives video from smart glass
    ├── Runs gesture recognition
    ├── Controls motors
    └── Sends AR overlay back to smart glass
```

**Advantages:** Less processing on smart glass, longer battery

---

#### Option B: Distributed Processing

```
Smart Glass (Pi Zero)
    ├── Captures video
    ├── Runs gesture recognition
    ├── Sends commands to robot
    └── Shows AR overlay
    |
    | (WiFi/Bluetooth - commands only)
    |
    v
Robot (Raspberry Pi)
    ├── Receives commands
    └── Controls motors
```

**Advantages:** Lower bandwidth, works with poor WiFi

---

## Step-by-Step Assembly

### Robot Assembly

1. **Build chassis**: Attach motors to chassis frame
2. **Wire motors**: Connect motors to L298N driver outputs
3. **Connect driver to Pi**:
   - Motor driver pins → Pi GPIO (see diagram above)
   - Motor power → 7.4V battery
   - Pi power → 5V from buck converter
4. **Mount Pi**: Secure Pi to chassis
5. **Install camera** (optional): Pi Camera for robot's vision
6. **Test motors**: Run test script

### Smart Glass Assembly (DIY Version)

1. **3D print or craft frame**: Design to hold Pi Zero, camera, display
2. **Mount camera**: Position camera to face forward
3. **Connect display**: Wire OLED/LCD to Pi Zero I2C pins
4. **Install Pi Zero**: Secure in frame
5. **Add battery**: Attach small USB power bank
6. **Head mount**: Attach elastic strap or clip to glasses

---

## Testing Hardware

### Test 1: Motor Test

Run on robot:
```python
from robot.hardware.motor_driver import MotorDriver
import time

driver = MotorDriver()

print("Testing forward...")
driver.move_forward(0.5)
time.sleep(2)

print("Testing backward...")
driver.move_backward(0.5)
time.sleep(2)

print("Testing left...")
driver.turn_left(0.5)
time.sleep(2)

print("Testing right...")
driver.turn_right(0.5)
time.sleep(2)

print("Stopping...")
driver.stop()
driver.cleanup()
```

### Test 2: Camera Test

```python
import cv2

camera = cv2.VideoCapture(0)
ret, frame = camera.read()

if ret:
    print("Camera working!")
    cv2.imshow('Test', frame)
    cv2.waitKey(3000)
else:
    print("Camera failed!")

camera.release()
cv2.destroyAllWindows()
```

---

## Safety Tips

⚠️ **Important Safety Guidelines:**

1. **Test in open space**: Keep robot away from stairs, edges
2. **Emergency stop**: Keep hand on power switch
3. **Battery safety**: Use proper LiPo charging, don't over-discharge
4. **Secure wiring**: Prevent shorts with heat shrink tubing
5. **Start slow**: Test with low speeds (0.3) before full speed
6. **Monitor temperature**: Motors and drivers shouldn't get hot

---

## Shopping List Summary

### Basic Robot ($220)
- Raspberry Pi 4 (4GB) + SD card
- 4x DC motors + wheels
- L298N motor driver
- Robot chassis
- 7.4V LiPo battery + charger
- Buck converter
- Wires and hardware

### DIY Smart Glass ($100)
- Raspberry Pi Zero 2 W
- Pi Camera Module
- Small OLED display
- USB power bank
- Head mount / frame

### OR Use Old Android Phone ($0)
- No additional hardware needed!
- Just need IP Webcam app and mount

---

## Recommended Starter Setup (Budget: ~$250)

1. **Robot**: Raspberry Pi 4 with motors (as above)
2. **Smart Glass**: Use Android phone initially
3. **Upgrade path**: Add Pi Zero smart glass later

This lets you:
- Test the system with phone camera
- Build robot hardware first
- Add dedicated smart glass when ready
- Spend budget on robot components first

---

## Next Steps

1. ✅ Order components from list
2. ✅ Start with motor test using simulated code
3. ✅ Build robot chassis and wire motors
4. ✅ Test gesture recognition with webcam/phone
5. ✅ Integrate robot with gesture control
6. ✅ (Optional) Build dedicated smart glass

Need help with any specific part? Let me know!
