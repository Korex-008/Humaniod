#!/usr/bin/env python3
"""Demo script for gesture-based robot control."""

import cv2
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from robot.smartglass import GestureRecognizer


def main():
    """Run gesture recognition demo."""
    
    print("=" * 60)
    print("GESTURE RECOGNITION DEMO")
    print("=" * 60)
    print()
    
    # Initialize gesture recognizer
    recognizer = GestureRecognizer(sensitivity=0.7)
    
    # Get command mapping
    command_map = recognizer.get_gesture_command_map()
    
    print("Gesture to Command Mapping:")
    print("-" * 40)
    for gesture, command in command_map.items():
        print(f"  {gesture:15} -> {command}")
    print("-" * 40)
    print()
    
    # Open camera
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("Error: Could not open camera")
        return
    
    print("Camera opened successfully")
    print("\nPerform gestures in front of the camera:")
    print("  - Open palm (5 fingers) -> STOP")
    print("  - Closed fist -> FORWARD")
    print("  - Point index finger left -> LEFT")
    print("  - Point index finger right -> RIGHT")
    print("  - Peace sign (2 fingers) -> WAVE")
    print("\nPress 'q' to quit")
    print()
    
    last_gesture = None
    
    try:
        while True:
            # Capture frame
            ret, frame = camera.read()
            if not ret:
                print("Failed to capture frame")
                break
            
            # Recognize gesture
            gesture, annotated_frame = recognizer.recognize(frame)
            
            # Display detected gesture and command
            if gesture != GestureRecognizer.GESTURE_UNKNOWN:
                command = command_map.get(gesture, "UNKNOWN")
                
                # Only print when gesture changes
                if gesture != last_gesture:
                    print(f"Gesture: {gesture:15} -> Command: {command}")
                    last_gesture = gesture
            
            # Add text overlay
            cv2.putText(annotated_frame, f"Gesture: {gesture}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            if gesture in command_map:
                command = command_map[gesture]
                cv2.putText(annotated_frame, f"Command: {command}", (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            # Display frame
            cv2.imshow('Gesture Recognition Demo', annotated_frame)
            
            # Check for quit
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        # Cleanup
        camera.release()
        cv2.destroyAllWindows()
        recognizer.release()
        print("\nDemo ended")


if __name__ == "__main__":
    main()
