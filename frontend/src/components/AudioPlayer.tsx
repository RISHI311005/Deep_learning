import React, { useState, useRef, useEffect } from 'react';
import { Play, Pause, Volume2, Download, RotateCcw } from 'lucide-react';
import toast from 'react-hot-toast';

interface AudioPlayerProps {
    audioUrl: string | null;
    isLoading: boolean;
    storyText: string;
}

const AudioPlayer: React.FC<AudioPlayerProps> = ({
    audioUrl,
    isLoading,
    storyText,
}) => {
    const [isPlaying, setIsPlaying] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [duration, setDuration] = useState(0);
    const [volume, setVolume] = useState(1);
    const audioRef = useRef<HTMLAudioElement>(null);

    useEffect(() => {
        const audio = audioRef.current;
        if (!audio) return;

        const setAudioData = () => {
            setDuration(audio.duration);
            setCurrentTime(audio.currentTime);
        };

        const setAudioTime = () => setCurrentTime(audio.currentTime);

        audio.addEventListener('loadeddata', setAudioData);
        audio.addEventListener('timeupdate', setAudioTime);

        return () => {
            audio.removeEventListener('loadeddata', setAudioData);
            audio.removeEventListener('timeupdate', setAudioTime);
        };
    }, [audioUrl]);

    const togglePlayPause = () => {
        const audio = audioRef.current;
        if (!audio) return;

        if (isPlaying) {
            audio.pause();
        } else {
            audio.play();
        }
        setIsPlaying(!isPlaying);
    };

    const handleSeek = (e: React.ChangeEvent<HTMLInputElement>) => {
        const audio = audioRef.current;
        if (!audio) return;

        const newTime = parseFloat(e.target.value);
        audio.currentTime = newTime;
        setCurrentTime(newTime);
    };

    const handleVolumeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const audio = audioRef.current;
        if (!audio) return;

        const newVolume = parseFloat(e.target.value);
        audio.volume = newVolume;
        setVolume(newVolume);
    };

    const resetAudio = () => {
        const audio = audioRef.current;
        if (!audio) return;

        audio.currentTime = 0;
        setCurrentTime(0);
        setIsPlaying(false);
        audio.pause();
    };

    const downloadAudio = () => {
        if (!audioUrl) return;

        const link = document.createElement('a');
        link.href = audioUrl;
        link.download = `ai-story-narration-${Date.now()}.mp3`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        toast.success('Audio downloaded!');
    };

    const formatTime = (time: number) => {
        const minutes = Math.floor(time / 60);
        const seconds = Math.floor(time % 60);
        return `${minutes}:${seconds.toString().padStart(2, '0')}`;
    };

    if (isLoading) {
        return (
            <div className="glass-card rounded-lg p-6">
                <div className="flex items-center space-x-3 mb-4">
                    <Volume2 className="w-6 h-6 text-green-500 animate-pulse" />
                    <h3 className="text-lg font-semibold text-gray-800">
                        Generating Audio...
                    </h3>
                </div>

                <div className="space-y-4">
                    <div className="flex items-center space-x-4">
                        <div className="w-12 h-12 bg-gray-200 rounded-full animate-pulse"></div>
                        <div className="flex-1">
                            <div className="h-2 bg-gray-200 rounded animate-pulse"></div>
                            <div className="h-3 bg-gray-200 rounded animate-pulse w-1/3 mt-2"></div>
                        </div>
                    </div>
                </div>

                <div className="mt-6 flex items-center justify-center">
                    <div className="flex space-x-2">
                        <div className="w-2 h-8 bg-green-500 rounded animate-pulse"></div>
                        <div className="w-2 h-6 bg-green-500 rounded animate-pulse" style={{ animationDelay: '0.1s' }}></div>
                        <div className="w-2 h-10 bg-green-500 rounded animate-pulse" style={{ animationDelay: '0.2s' }}></div>
                        <div className="w-2 h-4 bg-green-500 rounded animate-pulse" style={{ animationDelay: '0.3s' }}></div>
                    </div>
                </div>
            </div>
        );
    }

    if (!audioUrl) {
        return (
            <div className="glass-card rounded-lg p-6 text-center">
                <Volume2 className="w-12 h-12 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-500">
                    Audio narration will appear here once the story is generated
                </p>
            </div>
        );
    }

    return (
        <div className="glass-card rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <Volume2 className="w-6 h-6 text-green-500" />
                    <h3 className="text-lg font-semibold text-gray-800">
                        Audio Narration
                    </h3>
                </div>

                <div className="flex space-x-2">
                    <button
                        onClick={resetAudio}
                        className="p-2 text-gray-500 hover:text-blue-500 transition-colors rounded-lg hover:bg-blue-50"
                        title="Reset audio"
                    >
                        <RotateCcw className="w-4 h-4" />
                    </button>
                    <button
                        onClick={downloadAudio}
                        className="p-2 text-gray-500 hover:text-green-500 transition-colors rounded-lg hover:bg-green-50"
                        title="Download audio"
                    >
                        <Download className="w-4 h-4" />
                    </button>
                </div>
            </div>

            <audio
                ref={audioRef}
                src={audioUrl}
                onEnded={() => setIsPlaying(false)}
                onPlay={() => setIsPlaying(true)}
                onPause={() => setIsPlaying(false)}
            />

            <div className="space-y-4">
                {/* Play/Pause Button */}
                <div className="flex items-center justify-center">
                    <button
                        onClick={togglePlayPause}
                        className="w-16 h-16 bg-gradient-to-r from-green-500 to-emerald-500 hover:from-green-600 hover:to-emerald-600 text-white rounded-full flex items-center justify-center transition-all duration-200 shadow-lg hover:shadow-xl"
                    >
                        {isPlaying ? (
                            <Pause className="w-8 h-8" />
                        ) : (
                            <Play className="w-8 h-8 ml-1" />
                        )}
                    </button>
                </div>

                {/* Progress Bar */}
                <div className="space-y-2">
                    <input
                        type="range"
                        min={0}
                        max={duration || 0}
                        value={currentTime}
                        onChange={handleSeek}
                        className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                        style={{
                            background: `linear-gradient(to right, #10b981 0%, #10b981 ${(currentTime / duration) * 100
                                }%, #e5e7eb ${(currentTime / duration) * 100}%, #e5e7eb 100%)`
                        }}
                    />
                    <div className="flex justify-between text-xs text-gray-500">
                        <span>{formatTime(currentTime)}</span>
                        <span>{formatTime(duration)}</span>
                    </div>
                </div>

                {/* Volume Control */}
                <div className="flex items-center space-x-3">
                    <Volume2 className="w-4 h-4 text-gray-500" />
                    <input
                        type="range"
                        min={0}
                        max={1}
                        step={0.1}
                        value={volume}
                        onChange={handleVolumeChange}
                        className="flex-1 h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
                    />
                    <span className="text-xs text-gray-500 w-8">
                        {Math.round(volume * 100)}%
                    </span>
                </div>
            </div>

            {storyText && (
                <div className="mt-4 p-3 bg-green-50 rounded-lg border-l-4 border-green-400">
                    <p className="text-xs text-green-700">
                        🎵 Audio narration ready for: "{storyText.substring(0, 50)}..."
                    </p>
                </div>
            )}
        </div>
    );
};

export default AudioPlayer;