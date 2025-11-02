import { useState } from 'react';
import toast from 'react-hot-toast';
import { Sparkles, Zap, Send, Lightbulb, Copy, Download } from 'lucide-react';
import api from '../lib/api';
import AILoadingAnimation from '../components/AILoadingAnimation';

const PlanTripPagePrompt = () => {
  const [prompt, setPrompt] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [response, setResponse] = useState('');
  const [retryCount, setRetryCount] = useState(0);
  const MAX_RETRIES = 2;

  const examplePrompts = [
    "Plan a 5-day adventure trip to Leh with a budget of ₹50,000 for 2 travelers focusing on trekking and monasteries",
    "Create a romantic 3-day getaway to Goa for a couple with ₹30,000, including beach activities and fine dining",
    "Design a family-friendly 7-day trip to Kerala with ₹80,000 for 4 people, covering backwaters, wildlife, and culture",
    "Organize a budget backpacking trip to Himachal for 5 days with ₹25,000, including adventure sports and camping"
  ];

  const handleExampleClick = (example: string) => {
    setPrompt(example);
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(response);
    toast.success('Response copied to clipboard!');
  };

  const downloadResponse = () => {
    const blob = new Blob([response], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'trip-plan.txt';
    a.click();
    URL.revokeObjectURL(url);
    toast.success('Response downloaded!');
  };

  const generateTrip = async (userPrompt: string, isRetry: boolean = false) => {
    if (!userPrompt.trim()) {
      toast.error('Please enter a trip description');
      return;
    }

    if (!isRetry) {
      setRetryCount(0);
      setResponse(''); // Clear previous response
    }

    setIsGenerating(true);

    try {
      // Send prompt directly to reasoning engine
      const result = await api.post('/api/v1/reasoning/query', {
        prompt: userPrompt
      });

      const aiResponse = result.data.response;
      
      if (aiResponse) {
        toast.success('🎉 Response generated successfully!');
        setResponse(aiResponse);
        setRetryCount(0);
        setIsGenerating(false);
      } else {
        throw new Error('No response from AI');
      }
    } catch (error: any) {
      console.error('Error generating response:', error);

      if (retryCount < MAX_RETRIES && error.response?.status >= 500) {
        setRetryCount(prev => prev + 1);
        toast.error(`Server error. Retrying... (${retryCount + 1}/${MAX_RETRIES})`);
        setTimeout(() => generateTrip(userPrompt, true), 2000);
      } else {
        let errorMsg = 'Failed to generate response. Please try again.';
        
        if (error.response?.status === 503) {
          errorMsg = 'AI service is temporarily unavailable. Please try again in a moment.';
        } else if (error.response?.status === 400) {
          errorMsg = 'Invalid request. Please provide more details about your trip.';
        } else if (error.message) {
          errorMsg = error.message;
        }
        
        toast.error(errorMsg);
        setIsGenerating(false);
        setRetryCount(0);
      }
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    generateTrip(prompt, false);
  };

  if (isGenerating) {
    return <AILoadingAnimation />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Modern Hero Section */}
      <div className="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 text-white py-20">
        <div className="container mx-auto px-4">
          <div className="max-w-4xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm text-white px-4 py-2 rounded-full border border-white/30 mb-6">
              <Zap className="h-4 w-4" />
              <span className="text-sm font-medium">Powered by Vertex AI Reasoning Engine</span>
            </div>
            
            <h1 className="text-6xl font-bold mb-6">
              Describe Your Dream Trip
            </h1>
            <p className="text-2xl text-blue-100 mb-8 max-w-3xl mx-auto">
              Tell us where you want to go, what you want to do, and how much you want to spend.
              Our AI will create the perfect itinerary for you.
            </p>
            
            <div className="flex items-center justify-center gap-8 text-sm">
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-yellow-300 animate-pulse" />
                <span>Natural Language</span>
              </div>
              <div className="flex items-center gap-2">
                <Zap className="h-5 w-5 text-green-300" />
                <span>Instant Generation</span>
              </div>
              <div className="flex items-center gap-2">
                <Lightbulb className="h-5 w-5 text-pink-300" />
                <span>AI-Powered</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Prompt Input Section */}
      <div className="container mx-auto px-4 -mt-16">
        <div className="max-w-4xl mx-auto">
          
          {/* Main Prompt Card */}
          <div className="bg-white rounded-2xl shadow-2xl p-8 mb-8">
            <div className="mb-6">
              <label className="block text-2xl font-bold text-gray-800 mb-2">
                What trip would you like to plan?
              </label>
              <p className="text-gray-600 mb-4">
                Describe your ideal trip in natural language. Include destination, duration, budget, 
                number of travelers, and interests.
              </p>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="relative">
                <textarea
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  placeholder="Example: Plan a 5-day adventure trip to Leh with a budget of ₹50,000 for 2 travelers. We love trekking, monasteries, and local cuisine. Looking for mid-range hotels and exciting activities."
                  className="w-full px-6 py-4 border-2 border-gray-200 rounded-xl focus:ring-4 focus:ring-blue-500 focus:border-blue-500 transition-all text-lg resize-none"
                  rows={6}
                  required
                />
                
                {/* Character counter */}
                <div className="absolute bottom-4 right-4 text-sm text-gray-400">
                  {prompt.length} characters
                </div>
              </div>

              <div className="mt-6 flex items-center justify-between">
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Lightbulb className="h-4 w-4 text-yellow-500" />
                  <span>Try the examples below for inspiration</span>
                </div>
                
                <button
                  type="submit"
                  disabled={!prompt.trim()}
                  className="inline-flex items-center gap-2 px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-semibold hover:from-blue-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl transform hover:scale-105"
                >
                  <Sparkles className="h-5 w-5" />
                  <span>Generate My Trip</span>
                  <Send className="h-5 w-5" />
                </button>
              </div>
            </form>
          </div>

          {/* Example Prompts */}
          <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">
            <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
              <Lightbulb className="h-5 w-5 text-yellow-500" />
              Example Prompts
            </h3>
            <p className="text-gray-600 mb-4 text-sm">
              Click any example below to use it as a template:
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {examplePrompts.map((example, index) => (
                <button
                  key={index}
                  onClick={() => handleExampleClick(example)}
                  className="text-left p-4 bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl border-2 border-transparent hover:border-blue-400 transition-all hover:shadow-md group"
                >
                  <div className="flex items-start gap-3">
                    <Sparkles className="h-5 w-5 text-blue-600 flex-shrink-0 mt-1 group-hover:animate-pulse" />
                    <p className="text-gray-700 text-sm leading-relaxed">
                      {example}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Tips Section */}
          <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-2xl shadow-lg p-6 text-white">
            <h3 className="text-xl font-bold mb-4">💡 Pro Tips for Better Results</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
              <div className="flex items-start gap-2">
                <span className="text-2xl">📍</span>
                <div>
                  <strong>Destination:</strong> Mention the city or region you want to visit
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-2xl">📅</span>
                <div>
                  <strong>Duration:</strong> Specify how many days you're planning
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-2xl">💰</span>
                <div>
                  <strong>Budget:</strong> Include your total budget or per-person budget
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-2xl">👥</span>
                <div>
                  <strong>Travelers:</strong> Tell us who's traveling (solo, couple, family, etc.)
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-2xl">🎯</span>
                <div>
                  <strong>Interests:</strong> Mention activities or themes you enjoy
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-2xl">🏨</span>
                <div>
                  <strong>Preferences:</strong> Add accommodation style, pace, dietary needs, etc.
                </div>
              </div>
            </div>
          </div>

          {/* Response Section */}
          {response && (
            <div className="bg-white rounded-2xl shadow-2xl p-8 mt-8">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
                  <Sparkles className="h-6 w-6 text-purple-600" />
                  AI Response
                </h3>
                <div className="flex gap-2">
                  <button
                    onClick={copyToClipboard}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors"
                  >
                    <Copy className="h-4 w-4" />
                    Copy
                  </button>
                  <button
                    onClick={downloadResponse}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg transition-colors"
                  >
                    <Download className="h-4 w-4" />
                    Download
                  </button>
                </div>
              </div>
              
              <div className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-xl p-6 border-2 border-purple-200">
                <pre className="whitespace-pre-wrap font-sans text-gray-800 leading-relaxed">
                  {response}
                </pre>
              </div>

              <div className="mt-6 p-4 bg-green-50 border-2 border-green-200 rounded-xl">
                <p className="text-green-800 text-center">
                  ✅ <strong>Success!</strong> Your trip plan has been generated. You can copy or download it above.
                </p>
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  );
};

export default PlanTripPagePrompt;
