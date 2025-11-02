import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import toast from 'react-hot-toast';
import { Calendar, DollarSign, Users, Sparkles, Zap } from 'lucide-react';
import { tripAPI } from '../lib/api';
import AILoadingAnimation from '../components/AILoadingAnimation';

interface TripFormData {
  destination: string;
  startDate: string;
  endDate: string;
  budget: number;
  numTravelers: number;
  themes: string[];
  accommodationType: string;
  pace: string;
  groupType: string;
  specialRequirements?: string;
}

const PlanTripPage = () => {
  const [selectedThemes, setSelectedThemes] = useState<string[]>([]);
  const navigate = useNavigate();
  const { register, handleSubmit, formState: { errors } } = useForm<TripFormData>();


  const themes = [
    'heritage', 'adventure', 'nightlife', 'beach', 'mountain',
    'wildlife', 'spiritual', 'family', 'romantic', 'shopping'
  ];

  const toggleTheme = (theme: string) => {
    setSelectedThemes(prev =>
      prev.includes(theme)
        ? prev.filter(t => t !== theme)
        : [...prev, theme]
    );
  };

  const [isGenerating, setIsGenerating] = useState(false);
  const [retryCount, setRetryCount] = useState(0);
  const MAX_RETRIES = 2;

  const generateTrip = async (data: TripFormData, isRetry: boolean = false) => {
    if (selectedThemes.length === 0) {
      toast.error('Please select at least one theme');
      return;
    }

    if (!isRetry) {
      setRetryCount(0);
    }

    setIsGenerating(true); // Show loading screen

    try {
      // Generate trip using API with increased timeout
      const response = await tripAPI.generate({
        destination: data.destination,
        start_date: data.startDate,
        end_date: data.endDate,
        budget: Number(data.budget),
        num_travelers: Number(data.numTravelers),
        preferences: {
          themes: selectedThemes,
          accommodation_type: data.accommodationType,
          pace: data.pace,
          group_type: data.groupType,
        },
        special_requirements: data.specialRequirements,
      });
      
      const tripId = response.data.trip.id || response.data.trip.trip_id;
      if (tripId) {
        toast.success('🎉 Trip generated successfully!');
        setRetryCount(0);
        navigate(`/itinerary/${tripId}`);
      } else {
        throw new Error('Trip ID missing from response');
      }
    } catch (error: any) {
      console.error('Error generating trip:', error);
      
      // Check if we should retry
      if (retryCount < MAX_RETRIES && error.response?.status >= 500) {
        setRetryCount(prev => prev + 1);
        toast.error(`Server error. Retrying... (${retryCount + 1}/${MAX_RETRIES})`);
        
        // Wait a bit before retrying
        setTimeout(() => {
          generateTrip(data, true);
        }, 2000);
      } else {
        // Show user-friendly error message
        let errorMsg = 'Failed to generate trip. Please try again.';
        
        if (error.response?.status === 503) {
          errorMsg = 'AI service is temporarily unavailable. Please try again in a moment.';
        } else if (error.response?.status === 400) {
          errorMsg = 'Invalid request. Please check your inputs and try again.';
        } else if (error.message) {
          errorMsg = error.message;
        }
        
        toast.error(errorMsg);
        setIsGenerating(false);
        setRetryCount(0);
      }
    }
  };

  const onSubmit = (data: TripFormData) => {
    generateTrip(data, false);
  };

  // Show beautiful loading animation when generating trip
  if (isGenerating) {
    return <AILoadingAnimation />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Modern Hero Section */}
      <div className="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 text-white py-16">
        <div className="container mx-auto px-4">
          <div className="max-w-4xl mx-auto text-center">
            <div className="inline-flex items-center gap-2 bg-white/20 backdrop-blur-sm text-white px-4 py-2 rounded-full border border-white/30 mb-6">
              <Zap className="h-4 w-4" />
              <span className="text-sm font-medium">Powered by Vertex AI Reasoning Engine</span>
            </div>
            
            <h1 className="text-5xl font-bold mb-4 bg-clip-text text-transparent bg-gradient-to-r from-white to-blue-100">
              Plan Your Dream Journey
            </h1>
            <p className="text-xl text-blue-100 mb-8 max-w-2xl mx-auto">
              Let our advanced AI create a personalized itinerary tailored to your preferences,
              budget, and travel style in seconds.
            </p>
            
            <div className="flex items-center justify-center gap-6 text-sm">
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-yellow-300" />
                <span>AI-Powered</span>
              </div>
              <div className="flex items-center gap-2">
                <Calendar className="h-5 w-5 text-green-300" />
                <span>Real-Time Data</span>
              </div>
              <div className="flex items-center gap-2">
                <Users className="h-5 w-5 text-pink-300" />
                <span>Personalized</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Form Section */}
      <div className="container mx-auto px-4 -mt-8">
        <div className="max-w-4xl mx-auto">

          <form onSubmit={handleSubmit(onSubmit)} className="bg-white rounded-lg shadow-lg p-8">
            {/* Destination */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Destination *
              </label>
              <input
                type="text"
                {...register('destination', { required: 'Destination is required' })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                placeholder="e.g., Jaipur, Goa, Kerala"
              />
              {errors.destination && (
                <p className="text-red-500 text-sm mt-1">{errors.destination.message}</p>
              )}
            </div>

            {/* Dates */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  <Calendar className="inline h-4 w-4 mr-1" />
                  Start Date *
                </label>
                <input
                  type="date"
                  {...register('startDate', { required: 'Start date is required' })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {errors.startDate && (
                  <p className="text-red-500 text-sm mt-1">{errors.startDate.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  <Calendar className="inline h-4 w-4 mr-1" />
                  End Date *
                </label>
                <input
                  type="date"
                  {...register('endDate', { required: 'End date is required' })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {errors.endDate && (
                  <p className="text-red-500 text-sm mt-1">{errors.endDate.message}</p>
                )}
              </div>
            </div>

            {/* Budget and Travelers */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  <DollarSign className="inline h-4 w-4 mr-1" />
                  Budget (INR) *
                </label>
                <input
                  type="number"
                  {...register('budget', { required: 'Budget is required', min: 1000 })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                  placeholder="50000"
                />
                {errors.budget && (
                  <p className="text-red-500 text-sm mt-1">{errors.budget.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  <Users className="inline h-4 w-4 mr-1" />
                  Number of Travelers *
                </label>
                <input
                  type="number"
                  {...register('numTravelers', { required: 'Number of travelers is required', min: 1 })}
                  defaultValue={1}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                />
                {errors.numTravelers && (
                  <p className="text-red-500 text-sm mt-1">{errors.numTravelers.message}</p>
                )}
              </div>
            </div>

            {/* Themes */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Trip Themes * (Select at least one)
              </label>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
                {themes.map(theme => (
                  <button
                    key={theme}
                    type="button"
                    onClick={() => toggleTheme(theme)}
                    className={`px-4 py-2 rounded-lg border-2 transition-colors capitalize ${
                      selectedThemes.includes(theme)
                        ? 'bg-primary text-white border-primary'
                        : 'bg-white text-gray-700 border-gray-300 hover:border-primary'
                    }`}
                  >
                    {theme}
                  </button>
                ))}
              </div>
            </div>

            {/* Accommodation Type */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Accommodation Type *
              </label>
              <select
                {...register('accommodationType', { required: true })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
              >
                <option value="hotel">Hotel</option>
                <option value="resort">Resort</option>
                <option value="homestay">Homestay</option>
                <option value="hostel">Hostel</option>
                <option value="apartment">Apartment</option>
              </select>
            </div>

            {/* Travel Pace and Group Type */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Travel Pace *
                </label>
                <select
                  {...register('pace', { required: true })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                >
                  <option value="relaxed">Relaxed</option>
                  <option value="moderate">Moderate</option>
                  <option value="fast">Fast</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Group Type *
                </label>
                <select
                  {...register('groupType', { required: true })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                >
                  <option value="solo">Solo</option>
                  <option value="couple">Couple</option>
                  <option value="family">Family</option>
                  <option value="friends">Friends</option>
                </select>
              </div>
            </div>

            {/* Special Requirements */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Special Requirements (Optional)
              </label>
              <textarea
                {...register('specialRequirements')}
                rows={3}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
                placeholder="Any dietary restrictions, accessibility needs, or special requests..."
              />
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={isGenerating}
              className="w-full bg-primary text-white py-3 rounded-lg font-semibold hover:bg-primary/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              {isGenerating ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-t-2 border-b-2 border-white"></div>
                  <span>Generating Your Trip...</span>
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5" />
                  <span>Generate My Trip</span>
                </>
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default PlanTripPage;
