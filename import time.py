import time
import threading
import queue
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import bluetooth  # pybluez library

# --- Robot Modules (from your humanoid project) ---
from robot.config import Config
from robot.controllers.motion_controller import MotionController
from robot.vision.camera import Camera
from robot.vision.vision_processor import VisionProcessor
from robot.speech.tts import TextToSpeech
from robot.speech.stt import SpeechToText
from robot.ai.assistant import Assistant

# --- Shared Queue for SmartGlass responses ---
resp_q = queue.Queue()

# --- Robot Setup ---
def start_robot_server():
    config = Config()
    motion_controller = MotionController(config)
    camera = Camera(config)
    vision_processor = VisionProcessor()
    tts = TextToSpeech()
    stt = SpeechToText()
    assistant = Assistant()

    # Bluetooth server
    server_sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
    server_sock.bind(("", 1))
    server_sock.listen(1)
    print("Robot waiting for Smart Glass connection...")
    client_sock, addr = server_sock.accept()
    print("Connected to Smart Glass:", addr)

    try:
        while True:
            # --- Receive Smart Glass Commands ---
            data = client_sock.recv(1024).decode("utf-8").strip()
            if data:
                print("Received:", data)
                if data == "CMD_01":
                    motion_controller.walk_forward()
                elif data == "CMD_02":
                    motion_controller.turn_left()
                elif data == "CMD_03":
                    motion_controller.wave_hand()
                elif data.startswith("SPEAK:"):
                    phrase = data.replace("SPEAK:", "")
                    tts.speak(phrase)

            # --- Robot’s own vision + AI ---
            frame = camera.capture_frame()
            processed_data = vision_processor.process(frame)
            motion_controller.update(processed_data)

            # --- Robot’s own speech ---
            spoken_text = stt.listen()
            if spoken_text:
                response = assistant.respond(spoken_text)
                tts.speak(response)

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("Shutting down robot.")
    finally:
        client_sock.close()
        server_sock.close()

# --- Smart Glass Setup ---
class SmartGlassApp:
    def __init__(self, root, robot_address):
        self.root = root
        self.robot_address = robot_address
        self.connection = None
        self.setup_window()
        self.create_widgets()
        self.poll_queue()
        self.connect_robot()

    def connect_robot(self):
        try:
            self.connection = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.connection.connect((self.robot_address, 1))
            print("Smart Glass connected to robot.")
        except Exception as e:
            print("Connection failed:", e)

    def send_robot_command(self, cmd):
        if self.connection:
            try:
                self.connection.send(cmd)
                print("Sent:", cmd)
            except Exception as e:
                print("Send failed:", e)

    def setup_window(self):
        r = self.root
        r.title("Smart Glass")
        r.geometry("480x300+60+60")

    def create_widgets(self):
        frm = tk.Frame(self.root, bg="#111111")
        frm.pack(fill="both", expand=True, padx=8, pady=8)

        self.output = ScrolledText(frm, height=12, wrap="word", bg="#0b0c0d", fg="#e6eef3")
        self.output.insert("end", "Smart Glass ready.\n")
        self.output.config(state="disabled")
        self.output.pack(fill="both", expand=True, pady=(0,6))

        entry_frame = tk.Frame(frm, bg="#111111")
        entry_frame.pack(fill="x")

        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(entry_frame, textvariable=self.input_var)
        self.input_entry.pack(side="left", fill="x", expand=True, padx=(0,6))
        self.input_entry.bind("<Return>", lambda e: self.on_send())

        send_btn = tk.Button(entry_frame, text="Send", command=self.on_send)
        send_btn.pack(side="right")

    def append_output(self, text: str):
        self.output.config(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.config(state="disabled")

    def on_send(self):
        txt = self.input_var.get().strip()
        if not txt:
            return
        self.append_output(f"You: {txt}")
        self.input_var.set("")

        # Map text to robot commands
        if txt.lower() == "walk forward":
            self.send_robot_command("CMD_01")
        elif txt.lower() == "turn left":
            self.send_robot_command("CMD_02")
        elif txt.lower() == "wave":
            self.send_robot_command("CMD_03")
        elif txt.lower().startswith("say "):
            phrase = txt[4:]
            self.send_robot_command(f"SPEAK:{phrase}")

    def poll_queue(self):
        try:
            while True:
                resp = resp_q.get_nowait()
                self.append_output(resp)
            # optional: speak responses here
        except queue.Empty:
            pass
        self.root.after(200, self.poll_queue)

# --- Entrypoint ---
def main():
    # Run Smart Glass GUI
    robot_address = "XX:XX:XX:XX:XX:XX"  # replace with robot MAC
    root = tk.Tk()
    app = SmartGlassApp(root, robot_address)
    root.mainloop()

if __name__ == "__main__":
    main()
