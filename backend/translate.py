from googletrans import Translator as GoogleTranslator
import asyncio

class Translator:
    def __init__(self):
        self.translator = GoogleTranslator()
        self.language_codes = {
            'hi': 'hindi',
            'ta': 'tamil', 
            'te': 'telugu',
            'ml': 'malayalam',
            'bn': 'bengali',
            'gu': 'gujarati',
            'kn': 'kannada',
            'mr': 'marathi',
            'pa': 'punjabi',
            'or': 'odia',
            'as': 'assamese',
            'en': 'english'
        }
    
    async def translate(self, text: str, target_language: str) -> str:
        """Translate text to the target language"""
        try:
            # If target language is English, return as is
            if target_language == 'en':
                return text
            
            print(f"🔄 Translating to {target_language}...")
            
            # Use Google Translate
            result = self.translator.translate(text, dest=target_language, src='en')
            translated_text = result.text
            
            print(f"✅ Translation complete: {translated_text[:100]}...")
            return translated_text
            
        except Exception as e:
            print(f"❌ Translation error: {e}")
            print("📝 Returning original text...")
            return text
    
    def is_loaded(self) -> bool:
        """Check if translator is ready"""
        return True