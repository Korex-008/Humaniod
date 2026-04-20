class SpeechToText:
    def __init__(self):
        # Initialize the speech recognition engine
        import speech_recognition as sr
        self.recognizer = sr.Recognizer()

    def listen(self):
        # Listen for audio and convert it to text
        with sr.Microphone() as source:
            print("Listening...")
            audio = self.recognizer.listen(source)

        try:
            # Recognize speech using Google Web Speech API
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Sorry, I could not understand the audio.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None