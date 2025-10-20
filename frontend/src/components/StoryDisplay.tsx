import React from 'react';
import { BookOpen, Copy, Download } from 'lucide-react';
import toast from 'react-hot-toast';

interface StoryDisplayProps {
    story: string;
    caption: string;
    language: string;
    isLoading: boolean;
}

const StoryDisplay: React.FC<StoryDisplayProps> = ({
    story,
    caption,
    language,
    isLoading,
}) => {
    const copyToClipboard = () => {
        navigator.clipboard.writeText(story);
        toast.success('Story copied to clipboard!');
    };

    const downloadAsText = () => {
        const element = document.createElement('a');
        const file = new Blob([`Caption: ${caption}\n\nStory:\n${story}`], {
            type: 'text/plain'
        });
        element.href = URL.createObjectURL(file);
        element.download = `ai-story-${Date.now()}.txt`;
        document.body.appendChild(element);
        element.click();
        document.body.removeChild(element);
        toast.success('Story downloaded!');
    };

    if (isLoading) {
        return (
            <div className="glass-card rounded-lg p-6">
                <div className="flex items-center space-x-3 mb-4">
                    <BookOpen className="w-6 h-6 text-blue-500 animate-pulse" />
                    <h3 className="text-lg font-semibold text-gray-800">
                        Generating Story...
                    </h3>
                </div>

                <div className="space-y-3">
                    <div className="h-4 bg-gray-200 rounded animate-pulse"></div>
                    <div className="h-4 bg-gray-200 rounded animate-pulse w-5/6"></div>
                    <div className="h-4 bg-gray-200 rounded animate-pulse w-4/6"></div>
                    <div className="h-4 bg-gray-200 rounded animate-pulse w-3/6"></div>
                </div>

                <div className="mt-6 flex items-center justify-center">
                    <div className="flex space-x-2">
                        <div className="w-3 h-3 bg-blue-500 rounded-full animate-bounce"></div>
                        <div className="w-3 h-3 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                        <div className="w-3 h-3 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                </div>
            </div>
        );
    }

    if (!story) {
        return (
            <div className="glass-card rounded-lg p-6 text-center">
                <BookOpen className="w-12 h-12 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-500">
                    Upload an image and select a language to generate your story
                </p>
            </div>
        );
    }

    return (
        <div className="glass-card rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <BookOpen className="w-6 h-6 text-blue-500" />
                    <h3 className="text-lg font-semibold text-gray-800">
                        Generated Story
                    </h3>
                </div>

                <div className="flex space-x-2">
                    <button
                        onClick={copyToClipboard}
                        className="p-2 text-gray-500 hover:text-blue-500 transition-colors rounded-lg hover:bg-blue-50"
                        title="Copy to clipboard"
                    >
                        <Copy className="w-4 h-4" />
                    </button>
                    <button
                        onClick={downloadAsText}
                        className="p-2 text-gray-500 hover:text-green-500 transition-colors rounded-lg hover:bg-green-50"
                        title="Download as text"
                    >
                        <Download className="w-4 h-4" />
                    </button>
                </div>
            </div>

            {caption && (
                <div className="mb-4 p-3 bg-blue-50 rounded-lg border-l-4 border-blue-400">
                    <p className="text-sm font-medium text-blue-800 mb-1">Image Caption:</p>
                    <p className="text-sm text-blue-700">{caption}</p>
                </div>
            )}

            <div className="prose max-w-none">
                <div className="bg-white/50 rounded-lg p-4 border border-gray-100">
                    <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">
                        {story}
                    </p>
                </div>
            </div>

            <div className="mt-4 flex items-center justify-between text-xs text-gray-500">
                <span>Language: {language.toUpperCase()}</span>
                <span>Generated at {new Date().toLocaleTimeString()}</span>
            </div>
        </div>
    );
};

export default StoryDisplay;