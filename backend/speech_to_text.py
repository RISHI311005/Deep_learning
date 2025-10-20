import speech_recognition as sr
import tempfile
import os
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def audio_to_text(audio_data: bytes, audio_format: str = "webm") -> Optional[str]:
    """
    Convert audio data to text using speech recognition.
    
    Args:
        audio_data: Audio file data in bytes
        audio_format: Format of the audio file (webm, mp3, wav, etc.)
    
    Returns:
        Transcribed text or None if transcription fails
    """
    try:
        # Initialize recognizer
        recognizer = sr.Recognizer()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix=f".{audio_format}", delete=False) as temp_audio:
            temp_audio.write(audio_data)
            temp_audio_path = temp_audio.name
        
        try:
            # Load audio file
            with sr.AudioFile(temp_audio_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                # Record the audio data
                audio = recognizer.record(source)
            
            # Recognize speech using Google Web Speech API
            text = recognizer.recognize_google(audio)
            logger.info(f"Successfully transcribed audio: {text[:50]}...")
            return text
            
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Error with speech recognition service: {e}")
            return None
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
                
    except Exception as e:
        logger.error(f"Error processing audio: {e}")
        return None

def audio_to_text_offline(audio_data: bytes, audio_format: str = "webm") -> Optional[str]:
    """
    Convert audio data to text using offline speech recognition.
    
    Args:
        audio_data: Audio file data in bytes
        audio_format: Format of the audio file
    
    Returns:
        Transcribed text or None if transcription fails
    """
    try:
        # Initialize recognizer
        recognizer = sr.Recognizer()
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(suffix=f".{audio_format}", delete=False) as temp_audio:
            temp_audio.write(audio_data)
            temp_audio_path = temp_audio.name
        
        try:
            # Load audio file
            with sr.AudioFile(temp_audio_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                # Record the audio data
                audio = recognizer.record(source)
            
            # Try offline recognition first (requires pocketsphinx)
            try:
                text = recognizer.recognize_sphinx(audio)
                logger.info(f"Successfully transcribed audio offline: {text[:50]}...")
                return text
            except sr.UnknownValueError:
                logger.warning("Offline speech recognition could not understand audio")
                return None
            except sr.RequestError as e:
                logger.error(f"Error with offline speech recognition: {e}")
                # Fallback to online recognition
                return audio_to_text(audio_data, audio_format)
                
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
                
    except Exception as e:
        logger.error(f"Error processing audio offline: {e}")
        return None

# For testing purposes
if __name__ == "__main__":
    # This is just for testing the module
    print("Speech recognition module loaded successfully")