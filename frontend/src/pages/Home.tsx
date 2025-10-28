import React, { useState, useRef } from 'react';
import axios from 'axios';
import { Sparkles, Brain, Mic, Image, Type, Play, Square } from 'lucide-react';
import toast from 'react-hot-toast';

import ImageUploader from '../components/ImageUploader';
import LanguageSelector from '../components/LanguageSelector';
import AgeCategorySelector from '../components/AgeCategorySelector';
import StoryDisplay from '../components/StoryDisplay';
import AudioPlayer from '../components/AudioPlayer';

const API_BASE_URL = 'http://localhost:8000';

interface StoryResult {
    story: string;
    caption: string;
    audio_url: string;
}

type InputMethod = 'image' | 'text' | 'voice';

const Home: React.FC = () => {
    const [activeTab, setActiveTab] = useState<InputMethod>('image');
    const [selectedImage, setSelectedImage] = useState<File | null>(null);
    const [textPrompt, setTextPrompt] = useState('');
    const [selectedLanguage, setSelectedLanguage] = useState('en');
    const [selectedAgeCategory, setSelectedAgeCategory] = useState('5-12');
    const [isGenerating, setIsGenerating] = useState(false);
    const [currentStep, setCurrentStep] = useState('');
    const [storyResult, setStoryResult] = useState<StoryResult | null>(null);

    // Voice recording states
    const [isRecording, setIsRecording] = useState(false);
    const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
    const [recordingTime, setRecordingTime] = useState(0);
    const mediaRecorderRef = useRef<MediaRecorder | null>(null);
    const timerRef = useRef<number | null>(null);

    const startRecording = async () => {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const mediaRecorder = new MediaRecorder(stream);
            mediaRecorderRef.current = mediaRecorder;

            const chunks: BlobPart[] = [];
            mediaRecorder.ondataavailable = (event) => {
                chunks.push(event.data);
            };

            mediaRecorder.onstop = () => {
                const blob = new Blob(chunks, { type: 'audio/webm' });
                setAudioBlob(blob);
                stream.getTracks().forEach(track => track.stop());
            };

            mediaRecorder.start();
            setIsRecording(true);
            setRecordingTime(0);

            // Start timer
            timerRef.current = window.setInterval(() => {
                setRecordingTime(prev => prev + 1);
            }, 1000);

            toast.success('Recording started!');
        } catch (error) {
            toast.error('Could not access microphone');
            console.error('Error accessing microphone:', error);
        }
    };

    const stopRecording = () => {
        if (mediaRecorderRef.current && isRecording) {
            mediaRecorderRef.current.stop();
            setIsRecording(false);

            if (timerRef.current) {
                clearInterval(timerRef.current);
            }

            toast.success('Recording stopped!');
        }
    };

    const generateStory = async () => {
        // Validate input based on active tab
        if (activeTab === 'image' && !selectedImage) {
            toast.error('Please upload an image first');
            return;
        }
        if (activeTab === 'text' && !textPrompt.trim()) {
            toast.error('Please enter some text first');
            return;
        }
        if (activeTab === 'voice' && !audioBlob) {
            toast.error('Please record some audio first');
            return;
        }

        setIsGenerating(true);
        setStoryResult(null);

        try {
            let caption = '';
            let story = '';

            if (activeTab === 'image') {
                // Use two-stage architecture: Image → BLIP → Gemini
                setCurrentStep('Stage 1: BLIP analyzing image and generating base story...');
                
                const imageFormData = new FormData();
                imageFormData.append('image', selectedImage!);
                imageFormData.append('language', selectedLanguage);
                imageFormData.append('age_category', selectedAgeCategory);

                const storyResponse = await axios.post(
                    `${API_BASE_URL}/story-from-image`,
                    imageFormData,
                    {
                        headers: { 'Content-Type': 'multipart/form-data' },
                    }
                );

                story = storyResponse.data.story;
                caption = "Generated from image"; // Placeholder caption
                toast.success('Story generated using BLIP + Gemini!');
                
            } else if (activeTab === 'text') {
                // Use text prompt directly as caption
                caption = textPrompt;
                setCurrentStep('Processing text input...');
                toast.success('Text input processed!');
                
                // Generate story from text caption
                setCurrentStep('Creating story from text...');
                const storyResponse = await axios.post(`${API_BASE_URL}/story`, {
                    caption,
                    language: selectedLanguage,
                    age_category: selectedAgeCategory,
                });
                story = storyResponse.data.story;
                toast.success('Story generated!');
                
            } else if (activeTab === 'voice') {
                // Step 1: Convert audio to text
                setCurrentStep('Converting speech to text...');
                const speechFormData = new FormData();
                speechFormData.append('audio', audioBlob!, 'recording.webm');

                const speechResponse = await axios.post(
                    `${API_BASE_URL}/speech-to-text`,
                    speechFormData,
                    {
                        headers: { 'Content-Type': 'multipart/form-data' },
                    }
                );

                caption = speechResponse.data.transcription;
                toast.success('Speech converted to text!');
                
                // Generate story from voice caption
                setCurrentStep('Creating story from speech...');
                const storyResponse = await axios.post(`${API_BASE_URL}/story`, {
                    caption,
                    language: selectedLanguage,
                    age_category: selectedAgeCategory,
                });
                story = storyResponse.data.story;
                toast.success('Story generated!');
            }
            
            // Check if story was generated successfully
            if (!story || story.trim() === '') {
                throw new Error('Story generation failed. The AI did not return a valid story.');
            }

            // Skip translation step since story is already in target language
            // The two-stage process (BLIP → Gemini) or Gemini directly handles language

            // Step 4: Generate audio
            setCurrentStep('Generating audio narration...');
            
            // Validate story before TTS
            if (!story || typeof story !== 'string') {
                throw new Error('Cannot generate audio: Invalid story content');
            }
            
            const ttsResponse = await axios.post(`${API_BASE_URL}/tts`, {
                text: story,
                language: selectedLanguage,
            });

            const audioUrl = ttsResponse.data.audio_url;
            toast.success('Audio generated successfully!');

            setStoryResult({
                story,
                caption,
                audio_url: audioUrl,
            });

        } catch (error: any) {
            console.error('Error generating story:', error);
            
            // Handle error message properly
            let errorMessage = 'Failed to generate story. Please try again.';
            
            if (error.response?.data?.detail) {
                const detail = error.response.data.detail;
                // If detail is an array of validation errors
                if (Array.isArray(detail)) {
                    errorMessage = detail.map((err: any) => err.msg || JSON.stringify(err)).join(', ');
                } 
                // If detail is an object
                else if (typeof detail === 'object') {
                    errorMessage = detail.msg || JSON.stringify(detail);
                } 
                // If detail is a string
                else {
                    errorMessage = String(detail);
                }
            } else if (error.message) {
                errorMessage = error.message;
            }
            
            toast.error(errorMessage);
        } finally {
            setIsGenerating(false);
            setCurrentStep('');
        }
    };



    const resetAll = () => {
        setSelectedImage(null);
        setTextPrompt('');
        setAudioBlob(null);
        setStoryResult(null);
        setCurrentStep('');
        setRecordingTime(0);
    };

    const formatTime = (seconds: number) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    return (
        <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
            <div className="container mx-auto px-4 py-8">
                {/* Header */}
                <div className="text-center mb-12">
                    <div className="flex items-center justify-center gap-3 mb-6">
                        <div className="p-3 bg-gradient-to-r from-purple-500 to-pink-500 rounded-2xl">
                            <Sparkles className="h-8 w-8 text-white" />
                        </div>
                        <h1 className="text-5xl font-bold bg-gradient-to-r from-white to-purple-200 bg-clip-text text-transparent">
                            AI Story Creator
                        </h1>
                    </div>
                    <p className="text-xl text-purple-200 max-w-2xl mx-auto">
                        Create magical stories from images, text, or voice in multiple languages
                    </p>
                </div>

                {/* Input Method Tabs */}
                <div className="max-w-4xl mx-auto mb-8">
                    <div className="flex justify-center mb-6">
                        <div className="bg-white/10 backdrop-blur-lg rounded-xl p-2 flex gap-2">
                            <button
                                onClick={() => setActiveTab('image')}
                                className={`flex items-center gap-2 px-6 py-3 rounded-lg transition-all ${activeTab === 'image'
                                    ? 'bg-purple-500 text-white shadow-lg'
                                    : 'text-purple-200 hover:bg-white/10'
                                    }`}
                            >
                                <Image className="h-5 w-5" />
                                Image
                            </button>
                            <button
                                onClick={() => setActiveTab('text')}
                                className={`flex items-center gap-2 px-6 py-3 rounded-lg transition-all ${activeTab === 'text'
                                    ? 'bg-purple-500 text-white shadow-lg'
                                    : 'text-purple-200 hover:bg-white/10'
                                    }`}
                            >
                                <Type className="h-5 w-5" />
                                Text
                            </button>
                            <button
                                onClick={() => setActiveTab('voice')}
                                className={`flex items-center gap-2 px-6 py-3 rounded-lg transition-all ${activeTab === 'voice'
                                    ? 'bg-purple-500 text-white shadow-lg'
                                    : 'text-purple-200 hover:bg-white/10'
                                    }`}
                            >
                                <Mic className="h-5 w-5" />
                                Voice
                            </button>
                        </div>
                    </div>

                    {/* Input Content */}
                    <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 shadow-2xl">
                        {activeTab === 'image' && (
                            <div>
                                <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                                    <Image className="h-6 w-6" />
                                    Upload an Image
                                </h3>
                                <ImageUploader
                                    selectedImage={selectedImage}
                                    onImageSelect={setSelectedImage}
                                    isLoading={isGenerating}
                                />
                            </div>
                        )}

                        {activeTab === 'text' && (
                            <div>
                                <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                                    <Type className="h-6 w-6" />
                                    Enter Your Story Prompt
                                </h3>
                                <textarea
                                    value={textPrompt}
                                    onChange={(e) => setTextPrompt(e.target.value)}
                                    placeholder="Describe what kind of story you'd like to create..."
                                    className="w-full h-32 p-4 bg-white/20 backdrop-blur-lg rounded-xl text-white placeholder-purple-200 border border-purple-300/30 focus:border-purple-400 focus:outline-none resize-none"
                                />
                            </div>
                        )}

                        {activeTab === 'voice' && (
                            <div>
                                <h3 className="text-xl font-semibold text-white mb-4 flex items-center gap-2">
                                    <Mic className="h-6 w-6" />
                                    Record Your Voice
                                </h3>
                                <div className="space-y-4">
                                    <div className="flex items-center justify-center gap-4">
                                        <button
                                            onClick={isRecording ? stopRecording : startRecording}
                                            className={`flex items-center gap-2 px-6 py-3 rounded-xl font-semibold transition-all ${isRecording
                                                ? 'bg-red-500 hover:bg-red-600 text-white'
                                                : 'bg-purple-500 hover:bg-purple-600 text-white'
                                                }`}
                                        >
                                            {isRecording ? (
                                                <>
                                                    <Square className="h-5 w-5" />
                                                    Stop Recording
                                                </>
                                            ) : (
                                                <>
                                                    <Mic className="h-5 w-5" />
                                                    Start Recording
                                                </>
                                            )}
                                        </button>
                                        {isRecording && (
                                            <div className="text-purple-200 font-mono">
                                                {formatTime(recordingTime)}
                                            </div>
                                        )}
                                    </div>
                                    {audioBlob && (
                                        <div className="text-center">
                                            <div className="text-green-400 mb-2">✓ Recording completed</div>
                                            <audio
                                                controls
                                                src={URL.createObjectURL(audioBlob)}
                                                className="mx-auto"
                                            />
                                        </div>
                                    )}
                                </div>
                            </div>
                        )}
                    </div>
                </div>

                {/* Language & Age Category Selectors */}
                <div className="max-w-4xl mx-auto mb-8 space-y-6">
                    <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6">
                        <LanguageSelector
                            selectedLanguage={selectedLanguage}
                            onLanguageChange={setSelectedLanguage}
                        />
                    </div>
                    <div className="bg-white/10 backdrop-blur-lg rounded-2xl p-6">
                        <AgeCategorySelector
                            selectedCategory={selectedAgeCategory}
                            onChange={setSelectedAgeCategory}
                        />
                    </div>
                </div>

                {/* Generate Button */}
                <div className="max-w-4xl mx-auto mb-8">
                    <div className="flex gap-4 justify-center">
                        <button
                            onClick={generateStory}
                            disabled={isGenerating}
                            className="flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 text-white font-bold rounded-2xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
                        >
                            {isGenerating ? (
                                <>
                                    <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
                                    {currentStep || 'Generating...'}
                                </>
                            ) : (
                                <>
                                    <Brain className="h-6 w-6" />
                                    Generate Story
                                </>
                            )}
                        </button>
                        {(selectedImage || textPrompt || audioBlob || storyResult) && (
                            <button
                                onClick={resetAll}
                                className="px-6 py-4 bg-white/20 hover:bg-white/30 text-white font-semibold rounded-2xl backdrop-blur-lg transition-all"
                            >
                                Reset All
                            </button>
                        )}
                    </div>
                </div>

                {/* Story Result */}
                {storyResult && (
                    <div className="max-w-4xl mx-auto space-y-6">
                        {/* Story Text */}
                        <StoryDisplay
                            story={storyResult.story}
                            caption={storyResult.caption}
                            language={selectedLanguage}
                            isLoading={isGenerating}
                        />

                        {/* Audio Player */}
                        <AudioPlayer
                            audioUrl={storyResult.audio_url}
                            isLoading={isGenerating}
                            storyText={storyResult.story}
                        />
                    </div>
                )}
            </div>
        </div>
    );
};

export default Home;
