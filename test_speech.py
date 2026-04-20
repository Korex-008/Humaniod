 import unittest
from src.robot.speech.tts import TextToSpeech
from src.robot.speech.stt import SpeechToText

class TestSpeech(unittest.TestCase):

    def setUp(self):
        self.tts = TextToSpeech()
        self.stt = SpeechToText()

    def test_text_to_speech(self):
        result = self.tts.speak("Hello, robot!")
        self.assertTrue(result)

    def test_speech_to_text(self):
        # This is a placeholder for actual audio input
        audio_input = "path/to/test/audio.wav"
        result = self.stt.recognize(audio_input)
        self.assertEqual(result, "Expected text from audio")

if __name__ == '__main__':
    unittest.main()