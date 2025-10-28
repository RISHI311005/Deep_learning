import React from 'react';
import { Users } from 'lucide-react';

interface AgeCategorySelectorProps {
    selectedCategory: string;
    onChange: (category: string) => void;
}

const AgeCategorySelector: React.FC<AgeCategorySelectorProps> = ({ selectedCategory, onChange }) => {
    const categories = [
        { value: '5-12', label: '5-12 Years', description: 'Simple & Playful' },
        { value: '13-18', label: '13-18 Years', description: 'Inspiring & Thoughtful' },
        { value: '18+', label: '18+ Years', description: 'Mature & Reflective' },
    ];

    return (
        <div className="mb-6">
            <label className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-3">
                <Users className="w-4 h-4" />
                Age Category
            </label>
            <div className="grid grid-cols-3 gap-3">
                {categories.map((category) => (
                    <button
                        key={category.value}
                        onClick={() => onChange(category.value)}
                        className={`p-4 rounded-lg border-2 transition-all ${
                            selectedCategory === category.value
                                ? 'border-purple-500 bg-purple-50 shadow-md'
                                : 'border-gray-200 hover:border-purple-300'
                        }`}
                    >
                        <div className="text-sm font-semibold text-gray-800">
                            {category.label}
                        </div>
                        <div className="text-xs text-gray-500 mt-1">
                            {category.description}
                        </div>
                    </button>
                ))}
            </div>
        </div>
    );
};

export default AgeCategorySelector;
