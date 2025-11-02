import { useState, useRef, useEffect } from 'react';
import { Sparkles, Send, Bot, User, Zap, MapPin, Plane, Calendar } from 'lucide-react';
import toast from 'react-hot-toast';
import api from '../lib/api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const HomePage = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: '👋 Hello! I\'m your AI Travel Assistant powered by Google Vertex AI. I can help you plan amazing trips with real-time data including weather forecasts, local attractions, cultural insights, and personalized recommendations.\n\n🎯 Try asking me:\n• "Plan a 5-day adventure trip to Leh Ladakh"\n• "What\'s the best time to visit Kerala backwaters?"\n• "Create a budget itinerary for Goa under ₹30,000"\n• "Suggest romantic destinations in Rajasthan"\n\nHow can I help you today?',
      timestamp: new Date()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!inputMessage.trim() || isTyping) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputMessage.trim(),
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    try {
      // Call the Vertex AI Reasoning Engine via backend
      // This connects directly to your deployed reasoning engine on GCP
      const response = await api.post('/api/v1/reasoning/query', {
        prompt: userMessage.content,
        session_id: sessionId || null
      });

      // Store session ID for conversation continuity
      if (response.data.session_id && !sessionId) {
        setSessionId(response.data.session_id);
      }

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.data.response || 'I apologize, but I couldn\'t generate a response. Please try again.',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error: any) {
      console.error('Error sending message:', error);
      
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `❌ Sorry, I encountered an error: ${error.response?.data?.detail || error.message || 'Unable to connect to AI service'}. Please try again.`,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorMessage]);
      toast.error('Failed to get response from AI');
    } finally {
      setIsTyping(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(e);
    }
  };

  const quickPrompts = [
    { icon: '🏔️', text: 'Adventure trip to Himachal', prompt: 'Plan a 5-day adventure trip to Himachal Pradesh with trekking and camping' },
    { icon: '🏖️', text: 'Beach vacation in Goa', prompt: 'Suggest a 4-day beach vacation in Goa with water sports and nightlife' },
    { icon: '🕌', text: 'Heritage tour in Rajasthan', prompt: 'Create a 7-day heritage tour covering Jaipur, Udaipur, and Jodhpur' },
    { icon: '🌴', text: 'Kerala backwaters', prompt: 'Plan a 5-day Kerala trip including backwaters, beaches, and hill stations' }
  ];

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 text-white shadow-lg">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="bg-white/20 backdrop-blur-sm p-3 rounded-xl">
                <Bot className="h-8 w-8" />
              </div>
              <div>
                <h1 className="text-2xl font-bold">AI Travel Assistant</h1>
                <div className="flex items-center gap-2 text-sm text-blue-100">
                  <Zap className="h-4 w-4" />
                  <span>Powered by Vertex AI Reasoning Engine</span>
                </div>
              </div>
            </div>
            <div className="flex items-center gap-6 text-sm">
              <div className="flex items-center gap-2">
                <div className="h-2 w-2 bg-green-400 rounded-full animate-pulse"></div>
                <span>Live</span>
              </div>
              <div className="hidden md:flex items-center gap-2 bg-white/10 px-3 py-1 rounded-full">
                <Sparkles className="h-4 w-4" />
                <span>ADK Agents Active</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Chat Container */}
      <div className="flex-1 overflow-hidden flex flex-col">
        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto px-4 py-6">
          <div className="container mx-auto max-w-4xl space-y-6">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex gap-4 ${message.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}
              >
                {/* Avatar */}
                <div className={`flex-shrink-0 h-10 w-10 rounded-full flex items-center justify-center ${
                  message.role === 'user' 
                    ? 'bg-gradient-to-br from-blue-500 to-purple-600' 
                    : 'bg-gradient-to-br from-green-400 to-blue-500'
                }`}>
                  {message.role === 'user' ? (
                    <User className="h-5 w-5 text-white" />
                  ) : (
                    <Bot className="h-5 w-5 text-white" />
                  )}
                </div>

                {/* Message Content */}
                <div className={`flex-1 max-w-3xl ${
                  message.role === 'user' ? 'items-end' : 'items-start'
                }`}>
                  <div className={`rounded-2xl px-6 py-4 shadow-md ${
                    message.role === 'user'
                      ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                      : 'bg-white border border-gray-200'
                  }`}>
                    <div className={`prose prose-sm max-w-none ${
                      message.role === 'user' ? 'text-white' : 'text-gray-800'
                    }`}>
                      <pre className="whitespace-pre-wrap font-sans leading-relaxed">
                        {message.content}
                      </pre>
                    </div>
                  </div>
                  <div className={`text-xs text-gray-500 mt-1 px-2 ${
                    message.role === 'user' ? 'text-right' : 'text-left'
                  }`}>
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              </div>
            ))}

            {/* Typing Indicator */}
            {isTyping && (
              <div className="flex gap-4">
                <div className="flex-shrink-0 h-10 w-10 rounded-full flex items-center justify-center bg-gradient-to-br from-green-400 to-blue-500">
                  <Bot className="h-5 w-5 text-white" />
                </div>
                <div className="bg-white rounded-2xl px-6 py-4 shadow-md border border-gray-200">
                  <div className="flex gap-2">
                    <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                    <div className="h-2 w-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Quick Prompts (show when no user messages) */}
        {messages.filter(m => m.role === 'user').length === 0 && (
          <div className="px-4 pb-4">
            <div className="container mx-auto max-w-4xl">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {quickPrompts.map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => {
                      setInputMessage(prompt.prompt);
                      inputRef.current?.focus();
                    }}
                    className="p-3 bg-white rounded-xl border-2 border-gray-200 hover:border-blue-400 hover:shadow-lg transition-all text-left group"
                  >
                    <div className="text-2xl mb-1">{prompt.icon}</div>
                    <div className="text-sm font-medium text-gray-700 group-hover:text-blue-600">
                      {prompt.text}
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Input Area */}
        <div className="border-t bg-white shadow-lg">
          <div className="container mx-auto max-w-4xl px-4 py-4">
            <form onSubmit={sendMessage} className="flex gap-3">
              <textarea
                ref={inputRef}
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask me anything about your trip... (Press Enter to send, Shift+Enter for new line)"
                className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-xl focus:ring-4 focus:ring-blue-500 focus:border-blue-500 resize-none transition-all"
                rows={2}
                disabled={isTyping}
              />
              <button
                type="submit"
                disabled={!inputMessage.trim() || isTyping}
                className="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-semibold hover:from-blue-700 hover:to-purple-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-xl flex items-center gap-2"
              >
                <Send className="h-5 w-5" />
                <span className="hidden md:inline">Send</span>
              </button>
            </form>
            
            {/* Info Bar */}
            <div className="mt-3 flex items-center justify-center gap-4 text-xs text-gray-500">
              <div className="flex items-center gap-1">
                <MapPin className="h-3 w-3" />
                <span>Real-time Places</span>
              </div>
              <div className="flex items-center gap-1">
                <Calendar className="h-3 w-3" />
                <span>Weather Data</span>
              </div>
              <div className="flex items-center gap-1">
                <Plane className="h-3 w-3" />
                <span>Travel Insights</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};


export default HomePage;
