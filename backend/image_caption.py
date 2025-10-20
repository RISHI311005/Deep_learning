import requests
import base64
import os
from PIL import Image
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ImageCaptioner:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise Exception("GOOGLE_API_KEY not found in environment variables")
        
        print("📸 Google Gemini Vision API initialized")
    
    async def generate_caption(self, image_path: str) -> str:
        """Generate caption for the given image using Google Gemini Vision API"""
        try:
            print(f"📸 Analyzing image: {image_path}")
            
            # Read and encode the image
            with open(image_path, "rb") as image_file:
                image_content = image_file.read()
                image_base64 = base64.b64encode(image_content).decode('utf-8')
            
            # Prepare the request to Google Gemini Vision API
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro-vision:generateContent?key={self.api_key}"
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": "Describe this image in a detailed, story-friendly way. Focus on the main subjects, setting, mood, and atmosphere. Keep it engaging and suitable for creating a story. Write 1-2 sentences that capture the essence of what you see."
                            },
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": image_base64
                                }
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "maxOutputTokens": 150,
                    "temperature": 0.7
                }
            }
            
            # Make the API request
            response = requests.post(url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    caption = result['candidates'][0]['content']['parts'][0]['text']
                    print(f"✅ Generated caption: {caption}")
                    return caption
                else:
                    print("⚠️ No caption generated, using fallback")
                    return self._fallback_caption()
            else:
                print(f"❌ API error: {response.status_code} - {response.text}")
                return self._fallback_caption()
                
        except Exception as e:
            print(f"❌ Error generating caption: {e}")
            return self._fallback_caption()
    
    def _fallback_caption(self) -> str:
        """Fallback caption when API fails"""
        return "A captivating scene that sparks imagination and wonder, perfect for storytelling."
    
    def is_loaded(self) -> bool:
        """Check if the captioner is ready"""
        return self.api_key is not None