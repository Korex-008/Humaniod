import time
from robot.config import Config
from robot.controllers.motion_controller import MotionController
from robot.vision.camera import Camera
from robot.vision.vision_processor import VisionProcessor
from robot.speech.tts import TextToSpeech
from robot.speech.stt import SpeechToText
from robot.ai.assistant import Assistant
from robot.sensors.imu import IMU

def main():
    # Initialize configuration
    config = Config()

    # Initialize components
    motion_controller = MotionController(config)
    camera = Camera(config)
    vision_processor = VisionProcessor()
    tts = TextToSpeech()
    stt = SpeechToText()
    assistant = Assistant()

    # Start main loop
    try:
        while True:
            # Capture image from camera
            frame = camera.capture_frame()

            # Process the image for vision tasks
            processed_data = vision_processor.process(frame)

            # Handle speech input
            spoken_text = stt.listen()
            if spoken_text:
                response = assistant.respond(spoken_text)
                tts.speak(response)

            # Update robot's motion based on processed data
            motion_controller.update(processed_data)

            time.sleep(0.1)  # Loop delay

    except KeyboardInterrupt:
        print("Shutting down the robot.")

if __name__ == "__main__":
    main()