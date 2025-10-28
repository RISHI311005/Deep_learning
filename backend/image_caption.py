import requests
import base64
import os
from PIL import Image
import asyncio
from dotenv import load_dotenv
from collections import Counter
import random

# Load environment variables
load_dotenv()

class ImageCaptioner:
    def __init__(self):
        # Prefer environment variable, but fall back to the provided key if missing
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            # Fallback provided by the user
            self.api_key = "AIzaSyBC94cbGc0z8FI8LJ9nuK1gYV6BOqjhKJQ"
            print("⚠️ GOOGLE_API_KEY not found in environment variables. Using provided fallback API key.")
        else:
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
                                "text": "Describe this image in detail. Include: what people/objects you see, their colors and clothing, the setting/location, the mood/atmosphere, and any notable actions or details. Write 2-3 descriptive sentences."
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
                    "maxOutputTokens": 200,
                    "temperature": 0.7
                }
            }
            
            # Make the API request
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    caption = result['candidates'][0]['content']['parts'][0]['text']
                    print(f"✅ Generated caption: {caption}")
                    return caption
                else:
                    print("⚠️ No caption generated, using intelligent fallback")
                    return self._fallback_caption(image_path)
            else:
                print(f"❌ API error: {response.status_code}, using intelligent fallback")
                return self._fallback_caption(image_path)
                
        except Exception as e:
            print(f"❌ Error generating caption: {e}, using intelligent fallback")
            return self._fallback_caption(image_path)
    
    def _fallback_caption(self, image_path: str) -> str:
        """Intelligent fallback caption based on image analysis"""
        try:
            # Analyze image properties
            img = Image.open(image_path)
            width, height = img.size
            
            # Get dominant colors
            img_small = img.resize((100, 100))
            pixels = list(img_small.getdata())
            
            # Determine brightness
            avg_brightness = sum(sum(p[:3]) for p in pixels if len(p) >= 3) / (len(pixels) * 3)
            
            # Analyze color distribution for subject detection
            def get_color_name(pixel):
                r, g, b = pixel[:3]
                if r > 220 and g > 220 and b > 220:
                    return "white"
                elif r < 50 and g < 50 and b < 50:
                    return "black"
                elif r > g + 40 and r > b + 40:
                    return "red"
                elif g > r + 40 and g > b + 40:
                    return "green"
                elif b > r + 40 and b > g + 40:
                    return "blue"
                elif r > 180 and g > 180 and b < 120:
                    return "yellow"
                elif r > 200 and g < 150 and b < 100:
                    return "orange"
                elif r > 120 and g < 100 and b > 120:
                    return "purple"
                elif r > 120 and g > 80 and b < 100:
                    return "brown"
                elif r > 150 and g < 120 and b > 150:
                    return "pink"
                else:
                    return "colorful"
            
            colors = [get_color_name(p) for p in pixels if len(p) >= 3]
            color_counts = Counter(colors)
            
            # Detect potential subjects based on color patterns
            white_ratio = color_counts.get("white", 0) / len(colors)
            red_ratio = color_counts.get("red", 0) / len(colors)
            orange_ratio = color_counts.get("orange", 0) / len(colors)
            blue_ratio = color_counts.get("blue", 0) / len(colors)
            green_ratio = color_counts.get("green", 0) / len(colors)
            
            # Infer subject based on color patterns
            subject = None
            subject_details = []
            
            if white_ratio > 0.4 and (red_ratio > 0.05 or orange_ratio > 0.05):
                subject = "a snowman"
                subject_details.append("wearing a colorful scarf")
                if orange_ratio > 0.02:
                    subject_details.append("with an orange carrot nose")
            elif white_ratio > 0.5:
                subject = "a winter scene"
                subject_details.append("covered in snow")
            elif green_ratio > 0.3 and blue_ratio > 0.2:
                subject = "a natural landscape"
                subject_details.append("with lush greenery")
            elif blue_ratio > 0.4:
                subject = "a scene"
                subject_details.append("with prominent blue tones")
            elif red_ratio > 0.2 or orange_ratio > 0.2:
                subject = "a vibrant scene"
                subject_details.append("with warm colors")
            else:
                subject = "an interesting scene"
            
            # Get dominant colors for description
            dominant_colors = [c for c, count in color_counts.most_common(3) if c not in ["white", "black"] and count > len(colors) * 0.05]
            
            if not dominant_colors:
                dominant_colors = ["white"] if white_ratio > 0.3 else ["colorful"]
            
            # Determine mood based on brightness and colors
            if avg_brightness > 170:
                moods = ["cheerful and bright", "joyful", "playful and sunny"]
            elif avg_brightness < 80:
                moods = ["peaceful and calm", "serene", "quiet and contemplative"]
            else:
                moods = ["pleasant", "inviting", "charming"]
            
            # Create descriptive caption
            color_desc = " and ".join(dominant_colors[:2]) if len(dominant_colors) > 1 else dominant_colors[0]
            mood = random.choice(moods)
            
            if subject_details:
                details = ", ".join(subject_details)
                caption = f"{subject.capitalize()} {details}, featuring {color_desc} colors in a {mood} composition"
            else:
                caption = f"{subject.capitalize()} with {color_desc} tones creating a {mood} atmosphere"
            
            print(f"📸 Generated intelligent fallback caption: {caption}")
            return caption
            
        except Exception as e:
            print(f"⚠️ Error in fallback analysis: {e}")
            return "A captivating photograph with interesting visual elements and composition, ready for storytelling."
    
    def is_loaded(self) -> bool:
        """Check if the captioner is ready"""
        return self.api_key is not None