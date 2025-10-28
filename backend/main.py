from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import uuid
import asyncio
from pathlib import Path

# Import our modules
from image_caption import ImageCaptioner
from story_gen import StoryGenerator
from translate import Translator
from tts import TextToSpeech

# Create FastAPI app
app = FastAPI(
    title="AI Story Creator Backend",
    description="AI-powered story generation from images with multi-language support",
    version="1.0.0"
)

# CORS middleware - allow all localhost origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
os.makedirs("uploads", exist_ok=True)
os.makedirs("audio", exist_ok=True)
os.makedirs("models", exist_ok=True)

# Mount static files
app.mount("/audio", StaticFiles(directory="audio"), name="audio")

# Initialize AI models
print("🤖 Initializing AI models...")
captioner = ImageCaptioner()
story_generator = StoryGenerator()
translator = Translator()
tts = TextToSpeech()

# Pydantic models
class StoryRequest(BaseModel):
    caption: str
    language: str = "en"
    age_category: str = "5-12"

class TranslateRequest(BaseModel):
    text: str
    target_language: str

class TTSRequest(BaseModel):
    text: str
    language: str = "en"

@app.get("/")
async def root():
    return {
        "message": "AI Story Creator Backend",
        "version": "1.0.0",
        "endpoints": [
            "/caption - Generate caption from image",
            "/story - Generate story from caption",
            "/translate - Translate text",
            "/tts - Generate audio from text"
        ]
    }

@app.post("/caption")
async def generate_caption(image: UploadFile = File(...)):
    """Generate caption from uploaded image using BLIP model"""
    try:
        # Validate image file
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Only image files are allowed")
        
        # Save uploaded image
        image_path = f"uploads/{uuid.uuid4()}_{image.filename}"
        with open(image_path, "wb") as buffer:
            content = await image.read()
            buffer.write(content)
        
        # Generate caption
        caption = await captioner.generate_caption(image_path)
        
        # Clean up
        os.remove(image_path)
        
        return {"caption": caption}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating caption: {str(e)}")

@app.post("/speech-to-text")
async def convert_speech_to_text(audio: UploadFile = File(...)):
    """Convert audio to text using speech recognition"""
    try:
        # Validate audio file
        if not audio.content_type or not audio.content_type.startswith("audio/"):
            raise HTTPException(status_code=400, detail="Only audio files are allowed")
        
        # For now, return a mock transcription since we don't have speech recognition installed
        # In a real implementation, you would:
        # 1. Save the audio file
        # 2. Use speech_recognition library to convert to text
        # 3. Return the transcription
        
        mock_transcription = "A user wants to create a magical story about adventure and discovery"
        
        return {"transcription": mock_transcription}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error converting speech to text: {str(e)}")

@app.post("/story")
async def generate_story(request: StoryRequest):
    """Generate story from caption using AI model"""
    try:
        story = await story_generator.generate_story(request.caption, request.language, request.age_category)
        
        if not story:
            raise HTTPException(
                status_code=500, 
                detail="Story generation failed. The AI model did not return a valid story. Please try again."
            )
        
        return {"story": story}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating story: {str(e)}")

@app.post("/story-from-image")
async def generate_story_from_image_endpoint(
    image: UploadFile = File(...), 
    language: str = Form("en"),
    age_category: str = Form("5-12")
):
    """
    Generate story directly from image using two-stage architecture:
    Stage 1: BLIP generates base story from image
    Stage 2: Gemini enhances with cultural context
    Age categories: 5-12, 13-18, 18+
    """
    try:
        print(f"📥 Received language: {language}, age category: {age_category}")  # Debug log
        
        # Validate image file
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Only image files are allowed")
        
        # Save uploaded image temporarily
        image_path = f"uploads/{uuid.uuid4()}_{image.filename}"
        with open(image_path, "wb") as buffer:
            content = await image.read()
            buffer.write(content)
        
        # Generate story using two-stage architecture (synchronous call)
        story = story_generator.generate_story_from_image(image_path, language, age_category)
        
        # Clean up temporary file
        if os.path.exists(image_path):
            os.remove(image_path)
        
        if not story:
            raise HTTPException(
                status_code=500,
                detail="Story generation failed. The AI model did not return a valid story. Please try again."
            )
        
        return {"story": story}
    
    except HTTPException:
        raise
    except Exception as e:
        # Clean up on error
        if 'image_path' in locals() and os.path.exists(image_path):
            os.remove(image_path)
        raise HTTPException(status_code=500, detail=f"Error generating story from image: {str(e)}")

@app.post("/translate")
async def translate_text(request: TranslateRequest):
    """Translate text to target language"""
    try:
        if request.target_language == "en":
            return {"translated_text": request.text}
        
        translated_text = await translator.translate(request.text, request.target_language)
        return {"translated_text": translated_text}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error translating text: {str(e)}")

@app.post("/tts")
async def text_to_speech(request: TTSRequest):
    """Convert text to speech and return audio file URL"""
    try:
        audio_filename = f"{uuid.uuid4()}.mp3"
        audio_path = f"audio/{audio_filename}"
        
        await tts.generate_audio(request.text, request.language, audio_path)
        
        return {"audio_url": f"http://localhost:8000/audio/{audio_filename}"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating audio: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "models_loaded": {
            "captioner": captioner.is_loaded(),
            "story_generator": story_generator.is_loaded(),
            "translator": translator.is_loaded(),
            "tts": tts.is_loaded()
        }
    }

    import uvicorn
    print("🚀 Starting AI Story Creator Backend...")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
