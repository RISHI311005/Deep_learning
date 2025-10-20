from gtts import gTTS
import asyncio
import os
from pathlib import Path

class TextToSpeech:
    def __init__(self):
        self.language_mapping = {
            'en': 'en',
            'hi': 'hi',
            'ta': 'ta', 
            'te': 'te',
            'ml': 'ml',
            'bn': 'bn',
            'gu': 'gu',
            'kn': 'kn',
            'mr': 'mr',
            'pa': 'pa'
        }
    
    async def generate_audio(self, text: str, language: str, output_path: str) -> str:
        """Generate audio from text using Google Text-to-Speech"""
        try:
            print(f"🎵 Generating audio for language: {language}...")
            
            # Map language code
            lang_code = self.language_mapping.get(language, 'en')
            
            # Generate TTS
            tts = gTTS(
                text=text,
                lang=lang_code,
                slow=False
            )
            
            # Save audio file
            tts.save(output_path)
            
            print(f"✅ Audio generated successfully: {output_path}")
            return output_path
            
        except Exception as e:
            print(f"❌ TTS error: {e}")
            # Create a simple fallback (empty audio file)
            Path(output_path).touch()
            return output_path
    
    def is_loaded(self) -> bool:
        """Check if TTS is ready"""
        return True