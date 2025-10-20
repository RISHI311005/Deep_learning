import requests
import os
import asyncio
import random
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class StoryGenerator:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise Exception("GOOGLE_API_KEY not found in environment variables")
        
        print("📚 Google Gemini Pro API initialized for story generation")
    
    async def generate_story(self, caption: str, language: str = "en") -> str:
        """Generate a story based on the image caption using Google Gemini Pro"""
        try:
            print(f"📚 Generating story from caption: {caption}")
            
            # Create story prompt based on language
            if language == "en":
                prompt = f"""Create a captivating short story based on this image description: "{caption}"

Requirements:
- Write an engaging story suitable for all ages
- Include vivid descriptions and characters
- Keep it between 150-250 words
- Have a clear beginning, middle, and end
- Make it inspiring and imaginative
- Include some dialogue if appropriate

Story:"""
            else:
                prompt = f"""Create a captivating short story based on this image description: "{caption}"

Requirements:
- Write in English first (will be translated later)
- Make it engaging and suitable for all ages
- Include vivid descriptions and characters
- Keep it between 150-250 words
- Have a clear beginning, middle, and end
- Make it inspiring and imaginative
- Include some dialogue if appropriate

Story:"""
            
            # Prepare the request to Google Gemini Pro API
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}"
            
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                    "maxOutputTokens": 500,
                    "temperature": 0.8,
                    "topP": 0.9
                }
            }
            
            # Make the API request
            response = requests.post(url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    story = result['candidates'][0]['content']['parts'][0]['text']
                    story = self._clean_story(story)
                    print(f"✅ Generated story: {story[:100]}...")
                    return story
                else:
                    print("⚠️ No story generated, using fallback")
                    return self._generate_template_story(caption, language)
            else:
                print(f"❌ API error: {response.status_code} - {response.text}")
                return self._generate_template_story(caption, language)
                
        except Exception as e:
            print(f"❌ Error in story generation: {e}")
            return self._generate_template_story(caption, language)
    
    def _generate_template_story(self, caption: str, language: str) -> str:
        """Generate story using templates as fallback"""
        
        # Story templates
        templates = [
            f"Once upon a time, in a world where {caption.lower()}, there lived a young adventurer named Sam. Sam discovered that this magical place held secrets beyond imagination. With courage and determination, Sam embarked on a journey that would change everything. Through challenges and wonder, Sam learned that sometimes the most beautiful stories begin with a single moment captured in time. As the sun set on this incredible day, Sam smiled, knowing that new adventures awaited tomorrow.",
            
            f"In a realm where {caption.lower()}, lived a wise storyteller who knew that every image held a thousand tales. One day, a curious child asked about the scene before them. 'This is not just what you see,' the storyteller began, 'but a gateway to infinite possibilities.' As the story unfolded, magic filled the air, and the ordinary became extraordinary. The child learned that stories live all around us, waiting for someone brave enough to discover them.",
            
            f"Long ago, when the world was young and full of wonder, there existed a place where {caption.lower()}. Here, dreams took shape and imagination knew no bounds. A gentle spirit guardian watched over this realm, ensuring that every story told would touch the heart of those who listened. Visitors from far and wide would come to witness the beauty and leave with stories that would last a lifetime. For in this magical place, every moment was a new beginning.",
            
            f"There was something special about the scene where {caption.lower()}. Maya, a young artist, felt drawn to capture not just the image, but the story it whispered. As she painted, the colors seemed to dance and the scene came alive with tales of friendship, adventure, and hope. Her brush strokes revealed hidden characters and secret paths that led to amazing discoveries. When Maya finished, she realized she hadn't just created art—she had unlocked a story that would inspire others to see magic in the everyday world."
        ]
        
        story = random.choice(templates)
        print(f"📚 Generated template story: {story[:100]}...")
        return story
    
    def _clean_story(self, story: str) -> str:
        """Clean up the generated story"""
        # Remove any prompt remnants
        if "Story:" in story:
            story = story.split("Story:")[-1].strip()
        
        # Remove any incomplete sentences at the end
        sentences = story.split('.')
        if len(sentences) > 1 and len(sentences[-1].strip()) < 10:
            story = '.'.join(sentences[:-1]) + '.'
        
        # Ensure it doesn't exceed reasonable length
        if len(story) > 600:
            sentences = story.split('.')
            story = '.'.join(sentences[:5]) + '.'
        
        return story.strip()
    
    def is_loaded(self) -> bool:
        """Check if the story generator is ready"""
        return self.api_key is not None