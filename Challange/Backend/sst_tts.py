import whisper
from gtts import gTTS
import os
from config import WHISPER_MODEL

whisper_model = None

def load_whisper():
    global whisper_model
    if whisper_model is None:
        whisper_model = whisper.load_model(WHISPER_MODEL)

def speech_to_text(audio_path):
    load_whisper()
    result = whisper_model.transcribe(audio_path)
    text = result.get('text', '')
    return text

def text_to_speech(text, out_mp3="out.mp3", lang='en'):
    tts = gTTS(text=text, lang=lang)
    tts.save(out_mp3)
    return out_mp3
