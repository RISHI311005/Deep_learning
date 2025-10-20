# AI Story Creator

A full-stack AI-powered application that generates captivating stories with audio narration from uploaded images, supporting multiple Indian languages.

## 🎯 Features

- **Image to Story**: Upload any image and get an AI-generated story
- **Multi-language Support**: Generate stories in Hindi, Tamil, Telugu, Malayalam, Bengali, and more
- **Audio Narration**: Listen to your stories with AI-generated voice narration
- **Modern UI**: Beautiful, responsive interface with glassmorphism design
- **Real-time Processing**: See the AI working through each step

## 🛠️ Tech Stack

### Frontend
- **React 18** with TypeScript
- **TailwindCSS** for styling
- **Vite** for fast development
- **Lucide React** for icons
- **React Hot Toast** for notifications

### Backend
- **FastAPI** for high-performance API
- **BLIP** for image captioning
- **Falcon-1B** for story generation
- **Google Translate** for multi-language support
- **Google TTS** for audio generation
- **PyTorch** with DirectML for AMD GPU support

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ 
- Node.js 16+
- 16GB RAM (recommended)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the FastAPI server**
   ```bash
   uvicorn main:app --reload
   ```
   
   The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies**
   ```bash
   npm install
   ```

3. **Start the development server**
   ```bash
   npm run dev
   ```
   
   The frontend will be available at `http://localhost:5173`

## 🎮 How to Use

1. **Upload an Image**: Drag and drop or click to select any JPG/PNG image
2. **Select Language**: Choose from English or any Indian regional language
3. **Generate Story**: Click the "Generate Story & Audio" button
4. **Enjoy**: Read the generated story and listen to the audio narration

## 🧠 AI Pipeline

1. **Image Analysis**: BLIP model analyzes the uploaded image and generates a descriptive caption
2. **Story Generation**: Falcon-1B creates an engaging story based on the image caption
3. **Translation**: Google Translate converts the story to the selected language (if not English)
4. **Audio Generation**: Google TTS creates an audio narration of the final story

## 📁 Project Structure

```
ai-story-creator/
├── frontend/                 # React + TypeScript frontend
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   │   ├── ImageUploader.tsx
│   │   │   ├── LanguageSelector.tsx
│   │   │   ├── StoryDisplay.tsx
│   │   │   └── AudioPlayer.tsx
│   │   ├── pages/
│   │   │   └── Home.tsx     # Main application page
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── tailwind.config.js
└── backend/                 # Python FastAPI backend
    ├── main.py             # FastAPI application
    ├── image_caption.py    # BLIP image captioning
    ├── story_gen.py        # Falcon story generation
    ├── translate.py        # Google Translate integration
    ├── tts.py             # Google TTS integration
    ├── requirements.txt
    └── models/            # Cached AI models
```

## ⚡ Performance Optimization

- **Model Caching**: AI models are cached locally to avoid reloading
- **AMD GPU Support**: Uses torch-directml for AMD Radeon graphics acceleration
- **Async Processing**: All AI operations run asynchronously for better performance
- **Fallback Systems**: Template-based fallbacks ensure the app works even if models fail

## 🌐 API Endpoints

- `POST /caption` - Generate image caption
- `POST /story` - Generate story from caption  
- `POST /translate` - Translate text to target language
- `POST /tts` - Generate audio from text
- `GET /health` - Check system status

## 🎨 UI Features

- **Glassmorphism Design**: Modern, translucent card-based interface
- **Responsive Layout**: Works perfectly on desktop and mobile
- **Real-time Progress**: Visual feedback for each processing step
- **Download Options**: Save both story text and audio files
- **Copy to Clipboard**: Easy sharing of generated stories

## 🔧 Troubleshooting

### Common Issues

1. **Models not loading**: Ensure you have enough RAM (16GB recommended)
2. **Slow generation**: First run downloads models, subsequent runs are faster
3. **Audio not playing**: Check if the backend is running on port 8000

### AMD GPU Optimization

If you have an AMD GPU, the app will automatically use DirectML for acceleration. Make sure you have the latest AMD drivers installed.

## 📱 Mobile Support

The application is fully responsive and works on mobile devices, though image upload and processing work best on desktop/laptop devices.

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📄 License

This project is open source and available under the MIT License.