import { useState, useEffect } from 'react';
import { Sparkles, MapPin, Calendar, Brain, Zap, CheckCircle, Loader } from 'lucide-react';

interface AILoadingAnimationProps {
  streamedContent?: string;
}

const AILoadingAnimation: React.FC<AILoadingAnimationProps> = ({ streamedContent }) => {
  const [currentMessage, setCurrentMessage] = useState(0);
  const [progress, setProgress] = useState(0);
  const [currentStage, setCurrentStage] = useState(0);
  const [completedStages, setCompletedStages] = useState<number[]>([]);

  const stages = [
    { id: 1, icon: Brain, text: "Analyzing your preferences", detail: "Understanding your budget, dates, and interests" },
    { id: 2, icon: MapPin, text: "Finding attractions", detail: "Discovering must-visit places and hidden gems" },
    { id: 3, icon: Calendar, text: "Planning itinerary", detail: "Creating day-by-day schedule" },
    { id: 4, icon: Sparkles, text: "Adding accommodations", detail: "Finding the best places to stay" },
    { id: 5, icon: Zap, text: "Finalizing details", detail: "Adding meals, transport, and costs" }
  ];

  const loadingMessages = [
    { icon: Brain, text: "🤖 AI is analyzing your preferences..." },
    { icon: MapPin, text: "🗺️ Finding the best attractions..." },
    { icon: Calendar, text: "📅 Planning your perfect itinerary..." },
    { icon: Sparkles, text: "🏨 Searching for ideal accommodations..." },
    { icon: Zap, text: "🍽️ Discovering local cuisines..." },
    { icon: Sparkles, text: "✨ Adding hidden gems to your trip..." },
    { icon: Sparkles, text: "🎉 Crafting your perfect adventure..." }
  ];

  useEffect(() => {
    // Rotate messages every 2 seconds
    const messageInterval = setInterval(() => {
      setCurrentMessage((prev) => (prev + 1) % loadingMessages.length);
    }, 2000);

    // Progress bar simulation - more realistic, cap at 95%
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 95) return 95; // Stop at 95% until real completion
        if (prev >= 80) return prev + 0.5; // Slow down near end
        if (prev >= 60) return prev + 1.5;
        return prev + Math.random() * 5;
      });
    }, 500);

    // Stage progression
    const stageInterval = setInterval(() => {
      setCurrentStage((prev) => {
        const next = prev + 1;
        if (next < stages.length) {
          setCompletedStages((completed) => [...completed, prev]);
          return next;
        }
        return prev;
      });
    }, 2000);

    return () => {
      clearInterval(messageInterval);
      clearInterval(progressInterval);
      clearInterval(stageInterval);
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Update progress based on streaming content
  useEffect(() => {
    if (streamedContent && streamedContent.length > 0) {
      // More content = higher progress
      const contentProgress = Math.min(95, 20 + (streamedContent.length / 50));
      setProgress(contentProgress);
    }
  }, [streamedContent]);

  const Icon = loadingMessages[currentMessage].icon;

  return (
    <div className="fixed inset-0 bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700 z-50 flex items-center justify-center">
      <div className="max-w-md w-full mx-4">
        {/* AI Avatar Animation */}
        <div className="flex justify-center mb-8">
          <div className="relative">
            {/* Pulsing outer ring */}
            <div className="absolute inset-0 bg-white rounded-full opacity-20 animate-ping"></div>
            <div className="absolute inset-0 bg-white rounded-full opacity-30 animate-pulse"></div>
            
            {/* Main AI avatar */}
            <div className="relative bg-white rounded-full p-8 shadow-2xl">
              <Icon className="h-16 w-16 text-blue-600 animate-bounce" />
            </div>
            
            {/* Sparkles */}
            <Sparkles className="absolute -top-2 -right-2 h-8 w-8 text-yellow-300 animate-spin" />
            <Sparkles className="absolute -bottom-2 -left-2 h-6 w-6 text-pink-300 animate-pulse" />
          </div>
        </div>

        {/* Loading message */}
        <div className="text-center mb-8">
          <h2 className="text-white text-2xl font-bold mb-4 animate-fade-in">
            Planning Your Dream Trip
          </h2>
          <p className="text-white text-lg opacity-90 animate-slide-up">
            {loadingMessages[currentMessage].text}
          </p>
        </div>

        {/* Progress Stages */}
        <div className="mb-6">
          <div className="space-y-3">
            {stages.map((stage, idx) => {
              const isCompleted = completedStages.includes(idx);
              const isCurrent = currentStage === idx;
              const StageIcon = stage.icon;
              
              return (
                <div 
                  key={stage.id} 
                  className={`flex items-start space-x-3 p-3 rounded-lg transition-all duration-500 ${
                    isCompleted ? 'bg-green-500/20 border border-green-400/50' : 
                    isCurrent ? 'bg-white/20 border border-white/50 scale-105' : 
                    'bg-white/5 border border-white/10'
                  }`}
                >
                  <div className={`flex-shrink-0 mt-0.5 ${
                    isCompleted ? 'text-green-300' : 
                    isCurrent ? 'text-white animate-pulse' : 
                    'text-white/40'
                  }`}>
                    {isCompleted ? (
                      <CheckCircle className="h-5 w-5" />
                    ) : isCurrent ? (
                      <Loader className="h-5 w-5 animate-spin" />
                    ) : (
                      <StageIcon className="h-5 w-5" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className={`font-semibold text-sm ${
                      isCompleted ? 'text-green-200' : 
                      isCurrent ? 'text-white' : 
                      'text-white/40'
                    }`}>
                      {stage.text}
                    </div>
                    <div className={`text-xs mt-0.5 ${
                      isCompleted ? 'text-green-300/70' : 
                      isCurrent ? 'text-white/70' : 
                      'text-white/30'
                    }`}>
                      {stage.detail}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Progress bar */}
        <div className="mb-6">
          <div className="bg-white/20 rounded-full h-3 overflow-hidden backdrop-blur-sm">
            <div 
              className="bg-gradient-to-r from-yellow-400 via-pink-500 to-purple-500 h-full rounded-full transition-all duration-500 ease-out"
              style={{ width: `${Math.min(progress, 100)}%` }}
            >
              <div className="h-full w-full bg-white/30 animate-shimmer"></div>
            </div>
          </div>
          <div className="text-white text-sm text-center mt-2 opacity-75">
            {Math.round(progress)}% complete
          </div>
        </div>

        {/* Streamed Content Display */}
        {streamedContent && streamedContent.length > 0 ? (
          <div className="bg-white/10 backdrop-blur-md rounded-lg p-4 border border-white/20">
            <div className="text-white/60 text-xs mb-2 flex items-center space-x-2">
              <Sparkles className="h-3 w-3 animate-pulse" />
              <span>Live Preview - Generating...</span>
            </div>
            <div className="max-h-48 overflow-y-auto scrollbar-thin scrollbar-thumb-white/20">
              <p className="text-white text-sm text-left opacity-90 whitespace-pre-wrap leading-relaxed">
                {streamedContent}
              </p>
            </div>
          </div>
        ) : (
          <div className="bg-gradient-to-r from-white/10 to-white/5 backdrop-blur-md rounded-lg p-4 border border-white/20">
            <p className="text-white text-sm text-center opacity-80">
              💡 <span className="font-semibold">Did you know?</span> Our AI considers over 100 factors to create your perfect itinerary!
            </p>
          </div>
        )}

        {/* Estimated time */}
        <div className="text-center mt-4">
          <p className="text-white/60 text-sm">
            This usually takes 5-10 seconds...
          </p>
          <p className="text-white/80 text-xs mt-2 font-semibold">
            ⚡ Powered by Gemini 2.5 Flash
          </p>
        </div>
      </div>

      <style>{`
        @keyframes fade-in {
          from {
            opacity: 0;
            transform: translateY(-10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes slide-up {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes shimmer {
          0% {
            transform: translateX(-100%);
          }
          100% {
            transform: translateX(100%);
          }
        }

        .animate-fade-in {
          animation: fade-in 0.5s ease-out;
        }

        .animate-slide-up {
          animation: slide-up 0.5s ease-out;
        }

        .animate-shimmer {
          animation: shimmer 2s infinite;
        }
      `}</style>
    </div>
  );
};

export default AILoadingAnimation;
