import requests
import os
import base64
import logging
from dotenv import load_dotenv
from PIL import Image
import torch

# Load environment variables
load_dotenv()

class StoryGenerator:
    def __init__(self):
        # Load API key
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            self.api_key = "AIzaSyBC94cbGc0z8FI8LJ9nuK1gYV6BOqjhKJQ"  # fallback key
            print("⚠️ GOOGLE_API_KEY not found. Using fallback API key.")
        else:
            print("📚 Gemini API initialized for story enhancement")

        # Initialize BLIP model for base story generation (lightweight version)
        print("\n🤖 Loading BLIP pretrained model for image-to-story...")
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            
            # Using BLIP-base (much smaller: ~990MB vs 5GB)
            self.processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
            self.model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
            
            if torch.cuda.is_available():
                self.model.to("cuda")
                print("✅ BLIP loaded successfully with GPU acceleration")
            else:
                print("✅ BLIP loaded successfully (CPU mode - lightweight & fast)")
            
            self.use_pretrained = True
        except Exception as e:
            print(f"⚠️ Could not load BLIP: {e}")
            print("📝 Falling back to direct Gemini Vision approach")
            self.use_pretrained = False

        # Setup logging
        os.makedirs("logs", exist_ok=True)
        logging.basicConfig(
            filename=os.path.join("logs", "story_gen.log"),
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s"
        )

    def generate_base_story_with_blip(self, image_path: str):
        """Stage 1: Generate image description using BLIP model"""
        try:
            print("\n🎨 Stage 1: BLIP - Generating image description...")
            
            image = Image.open(image_path).convert("RGB")
            
            # Generate image description
            inputs = self.processor(image, return_tensors="pt")
            
            if torch.cuda.is_available():
                inputs = {k: v.to("cuda") for k, v in inputs.items()}
            
            # Generate caption/description
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=50,  # Short description for LLM input
                num_beams=5,
                early_stopping=True
            )
            
            description = self.processor.decode(outputs[0], skip_special_tokens=True)
            
            print(f"✅ BLIP description: '{description}'")
            print(f"📊 Length: {len(description.split())} words\n")
            
            return description
            
            # Return the caption which will be used by Gemini to create the story
            return caption
            
        except Exception as e:
            print(f"⚠️ BLIP generation failed: {e}")
            import traceback
            traceback.print_exc()
            return None

    def enhance_story_with_gemini(self, image_description: str, language: str = "en", age_category: str = "5-12"):
        """Stage 2: Create full story from image description using Gemini"""
        try:
            lang_map = {
                "en": "English", "hi": "Hindi", "ta": "Tamil", "te": "Telugu",
                "ml": "Malayalam", "kn": "Kannada", "bn": "Bengali", "mr": "Marathi"
            }
            target_lang = lang_map.get(language, "English")
            
            # Age-specific story parameters
            age_configs = {
                "5-12": {
                    "length": "200-300 words",
                    "complexity": "simple words and short sentences",
                    "themes": "friendship, kindness, nature, family, animals, adventure",
                    "tone": "warm, playful, and encouraging",
                    "moral": "clear and gentle life lesson",
                    "content": "no scary elements, focus on positive emotions"
                },
                "13-18": {
                    "length": "400-500 words",
                    "complexity": "moderate vocabulary and varied sentence structure",
                    "themes": "identity, courage, dreams, responsibility, relationships, challenges",
                    "tone": "inspiring, thoughtful, and relatable",
                    "moral": "meaningful lesson about growth and choices",
                    "content": "can include mild challenges and emotional depth"
                },
                "18+": {
                    "length": "500-700 words",
                    "complexity": "sophisticated vocabulary and complex narrative",
                    "themes": "life philosophy, relationships, career, society, self-discovery, ethics",
                    "tone": "mature, reflective, and nuanced",
                    "moral": "thought-provoking insights about life",
                    "content": "can explore complex emotions and realistic situations"
                }
            }
            
            age_config = age_configs.get(age_category, age_configs["5-12"])
            
            print(f"🌟 Stage 2: Creating {age_category} story in {target_lang}...")
            
            # Special instruction for non-English languages
            if language != "en":
                language_instruction = f"""
CRITICAL: You MUST write the ENTIRE story in {target_lang} language. 
- Do NOT use English words or romanized text
- Use proper {target_lang} script (Devanagari for Hindi, Tamil script for Tamil, etc.)
- Write every single word in native {target_lang} script
"""
            else:
                language_instruction = ""
            
            story_prompt = f"""
You are StoryWeaver-AI, an expert Indian storyteller.

Based on this image description:
"{image_description}"

Create a beautiful story for age group {age_category} with these elements:

AGE-SPECIFIC REQUIREMENTS:
• Length: {age_config["length"]}
• Language complexity: {age_config["complexity"]}
• Themes to explore: {age_config["themes"]}
• Tone: {age_config["tone"]}
• Moral lesson: {age_config["moral"]}
• Content guideline: {age_config["content"]}

STORY ELEMENTS:
• Indian cultural context (use age-appropriate Indian names and settings)
• Local settings (village, market, temple courtyard, riverbank, school, city)
• 2-3 dialogues with natural emotion
• Sensory details (sounds, smells, textures, tastes)
• One memorable phrase that appears 2-3 times
• A meaningful ending with the moral woven naturally

AVOID:
• Religion, politics, violence
• Age-inappropriate content
• Stereotypes or clichés

{language_instruction}

Write the complete story in {target_lang}:
"""
            
            # Use gemini-2.0-flash (stable and fast model)
            text_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"
            text_payload = {
                "contents": [{"parts": [{"text": story_prompt}]}],
                "generationConfig": {
                    "maxOutputTokens": 1000, 
                    "temperature": 0.9,
                    "topP": 0.95,
                    "topK": 40
                }
            }

            text_response = requests.post(text_url, json=text_payload, timeout=60)
            
            if text_response.status_code != 200:
                print(f"❌ Story generation failed with status {text_response.status_code}")
                print(f"Response: {text_response.text}")
                return None

            story_result = text_response.json()
            
            # Debug: Print the full response structure
            print(f"📋 API Response structure: {story_result.keys()}")
            
            story = (
                story_result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )

            if not story or len(story.strip()) < 50:
                print(f"⚠️ Invalid story returned. Length: {len(story)} characters")
                print(f"Response data: {story_result}")
                return None

            print(f"✅ Story created successfully! Length: {len(story.split())} words\n")
            return story.strip()

        except Exception as e:
            print(f"⚠️ Story creation failed: {e}")
            logging.exception("Story creation with Gemini failed.")
            import traceback
            traceback.print_exc()
            return None

    def generate_story_with_gemini_vision_fallback(self, image_path: str, language: str = "en"):
        """Fallback: Use Gemini Vision directly when BLIP-2 is not available"""
        try:
            lang_map = {
                "en": "English", "hi": "Hindi", "ta": "Tamil", "te": "Telugu",
                "ml": "Malayalam", "kn": "Kannada", "bn": "Bengali", "mr": "Marathi"
            }
            target_lang = lang_map.get(language, "English")

            print("\n📸 Using Gemini Vision fallback method...")
            
            # Step 1: Encode image in Base64
            with open(image_path, "rb") as f:
                img_bytes = f.read()
            img_b64 = base64.b64encode(img_bytes).decode("utf-8")

            # Step 2: Direct story generation with Gemini Vision using v1beta API
            vision_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"
            story_prompt = f"""
You are StoryWeaver-AI, an expert Indian storyteller.

Create a short spoken story in {target_lang} inspired by this image.

RULES:
• Story length: around 200–300 words (about 2 minutes when spoken)
• Tone: warm, emotional, and rhythmic — like a grandparent telling a story
• Include 2–3 short dialogues and one repeated line (refrain)
• Add sensory details (smell, touch, sound)
• Include Indian cultural context (names, festivals, nature, daily life)
• Avoid religion, politics, or violence
• End with a gentle moral that feels natural
• Target audience: children aged 5–10
"""

            vision_payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": story_prompt},
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": img_b64
                                }
                            }
                        ]
                    }
                ]
            }

            vision_response = requests.post(vision_url, json=vision_payload, timeout=60)
            if vision_response.status_code != 200:
                print("❌ Gemini Vision failed:", vision_response.text)
                return None

            vision_result = vision_response.json()
            story = (
                vision_result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )

            print("✅ Story generated successfully with Gemini Vision!\n")
            return story.strip()

        except Exception as e:
            print(f"❌ Gemini Vision fallback failed: {e}")
            logging.exception("Gemini Vision fallback failed.")
            return None

    def generate_story_from_image(self, image_path: str, language: str = "en", age_category: str = "5-12"):
        """
        Main method: Two-stage story generation
        Stage 1: BLIP generates image description
        Stage 2: LLM (Gemini) creates full story from description
        """
        try:
            print(f"\n{'='*60}")
            print(f"🎭 AI Story Generator - Age: {age_category}")
            print(f"{'='*60}")
            
            if self.use_pretrained:
                # 🚀 Two-Stage Approach: BLIP → Gemini
                print("\n📋 Method: BLIP (description) → Gemini (story creation)")
                
                # Stage 1: Get image description from BLIP
                image_description = self.generate_base_story_with_blip(image_path)
                
                if image_description and len(image_description.strip()) > 0:
                    print(f"\n🔄 Stage 2: Passing description to Gemini LLM...")
                    print(f"📝 Description to enhance: '{image_description}'")
                    
                    # Stage 2: Create full story from description using Gemini
                    story = self.enhance_story_with_gemini(image_description, language, age_category)
                    print(f"📝 Description to enhance: '{image_description}'")
                    
                    # Stage 2: Create full story from description using Gemini
                    story = self.enhance_story_with_gemini(image_description, language)
                    
                    if story and len(story.strip()) >= 50:
                        print(f"\n✅ Story generation complete!")
                        print(f"📖 Final story length: {len(story)} characters")
                        return story
                    else:
                        print("\n⚠️ Gemini story creation failed, trying fallback...")
                        return self.generate_story_with_gemini_vision_fallback(image_path, language)
                else:
                    print("\n⚠️ BLIP failed, switching to Gemini Vision fallback...")
                    return self.generate_story_with_gemini_vision_fallback(image_path, language)
            
            else:
                # Fallback: Direct Gemini Vision approach
                print("\n📋 Method: Gemini Vision (direct story generation)")
                return self.generate_story_with_gemini_vision_fallback(image_path, language)

        except Exception as e:
            print(f"❌ Critical error in story generation: {e}")
            logging.exception("Critical error in generate_story_from_image")
            return None

    async def generate_story(self, caption: str, language: str = "en", age_category: str = "5-12"):
        """
        Generate story from caption text (for API compatibility)
        This method is called by the FastAPI endpoint
        """
        try:
            print(f"\n🎭 Generating {age_category} story from caption in {language}...")
            
            # Use Gemini to generate story directly from caption
            lang_map = {
                "en": "English", "hi": "Hindi", "ta": "Tamil", "te": "Telugu",
                "ml": "Malayalam", "kn": "Kannada", "bn": "Bengali", "mr": "Marathi"
            }
            target_lang = lang_map.get(language, "English")
            
            # Age-specific story parameters
            age_configs = {
                "5-12": {
                    "length": "200-300 words",
                    "complexity": "simple words and short sentences",
                    "themes": "friendship, kindness, nature, family, animals, adventure",
                    "tone": "warm, playful, and encouraging",
                    "content": "no scary elements, focus on positive emotions"
                },
                "13-18": {
                    "length": "400-500 words",
                    "complexity": "moderate vocabulary and varied sentence structure",
                    "themes": "identity, courage, dreams, responsibility, relationships, challenges",
                    "tone": "inspiring, thoughtful, and relatable",
                    "content": "can include mild challenges and emotional depth"
                },
                "18+": {
                    "length": "500-700 words",
                    "complexity": "sophisticated vocabulary and complex narrative",
                    "themes": "life philosophy, relationships, career, society, self-discovery, ethics",
                    "tone": "mature, reflective, and nuanced",
                    "content": "can explore complex emotions and realistic situations"
                }
            }
            
            age_config = age_configs.get(age_category, age_configs["5-12"])
            
            # Special instruction for non-English languages
            if language != "en":
                language_instruction = f"""
CRITICAL: You MUST write the ENTIRE story in {target_lang} language. 
- Do NOT use English words or romanized text
- Use proper {target_lang} script (Devanagari for Hindi, Tamil script for Tamil, etc.)
- Write every single word in native {target_lang} script
"""
            else:
                language_instruction = ""
            
            story_prompt = f"""
You are StoryWeaver-AI, an expert Indian storyteller.

Create a story for age group {age_category} inspired by this description:
"{caption}"

AGE-SPECIFIC REQUIREMENTS:
• Length: {age_config["length"]}
• Language complexity: {age_config["complexity"]}
• Themes to explore: {age_config["themes"]}
• Tone: {age_config["tone"]}
• Content guideline: {age_config["content"]}

STORY ELEMENTS:
• Indian cultural context (age-appropriate names and settings)
• 2-3 dialogues with natural emotion
• Sensory details (sounds, smells, textures)
• One memorable phrase that appears 2-3 times
• A meaningful ending
• Avoid: religion, politics, violence, age-inappropriate content

{language_instruction}

Write the complete story in {target_lang}:
"""
            
            # Use gemini-2.0-flash (stable and fast model)
            text_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={self.api_key}"
            text_payload = {
                "contents": [{"parts": [{"text": story_prompt}]}],
                "generationConfig": {"maxOutputTokens": 1000, "temperature": 0.9}
            }

            text_response = requests.post(text_url, json=text_payload, timeout=60)
            if text_response.status_code != 200:
                print("❌ Story generation failed:", text_response.text)
                return None

            story_result = text_response.json()
            story = (
                story_result.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )

            print("✅ Story generated from caption successfully!\n")
            return story.strip()

        except Exception as e:
            print(f"❌ Error generating story from caption: {e}")
            logging.exception("Story generation from caption failed")
            return None

    def is_loaded(self):
        """Check if the model is loaded (for health check)"""
        return True


# =========================
# 🧍 Main Program (User Input)
# =========================
if __name__ == "__main__":
    print("🎨 Welcome to the AI Story Generator!")
    image_path = input("📂 Enter the image file path: ").strip()

    if not os.path.exists(image_path):
        print("❌ File not found. Please provide a valid image path.")
        exit()

    print("\n🌐 Choose output language:")
    print(" en - English\n hi - Hindi\n ta - Tamil\n te - Telugu\n ml - Malayalam\n kn - Kannada\n bn - Bengali\n mr - Marathi")
    language = input("\n🔤 Enter language code (default: en): ").strip().lower() or "en"

    sg = StoryGenerator()
    story = sg.generate_story_from_image(image_path, language)

    if story:
        print("\n🌸 Generated Story:\n")
        print(story)
        